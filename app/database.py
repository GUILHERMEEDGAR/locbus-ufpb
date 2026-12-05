"""
Persistência leve em SQLite para armazenamento histórico de rotas e telemetria do LocBUS.
Armazena exclusivamente dados operacionais do trajeto (sem identificação pessoal — LGPD compliant).
"""
import sqlite3
import threading
from pathlib import Path
from typing import Optional

from app.config import settings


class TelemetryRepository:
    """Repositório thread-safe em SQLite para pontos válidos de rota e métricas históricas."""

    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self._lock = threading.Lock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._lock:
            with self._connect() as conn:
                conn.execute("PRAGMA journal_mode=WAL;")
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS telemetry_points (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        recorded_at TEXT NOT NULL,
                        latitude REAL NOT NULL,
                        longitude REAL NOT NULL,
                        accuracy REAL NOT NULL,
                        speed_kmh REAL,
                        heading REAL,
                        sentido TEXT NOT NULL,
                        route_progress_km REAL NOT NULL,
                        hour_bucket INTEGER NOT NULL,
                        weekday INTEGER NOT NULL,
                        source TEXT NOT NULL,
                        wifi_ssid TEXT,
                        wifi_rssi INTEGER
                    )
                    """
                )
                conn.execute(
                    "CREATE INDEX IF NOT EXISTS idx_telemetry_recorded_at ON telemetry_points (recorded_at DESC)"
                )
                conn.execute(
                    "CREATE INDEX IF NOT EXISTS idx_telemetry_sentido_hour ON telemetry_points (sentido, hour_bucket)"
                )
                conn.commit()

    def save_point(
        self,
        recorded_at: str,
        latitude: float,
        longitude: float,
        accuracy: float,
        speed_kmh: Optional[float],
        heading: Optional[float],
        sentido: str,
        route_progress_km: float,
        hour_bucket: int,
        weekday: int,
        source: str,
        wifi_ssid: Optional[str] = None,
        wifi_rssi: Optional[int] = None,
    ) -> int:
        """Persiste um ponto de telemetria validado e retorna o ID inserido."""
        with self._lock:
            with self._connect() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO telemetry_points (
                        recorded_at, latitude, longitude, accuracy, speed_kmh, heading,
                        sentido, route_progress_km, hour_bucket, weekday, source, wifi_ssid, wifi_rssi
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        recorded_at,
                        float(latitude),
                        float(longitude),
                        float(accuracy),
                        float(speed_kmh) if speed_kmh is not None else None,
                        float(heading) if heading is not None else None,
                        sentido,
                        float(route_progress_km),
                        int(hour_bucket),
                        int(weekday),
                        source,
                        wifi_ssid,
                        int(wifi_rssi) if wifi_rssi is not None else None,
                    ),
                )
                conn.commit()
                return int(cur.lastrowid)

    def get_last_point(self) -> Optional[dict]:
        """Retorna o ponto mais recente armazenado (ordenado por recorded_at e id)."""
        with self._lock:
            with self._connect() as conn:
                row = conn.execute(
                    """
                    SELECT id, recorded_at, latitude, longitude, accuracy, speed_kmh, heading,
                           sentido, route_progress_km, hour_bucket, weekday, source, wifi_ssid, wifi_rssi
                    FROM telemetry_points
                    ORDER BY recorded_at DESC, id DESC
                    LIMIT 1
                    """
                ).fetchone()
                return dict(row) if row else None

    def get_average_speed_kmh(
        self, sentido: str, hour_bucket: int, default_kmh: float = 22.0
    ) -> tuple[float, int]:
        """
        Calcula a velocidade média histórica (km/h) para o sentido na janela hour_bucket ± 1.
        Faz fallback para a média geral do sentido e, se sem dados, para default_kmh.
        Retorna (velocidade_media_kmh, quantidade_amostras).
        """
        hours = [(hour_bucket - 1) % 24, hour_bucket % 24, (hour_bucket + 1) % 24]
        with self._lock:
            with self._connect() as conn:
                row = conn.execute(
                    """
                    SELECT AVG(speed_kmh) AS avg_speed, COUNT(*) AS cnt
                    FROM telemetry_points
                    WHERE sentido = ?
                      AND hour_bucket IN (?, ?, ?)
                      AND speed_kmh IS NOT NULL
                      AND speed_kmh >= 3.0
                      AND speed_kmh <= 85.0
                    """,
                    (sentido, hours[0], hours[1], hours[2]),
                ).fetchone()
                if row and row["cnt"] > 0 and row["avg_speed"] is not None:
                    return round(float(row["avg_speed"]), 1), int(row["cnt"])

                row_all = conn.execute(
                    """
                    SELECT AVG(speed_kmh) AS avg_speed, COUNT(*) AS cnt
                    FROM telemetry_points
                    WHERE sentido = ?
                      AND speed_kmh IS NOT NULL
                      AND speed_kmh >= 3.0
                      AND speed_kmh <= 85.0
                    """,
                    (sentido,),
                ).fetchone()
                if row_all and row_all["cnt"] > 0 and row_all["avg_speed"] is not None:
                    return round(float(row_all["avg_speed"]), 1), int(row_all["cnt"])

        return default_kmh, 0

    def get_recent_points(self, limit: int = 50) -> list[dict]:
        """Retorna os pontos mais recentes armazenados no banco."""
        safe_limit = max(1, min(int(limit), 500))
        with self._lock:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT id, recorded_at, latitude, longitude, accuracy, speed_kmh, heading,
                           sentido, route_progress_km, hour_bucket, weekday, source, wifi_ssid, wifi_rssi
                    FROM telemetry_points
                    ORDER BY recorded_at DESC, id DESC
                    LIMIT ?
                    """,
                    (safe_limit,),
                ).fetchall()
                return [dict(r) for r in rows]

    def get_stats(self) -> dict:
        """Retorna estatísticas consolidadas da base histórica."""
        with self._lock:
            with self._connect() as conn:
                row = conn.execute(
                    """
                    SELECT
                        COUNT(*) AS total_points,
                        COUNT(DISTINCT substr(recorded_at, 1, 10)) AS distinct_days,
                        AVG(CASE WHEN speed_kmh >= 3.0 AND speed_kmh <= 85.0 THEN speed_kmh END) AS avg_speed_kmh,
                        MAX(recorded_at) AS last_recorded_at
                    FROM telemetry_points
                    """
                ).fetchone()
                return {
                    "total_points": int(row["total_points"]) if row else 0,
                    "distinct_days": int(row["distinct_days"]) if row else 0,
                    "avg_speed_kmh": round(float(row["avg_speed_kmh"]), 1)
                    if row and row["avg_speed_kmh"] is not None
                    else None,
                    "last_recorded_at": row["last_recorded_at"] if row else None,
                }

    def clear_all(self) -> None:
        """Remove todos os registros (útil para testes e manutenção)."""
        with self._lock:
            with self._connect() as conn:
                conn.execute("DELETE FROM telemetry_points")
                conn.commit()


telemetry_repo = TelemetryRepository(settings.DB_PATH)
