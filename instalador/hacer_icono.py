"""Dibuja el icono de AbarrotesPOS (tiendita con toldo) en .ico de varios tamaños."""
import sys

from PIL import Image, ImageDraw

AZUL, BLANCO, ROJO, AMARILLO = (37, 99, 235), (255, 255, 255), (239, 68, 68), (250, 204, 21)
S = 256
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle([8, 8, S - 8, S - 8], radius=52, fill=AZUL)
d.rectangle([52, 118, 204, 206], fill=BLANCO)                       # local
for i in range(6):                                                   # toldo a rayas
    x0 = 44 + i * 28
    d.polygon([(x0, 78), (x0 + 28, 78), (x0 + 28, 118), (x0, 118)],
              fill=ROJO if i % 2 == 0 else BLANCO)
d.rectangle([110, 150, 146, 206], fill=AZUL)                         # puerta
d.rectangle([66, 136, 98, 166], fill=AMARILLO)                       # ventana
d.rectangle([158, 136, 190, 166], fill=AMARILLO)
for x, h in ((70, 20), (86, 34), (102, 48)):                         # barras de venta
    d.rectangle([x + 100, 226 - h - 10, x + 110, 226 - 10], fill=AMARILLO)
im.save(sys.argv[1] if len(sys.argv) > 1 else "icono.ico",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
