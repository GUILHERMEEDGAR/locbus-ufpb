"""
Atualiza APENAS as 4 imagens da seção '4. Resultados e Discussão' e adiciona a logo GPEnSE
em Poster_LocBUS_FEE_2026_v1.pptx, preservando 100% da formatação original do professor.
"""
import shutil
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Cm

V1_PATH = Path(r"c:\Users\guilherme\Documents\Poster_LocBUS_FEE_2026_v1.pptx")
BACKUP_PATH = Path(r"c:\Users\guilherme\Documents\Poster_LocBUS_FEE_2026_v1_BACKUP.pptx")
ASSETS_DIR = Path(r"e:\prof3\apresentacao_15min\assets")

REPLACEMENTS = {
    47: ASSETS_DIR / "novo_site_desktop_mapa.png",
    50: ASSETS_DIR / "novo_site_tracker_eduroam.png",
    53: ASSETS_DIR / "novo_site_mobile_pwa.png",
    56: ASSETS_DIR / "novo_site_itinerario.png",
}
GPENSE_LOGO = ASSETS_DIR / "logo_gpense.png"


def fit_preserve_aspect(box_left, box_top, box_w, box_h, img_path: Path):
    """Centraliza a imagem dentro da caixa original preservando 100% a proporção (sem distorção)."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    img_ratio = iw / ih
    box_ratio = box_w / box_h
    if img_ratio >= box_ratio:
        new_w = box_w
        new_h = box_w / img_ratio
        new_left = box_left
        new_top = box_top + (box_h - new_h) / 2
    else:
        new_h = box_h
        new_w = box_h * img_ratio
        new_top = box_top
        new_left = box_left + (box_w - new_w) / 2
    return new_left, new_top, new_w, new_h


def main():
    if not BACKUP_PATH.exists():
        shutil.copy2(V1_PATH, BACKUP_PATH)
        print("Backup created:", BACKUP_PATH)

    prs = Presentation(str(V1_PATH))
    slide = prs.slides[0]

    # Captura metadados das 4 imagens antes de remover (para manter índices exatos)
    targets = []
    for idx, img_path in REPLACEMENTS.items():
        sh = slide.shapes[idx]
        assert sh.shape_type == 13, f"Shape {idx} is not a PICTURE!"
        targets.append((sh, sh.left.cm, sh.top.cm, sh.width.cm, sh.height.cm, img_path))

    for sh, bx, by, bw, bh, img_path in targets:
        sp = sh._element
        sp.getparent().remove(sp)
        nx, ny, nw, nh = fit_preserve_aspect(bx, by, bw, bh, img_path)
        slide.shapes.add_picture(str(img_path), Cm(nx), Cm(ny), width=Cm(nw), height=Cm(nh))
        print(f"Replaced {img_path.name}: ({nx:.2f}, {ny:.2f}) {nw:.2f}x{nh:.2f} cm")

    # Adiciona logo GPEnSE ao lado da logo LocBUS no cabeçalho superior direito
    if GPENSE_LOGO.exists():
        slide.shapes.add_picture(str(GPENSE_LOGO), Cm(71.8), Cm(1.89), width=Cm(8.0), height=Cm(8.0))
        print("Added GPEnSE logo at (71.80, 1.89) 8.00x8.00 cm")

    prs.save(str(V1_PATH))
    print("Saved:", V1_PATH)


if __name__ == "__main__":
    main()
