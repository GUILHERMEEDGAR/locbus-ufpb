"""
Captura novas imagens focadas no principal e na proporção exata dos cards do pôster
(sem distorção ao redimensionar), em 2x DPI via Edge Headless.
"""
import subprocess
import time
import urllib.request
from pathlib import Path
from PIL import Image

ASSETS_DIR = Path(r"e:\prof3\apresentacao_15min\assets")
EDGE_PATH = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
BASE_URL = "http://127.0.0.1:8000"


def step_simulation():
    # Garante servidor pronto e avança simulação para o ônibus aparecer em trânsito no mapa
    for _ in range(10):
        try:
            with urllib.request.urlopen(f"{BASE_URL}/health", timeout=2) as r:
                if r.status == 200:
                    break
        except Exception:
            time.sleep(0.5)

    for _ in range(6):
        req = urllib.request.Request(f"{BASE_URL}/api/v1/simulation/step", method="POST", data=b"")
        try:
            with urllib.request.urlopen(req, timeout=3):
                pass
        except Exception as e:
            print("Sim step warning:", e)
            break


def capture(url: str, out_name: str, width: int, height: int, scale: int = 2):
    out_path = ASSETS_DIR / out_name
    cmd = [
        str(EDGE_PATH),
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--run-all-compositor-stages-before-draw",
        f"--window-size={width},{height}",
        f"--force-device-scale-factor={scale}",
        f"--screenshot={out_path}",
        url,
    ]
    subprocess.run(cmd, check=True, timeout=20, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with Image.open(out_path) as im:
        w, h = im.size
        target_w, target_h = width * scale, height * scale
        if w != target_w or h != target_h:
            im = im.crop((0, 0, min(w, target_w), min(h, target_h)))
            im.save(out_path)
    print(f"Captured: {out_name} -> {target_w}x{target_h} (ratio={width/height:.2f})")


def main():
    step_simulation()
    # 1. Mapa Desktop (slot 24.6 x 13.0 cm -> ratio 1.89)
    capture(f"{BASE_URL}/", "novo_site_desktop_mapa.png", 1140, 602, scale=2)
    # 2. Cockpit Tracker (slot 21.6 x 13.0 cm -> ratio 1.66)
    capture(f"{BASE_URL}/tracker?demo=1", "novo_site_tracker_eduroam.png", 1000, 602, scale=2)
    # 3. Mobile PWA focado no mapa + ETA (slot 9.4 x 14.6 cm -> ratio 0.64)
    capture(f"{BASE_URL}/", "novo_site_mobile_pwa.png", 560, 870, scale=2)
    # 4. Itinerário / 12 Paradas focado (slot 14.1 x 14.6 cm -> ratio 0.97)
    capture(f"{BASE_URL}/?tab=itinerario", "novo_site_itinerario.png", 680, 704, scale=2)


if __name__ == "__main__":
    main()
