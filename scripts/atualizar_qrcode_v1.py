"""
Atualiza os 2 QR Codes de Poster_LocBUS_FEE_2026_v1.pptx para apontarem para
https://www.cear.ufpb.br/gpense/locbus/, preservando posições e formatação.
"""
from pathlib import Path
import qrcode
from pptx import Presentation

V1_PATH = Path(r"c:\Users\guilherme\Documents\Poster_LocBUS_FEE_2026_v1.pptx")
QR_OUT = Path(r"e:\prof3\apresentacao_15min\assets\qr_code_gpense_locbus.png")
TARGET_URL = "https://www.cear.ufpb.br/gpense/locbus/"


def generate_qr():
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=20,
        border=2,
    )
    qr.add_data(TARGET_URL)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0F172A", back_color="white")
    img.save(QR_OUT)
    print("Generated QR:", QR_OUT, "->", TARGET_URL)


def main():
    generate_qr()
    prs = Presentation(str(V1_PATH))
    slide = prs.slides[0]

    # Localiza os 2 QR codes pelas coordenadas (canto direito abaixo de y=85 cm)
    qr_shapes = [
        sh for sh in slide.shapes
        if sh.shape_type == 13 and sh.left.cm > 70 and sh.top.cm > 85
    ]
    assert len(qr_shapes) == 2, f"Esperava 2 QR codes, encontrei {len(qr_shapes)}"

    coords = [(sh, sh.left, sh.top, sh.width, sh.height) for sh in qr_shapes]
    for sh, left, top, width, height in coords:
        sp = sh._element
        sp.getparent().remove(sp)
        slide.shapes.add_picture(str(QR_OUT), left, top, width=width, height=height)
        print(f"Replaced QR at ({left.cm:.2f}, {top.cm:.2f}) {width.cm:.2f}x{height.cm:.2f} cm")

    prs.save(str(V1_PATH))
    print("Saved:", V1_PATH)


if __name__ == "__main__":
    main()
