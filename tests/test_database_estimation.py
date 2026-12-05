"""
Testes automatizados para persistência SQLite de rotas e motor de estimativa sem sinal ao vivo.
"""
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient

import app.main as main_mod
import app.services as services
from app.database import TelemetryRepository
from app.services import (
    collaborative_buffer,
    estimar_status_sem_sinal,
    get_route_total_km,
)

client = TestClient(main_mod.app)


def _use_temp_repo(tmp_path, monkeypatch) -> TelemetryRepository:
    repo = TelemetryRepository(tmp_path / "test_locbus.db")
    monkeypatch.setattr(services, "telemetry_repo", repo)
    monkeypatch.setattr(main_mod, "telemetry_repo", repo)
    return repo


def test_collaborative_telemetry_persists_to_sqlite_and_history_endpoint(tmp_path, monkeypatch):
    """Garante que pontos válidos enviados à API são gravados no SQLite e expostos em /history-db."""
    repo = _use_temp_repo(tmp_path, monkeypatch)
    collaborative_buffer._points.clear()

    payload = {
        "latitude": -7.1472,
        "longitude": -34.8378,
        "accuracy": 10.0,
        "speed": 30.0,
        "heading": 140.0,
        "wifi_ssid": "eduroam",
        "wifi_rssi": -62,
    }
    resp = client.post("/api/v1/telemetry/collaborative", json=payload)
    assert resp.status_code == 200

    hist_resp = client.get("/api/v1/telemetry/history-db?limit=10")
    assert hist_resp.status_code == 200
    body = hist_resp.json()
    assert body["stats"]["total_points"] == 1
    assert body["last_point"]["latitude"] == -7.1472
    assert body["last_point"]["source"] == "tracker"
    assert body["last_point"]["wifi_ssid"] == "eduroam"
    assert len(body["recent_points"]) == 1
    assert repo.get_stats()["total_points"] == 1


def test_historical_average_speed_by_direction_and_hour(tmp_path, monkeypatch):
    """Valida o cálculo de velocidade média histórica filtrada por sentido e janela horária."""
    repo = _use_temp_repo(tmp_path, monkeypatch)
    base_ts = datetime(2026, 12, 5, 10, 0, tzinfo=timezone.utc)

    repo.save_point(
        recorded_at=base_ts.isoformat(),
        latitude=-7.1472,
        longitude=-34.8378,
        accuracy=8.0,
        speed_kmh=24.0,
        heading=140.0,
        sentido="CI",
        route_progress_km=1.5,
        hour_bucket=7,
        weekday=1,
        source="tracker",
    )
    repo.save_point(
        recorded_at=(base_ts + timedelta(seconds=10)).isoformat(),
        latitude=-7.1510,
        longitude=-34.8335,
        accuracy=8.0,
        speed_kmh=36.0,
        heading=140.0,
        sentido="CI",
        route_progress_km=2.2,
        hour_bucket=8,
        weekday=1,
        source="tracker",
    )
    # Leitura em sentido oposto não deve contaminar sentido CI
    repo.save_point(
        recorded_at=(base_ts + timedelta(seconds=20)).isoformat(),
        latitude=-7.1510,
        longitude=-34.8335,
        accuracy=8.0,
        speed_kmh=12.0,
        heading=320.0,
        sentido="CCHLA",
        route_progress_km=1.0,
        hour_bucket=7,
        weekday=1,
        source="tracker",
    )

    avg_ci, samples_ci = repo.get_average_speed_kmh("CI", 7)
    assert samples_ci == 2
    assert avg_ci == 30.0

    avg_volta, samples_volta = repo.get_average_speed_kmh("CCHLA", 7)
    assert samples_volta == 1
    assert avg_volta == 12.0


def test_dead_reckoning_estimation_when_live_signal_expires(tmp_path, monkeypatch):
    """
    Quando não há pontos ativos na RAM, o sistema deve estimar a posição avançada
    ao longo da rota a partir do último ponto salvo no SQLite e velocidade média histórica.
    """
    repo = _use_temp_repo(tmp_path, monkeypatch)
    collaborative_buffer._points.clear()

    now_utc = datetime(2026, 12, 5, 13, 0, tzinfo=timezone.utc)
    now_local = datetime(2026, 12, 5, 10, 0)
    six_min_ago = now_utc - timedelta(minutes=6)

    repo.save_point(
        recorded_at=six_min_ago.isoformat(),
        latitude=-7.13955,
        longitude=-34.85062,
        accuracy=6.0,
        speed_kmh=24.0,
        heading=140.0,
        sentido="CI",
        route_progress_km=0.0,
        hour_bucket=10,
        weekday=5,
        source="tracker",
    )

    status = estimar_status_sem_sinal(now_utc=now_utc, now_local=now_local)
    assert status.modo_rastreamento == "ESTIMADO"
    assert status.origem == "CCHLA"
    assert status.destino == "CI"
    assert status.estado == "EM_ROTA"
    assert status.eta_minutos.startswith("~")
    assert status.estimativa is not None
    assert status.estimativa["metodo"] == "dead_reckoning_historico"
    assert status.estimativa["velocidade_media_kmh"] == 24.0
    # 24 km/h por 6 min = 2.4 km avançados ao longo da rota (> 0)
    assert status.progresso_percentual > 10
    assert status.estimativa["latitude"] != -7.13955


def test_schedule_plus_historical_speed_fallback_when_no_recent_signal(tmp_path, monkeypatch):
    """
    Sem nenhum sinal recente no banco, deve cruzar a grade horária oficial com a
    velocidade média histórica para estimar trecho e ETA em horário de viagem ativa.
    """
    repo = _use_temp_repo(tmp_path, monkeypatch)
    collaborative_buffer._points.clear()

    # Garante velocidade histórica conhecida para 07h sentido CI (ex: 24 km/h)
    old_ts = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
    repo.save_point(
        recorded_at=old_ts.isoformat(),
        latitude=-7.1472,
        longitude=-34.8378,
        accuracy=10.0,
        speed_kmh=24.0,
        heading=140.0,
        sentido="CI",
        route_progress_km=1.5,
        hour_bucket=7,
        weekday=1,
        source="colaborativo",
    )

    # Simula consulta às 07:08 local (8 min após saída das 07:00 CCHLA -> CI)
    now_utc = datetime(2026, 12, 5, 10, 8, tzinfo=timezone.utc)
    now_local = datetime(2026, 12, 5, 7, 8)
    status = estimar_status_sem_sinal(now_utc=now_utc, now_local=now_local)

    assert get_route_total_km() > 3.5
    assert status.modo_rastreamento == "ESTIMADO"
    assert status.origem == "CCHLA"
    assert status.destino == "CI"
    assert status.estimativa is not None
    assert status.estimativa["metodo"] == "grade_horaria_historica"
    assert status.estimativa["saida_programada"] == "07:00"
    assert status.eta_minutos.startswith("~")
