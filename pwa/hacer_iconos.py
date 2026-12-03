"""Iconos de la app instalable (Android, iPhone/iPad y escritorio), mismo dibujo que el instalador.

    python pwa/hacer_iconos.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

AZUL, BLANCO, ROJO, AMARILLO = (37, 99, 235), (255, 255, 255), (239, 68, 68), (250, 204, 21)
CARPETA = Path(__file__).resolve().parent / "iconos"


def dibujo(fondo_completo: bool, k: float = 2.0) -> Image.Image:
    """Tiendita con toldo en 512 px. k = escala del dibujo (más chica en los iconos 'maskable')."""
    S = 512
    im = Image.new("RGBA", (S, S), AZUL + (255,) if fondo_completo else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if not fondo_completo:
        d.rounded_rectangle([16, 16, S - 16, S - 16], radius=104, fill=AZUL)
    ox, oy = (0, 0) if not fondo_completo else (S / 2 - 128 * k, S / 2 - 142 * k)   # centrado

    def r(x0, y0, x1, y1, c):
        d.rectangle([ox + x0 * k, oy + y0 * k, ox + x1 * k, oy + y1 * k], fill=c)
    r(52, 118, 204, 206, BLANCO)
    for i in range(6):
        x0 = 44 + i * 28
        r(x0, 78, x0 + 28, 118, ROJO if i % 2 == 0 else BLANCO)
    r(110, 150, 146, 206, AZUL)
    r(66, 136, 98, 166, AMARILLO)
    r(158, 136, 190, 166, AMARILLO)
    return im


if __name__ == "__main__":
    CARPETA.mkdir(exist_ok=True)
    normal = dibujo(False)
    normal.resize((192, 192), Image.LANCZOS).save(CARPETA / "icono-192.png")
    normal.save(CARPETA / "icono-512.png")
    dibujo(True, k=1.7).save(CARPETA / "icono-maskable-512.png")
    apple = dibujo(True, k=1.9).convert("RGB").resize((180, 180), Image.LANCZOS)
    apple.save(CARPETA / "apple-touch-icon.png")
    normal.resize((32, 32), Image.LANCZOS).save(CARPETA / "favicon-32.png")
    print("iconos en", CARPETA)
