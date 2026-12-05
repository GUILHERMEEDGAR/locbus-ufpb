"""
Gera figuras visuais (PNG de alta resolução via Edge Headless + HTML/SVG)
para deixar o pôster FEE 2026 muito mais visual e com menos texto.
"""
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

ASSETS_DIR = Path(r"e:\prof3\apresentacao_15min\assets")
EDGE_PATH = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def render_html_to_png(html: str, out_path: Path, width: int, height: int, scale: int = 2):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html)
        html_path = Path(f.name)
    try:
        cmd = [
            str(EDGE_PATH),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            f"--force-device-scale-factor={scale}",
            f"--screenshot={out_path}",
            html_path.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Garante recorte exato se necessário
        with Image.open(out_path) as im:
            w, h = im.size
            if w != width * scale or h != height * scale:
                im = im.crop((0, 0, min(w, width * scale), min(h, height * scale)))
                im.save(out_path)
        print(f"Generated: {out_path} ({width*scale}x{height*scale})")
    finally:
        html_path.unlink(missing_ok=True)


def build_fig1_comparativo():
    html = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; }
  body { width: 1100px; height: 420px; background: #ffffff; padding: 14px 18px; display: flex; flex-direction: column; justify-content: space-between; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; height: 100%; }
  .card { border-radius: 16px; padding: 18px 20px; display: flex; flex-direction: column; justify-content: space-between; border: 2.5px solid; }
  .avl { background: #FFFBEB; border-color: #D97706; }
  .loc { background: #EFF6FF; border-color: #1D4ED8; }
  .hdr { display: flex; align-items: center; gap: 14px; }
  .icon-box { width: 56px; height: 56px; border-radius: 14px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
  .avl .icon-box { background: #FEF3C7; color: #B45309; }
  .loc .icon-box { background: #DBEAFE; color: #1D4ED8; }
  .title { font-size: 22px; font-weight: 800; color: #0F172A; line-height: 1.15; }
  .sub { font-size: 15px; font-weight: 600; color: #475569; margin-top: 2px; }
  .metric-row { margin: 12px 0 8px; }
  .metric-label { display: flex; justify-content: space-between; font-size: 16px; font-weight: 700; margin-bottom: 6px; color: #1E293B; }
  .bar-bg { width: 100%; height: 22px; background: #E2E8F0; border-radius: 999px; overflow: hidden; }
  .bar-fill-avl { width: 92%; height: 100%; background: linear-gradient(90deg, #F59E0B, #B45309); border-radius: 999px; }
  .bar-fill-loc { width: 4%; height: 100%; background: #059669; border-radius: 999px; }
  .pills { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
  .pill { font-size: 14px; font-weight: 700; padding: 6px 12px; border-radius: 999px; display: inline-flex; align-items: center; gap: 6px; }
  .avl .pill { background: #FEF3C7; color: #92400E; border: 1px solid #F59E0B; }
  .loc .pill { background: #DBEAFE; color: #1E40AF; border: 1px solid #60A5FA; }
  .loc .pill.green { background: #D1FAE5; color: #065F46; border-color: #34D399; }
  .big-price { font-size: 28px; font-weight: 900; }
  .avl .big-price { color: #B45309; }
  .loc .big-price { color: #059669; }
</style></head>
<body>
  <div class="grid">
    <div class="card avl">
      <div class="hdr">
        <div class="icon-box">
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/><line x1="12" y1="12" x2="12" y2="16"/><line x1="10" y1="14" x2="14" y2="14"/>
          </svg>
        </div>
        <div>
          <div class="title">AVL Comercial</div>
          <div class="sub">Hardware proprietário + Chip 4G</div>
        </div>
      </div>
      <div class="metric-row">
        <div class="metric-label"><span>Custo mensal / veículo</span><span class="big-price">R$ 80–150</span></div>
        <div class="bar-bg"><div class="bar-fill-avl"></div></div>
      </div>
      <div class="pills">
        <span class="pill">✕ Planos de dados contínuos</span>
        <span class="pill">✕ Caixa-preta fechada</span>
        <span class="pill">✕ Alto custo de implantação</span>
      </div>
    </div>

    <div class="card loc">
      <div class="hdr">
        <div class="icon-box">
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M8 6v6"/><path d="M15 6v6"/><path d="M2 12h19.6"/><path d="M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3"/><circle cx="7" cy="18" r="2"/><path d="M9 18h5"/><circle cx="16" cy="18" r="2"/>
          </svg>
        </div>
        <div>
          <div class="title">LocBUS (Proposta UFPB)</div>
          <div class="sub">Android Kiosk + eduroam + PWA</div>
        </div>
      </div>
      <div class="metric-row">
        <div class="metric-label"><span>Custo mensal / veículo</span><span class="big-price">R$ 0,00</span></div>
        <div class="bar-bg"><div class="bar-fill-loc"></div></div>
      </div>
      <div class="pills">
        <span class="pill green">✓ Zero mensalidade celular</span>
        <span class="pill">✓ Código aberto (UFPB)</span>
        <span class="pill">✓ 12 Paradas Campus I</span>
      </div>
    </div>
  </div>
</body></html>"""
    render_html_to_png(html, ASSETS_DIR / "poster_fig1_comparativo.png", 1100, 420, scale=2)


def build_fig3_arquitetura():
    html = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; }
  body { width: 1100px; height: 820px; background: #ffffff; padding: 10px 14px; display: flex; flex-direction: column; justify-content: space-between; }
  .layer { display: grid; grid-template-columns: 110px 1fr 220px; align-items: center; gap: 16px; border-radius: 16px; padding: 14px 18px; border: 2.5px solid; height: 162px; }
  .l1 { background: #EFF6FF; border-color: #1D4ED8; }
  .l2 { background: #FFFBEB; border-color: #D97706; }
  .l3 { background: #F8FAFC; border-color: #475569; }
  .l4 { background: #ECFDF5; border-color: #059669; }
  .icon-wrap { width: 92px; height: 92px; border-radius: 18px; display: flex; flex-direction: column; align-items: center; justify-content: center; font-weight: 800; font-size: 13px; gap: 4px; }
  .l1 .icon-wrap { background: #DBEAFE; color: #1D4ED8; }
  .l2 .icon-wrap { background: #FEF3C7; color: #B45309; }
  .l3 .icon-wrap { background: #E2E8F0; color: #334155; }
  .l4 .icon-wrap { background: #D1FAE5; color: #059669; }
  .title { font-size: 24px; font-weight: 800; color: #0F172A; margin-bottom: 6px; }
  .chips { display: flex; flex-wrap: wrap; gap: 8px; }
  .chip { background: #ffffff; border: 1.5px solid #CBD5E1; border-radius: 10px; padding: 6px 12px; font-size: 16px; font-weight: 700; color: #1E293B; }
  .badge-col { display: flex; flex-direction: column; align-items: flex-end; gap: 6px; }
  .stat { font-size: 26px; font-weight: 900; }
  .l1 .stat { color: #1D4ED8; }
  .l2 .stat { color: #B45309; }
  .l3 .stat { color: #334155; }
  .l4 .stat { color: #059669; }
  .stat-sub { font-size: 14px; font-weight: 700; color: #475569; text-align: right; }
  .arrow-row { display: flex; align-items: center; justify-content: center; gap: 12px; height: 34px; }
  .arrow-pill { font-size: 14px; font-weight: 800; padding: 3px 14px; border-radius: 999px; background: #F1F5F9; color: #0F172A; border: 1.5px solid #CBD5E1; }
</style></head>
<body>
  <div class="layer l1">
    <div class="icon-wrap">
      <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="2" width="14" height="20" rx="2"/><line x1="12" y1="18" x2="12.01" y2="18"/><path d="M9 7h6"/><path d="M9 11h6"/></svg>
      <span>CAMADA 1</span>
    </div>
    <div>
      <div class="title">Coleta no Veículo &amp; Passageiros</div>
      <div class="chips">
        <span class="chip">📱 Tracker Android (Kiosk)</span>
        <span class="chip">👥 PWA Colaborativo</span>
        <span class="chip">🛰️ MockGPS 1 Hz</span>
      </div>
    </div>
    <div class="badge-col">
      <div class="stat">1 Hz GNSS</div>
      <div class="stat-sub">RSSI eduroam + GPS</div>
    </div>
  </div>

  <div class="arrow-row">
    <svg width="24" height="24" viewBox="0 0 24 24" fill="#1D4ED8"><path d="M12 19l-7-7h4V5h6v7h4z"/></svg>
    <span class="arrow-pill">Sem Wi-Fi na Via Expressa → Buffer Local</span>
  </div>

  <div class="layer l2">
    <div class="icon-wrap">
      <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/></svg>
      <span>CAMADA 2</span>
    </div>
    <div>
      <div class="title">Resiliência Offline (Store-and-Forward)</div>
      <div class="chips">
        <span class="chip">💾 Fila eduroamQueue</span>
        <span class="chip">📦 Envio POST /batch</span>
        <span class="chip">📶 Reconexão Automática</span>
      </div>
    </div>
    <div class="badge-col">
      <div class="stat">400 pts</div>
      <div class="stat-sub">~25 min sem sinal</div>
    </div>
  </div>

  <div class="arrow-row">
    <svg width="24" height="24" viewBox="0 0 24 24" fill="#D97706"><path d="M12 19l-7-7h4V5h6v7h4z"/></svg>
    <span class="arrow-pill">JSON Batch / Telemetria → Servidor</span>
  </div>

  <div class="layer l3">
    <div class="icon-wrap">
      <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/><line x1="6" y1="6" x2="6.01" y2="6"/><line x1="6" y1="18" x2="6.01" y2="18"/></svg>
      <span>CAMADA 3</span>
    </div>
    <div>
      <div class="title">Backend FastAPI &amp; Filtragem Espacial</div>
      <div class="chips">
        <span class="chip">🛣️ Geofencing OSRM (250 m)</span>
        <span class="chip">🎯 Clustering Ponderado</span>
        <span class="chip">⏱️ ETA Dinâmico</span>
      </div>
    </div>
    <div class="badge-col">
      <div class="stat">855 vértices</div>
      <div class="stat-sub">Traçado Viário Real</div>
    </div>
  </div>

  <div class="arrow-row">
    <svg width="24" height="24" viewBox="0 0 24 24" fill="#475569"><path d="M12 19l-7-7h4V5h6v7h4z"/></svg>
    <span class="arrow-pill">Server-Sent Events (SSE) em Tempo Real</span>
  </div>

  <div class="layer l4">
    <div class="icon-wrap">
      <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/></svg>
      <span>CAMADA 4</span>
    </div>
    <div>
      <div class="title">Cliente Tempo Real (Leaflet + PWA)</div>
      <div class="chips">
        <span class="chip">🗺️ Mapa Interativo</span>
        <span class="chip">🚏 12 Paradas Campus I</span>
        <span class="chip">📲 Instalável Offline</span>
      </div>
    </div>
    <div class="badge-col">
      <div class="stat">~220 ms</div>
      <div class="stat-sub">Latência Ponta a Ponta</div>
    </div>
  </div>
</body></html>"""
    render_html_to_png(html, ASSETS_DIR / "poster_fig3_arquitetura.png", 1100, 820, scale=2)


def build_fig5_cobertura():
    html = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; }
  body { width: 640px; height: 470px; background: #EFF6FF; padding: 16px; display: flex; flex-direction: column; justify-content: space-between; border-radius: 14px; }
  .hdr { font-size: 21px; font-weight: 800; color: #1D4ED8; text-align: center; }
  .sub { font-size: 14px; font-weight: 600; color: #334155; text-align: center; margin-top: 2px; }
  .route-box { background: #ffffff; border: 2px solid #CBD5E1; border-radius: 14px; padding: 18px 14px; display: flex; flex-direction: column; gap: 14px; }
  .nodes { display: grid; grid-template-columns: 1fr 1.15fr 1fr; gap: 10px; align-items: stretch; }
  .node { border-radius: 12px; padding: 12px 10px; text-align: center; border: 2px solid; display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 6px; }
  .online { background: #ECFDF5; border-color: #059669; }
  .offline { background: #FFFBEB; border-color: #D97706; }
  .n-tag { font-size: 12px; font-weight: 800; padding: 3px 8px; border-radius: 999px; color: #fff; }
  .online .n-tag { background: #059669; }
  .offline .n-tag { background: #D97706; }
  .n-title { font-size: 16px; font-weight: 800; color: #0F172A; }
  .n-desc { font-size: 13px; font-weight: 600; color: #334155; line-height: 1.25; }
  .timeline { height: 14px; border-radius: 999px; background: linear-gradient(90deg, #059669 0%, #059669 30%, #F59E0B 34%, #F59E0B 66%, #059669 70%, #059669 100%); position: relative; }
  .bottom-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .bstat { background: #ffffff; border: 1.5px solid #93C5FD; border-radius: 10px; padding: 10px; text-align: center; }
  .bval { font-size: 20px; font-weight: 900; color: #1D4ED8; }
  .blbl { font-size: 13px; font-weight: 700; color: #334155; }
</style></head>
<body>
  <div>
    <div class="hdr">Paradigma Híbrido na Rota Real</div>
    <div class="sub">Zero perda de telemetria mesmo sem Wi-Fi no trajeto</div>
  </div>
  <div class="route-box">
    <div class="nodes">
      <div class="node online">
        <span class="n-tag">ONLINE • eduroam</span>
        <div class="n-title">Campus I (UFPB)</div>
        <div class="n-desc">12 Paradas<br>SSE ~220 ms</div>
      </div>
      <div class="node offline">
        <span class="n-tag">BUFFER OFFLINE</span>
        <div class="n-title">Via Expressa / Bancários</div>
        <div class="n-desc">Grava até 400 pts<br>(~25 min) + PWA</div>
      </div>
      <div class="node online">
        <span class="n-tag">SYNC • eduroam</span>
        <div class="n-title">CI Mangabeira</div>
        <div class="n-desc">POST /batch<br>Flush automático</div>
      </div>
    </div>
    <div class="timeline"></div>
  </div>
  <div class="bottom-stats">
    <div class="bstat">
      <div class="bval">R$ 0,00 / mês</div>
      <div class="blbl">Sem chip 4G corporativo</div>
    </div>
    <div class="bstat">
      <div class="bval">100% Contínuo</div>
      <div class="blbl">Rastreio + ETA em tempo real</div>
    </div>
  </div>
</body></html>"""
    render_html_to_png(html, ASSETS_DIR / "poster_fig5_cobertura_rota.png", 640, 470, scale=2)


if __name__ == "__main__":
    build_fig1_comparativo()
    build_fig3_arquitetura()
    build_fig5_cobertura()
