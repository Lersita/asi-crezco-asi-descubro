"""Segundo tiro en la doble 7 del libro 9: copia de Rula dentro del cuadrado y curva que pasa sobre el triángulo."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, sys
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
W, H = im.size
CX, CY, R = 1843, 1025, 122            # Rula del primer tiro
# color de la curva existente
a = np.array(im.convert("RGB")).astype(int)
zona = a[780:830, 1250:1350].reshape(-1, 3)
osc = zona[zona.sum(1) < 200]
col = tuple(int(v) for v in np.median(osc, 0)) if len(osc) else (40, 48, 80)
print("color curva", col, len(osc))
# segunda Rula: un poco más grande (está más cerca)
esc = 1.08
X2, BOT2 = 2120, 1290
R2 = int(R * esc); Y2 = BOT2 - R2
pel = im.crop((CX - R - 4, CY - R - 4, CX + R + 4, CY + R + 4))
m = Image.new("L", pel.size, 0); ImageDraw.Draw(m).ellipse((5, 5, pel.size[0] - 5, pel.size[1] - 5), fill=255)
m = m.filter(ImageFilter.GaussianBlur(1.5))
pel.putalpha(m)
pel = pel.resize((int(pel.size[0] * esc), int(pel.size[1] * esc)), Image.LANCZOS)
# sombra suave en las baldosas
som = Image.new("L", (W, H), 0)
ImageDraw.Draw(som).ellipse((X2 - R2 * 0.85, BOT2 - R2 * 0.16, X2 + R2 * 0.85, BOT2 + R2 * 0.14), fill=95)
som = som.filter(ImageFilter.GaussianBlur(10))
oscuro = Image.new("RGBA", (W, H), (90, 45, 25, 255)); oscuro.putalpha(som)
im = Image.alpha_composite(im, oscuro)
im.alpha_composite(pel, (X2 - pel.size[0] // 2, Y2 - pel.size[1] // 2))
# curva del segundo tiro (más alta y más larga), afinada en las puntas
K = 3
capa = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
p0, p1, p2 = (1075, 790), (1750, 40), (X2 - R2 * 0.25, Y2 - R2 * 0.97)
N = 900
for i in range(N + 1):
    t = i / N
    x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
    y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
    r = (2 + 5.5 * min(1, 3 * t) * min(1, 3 * (1 - t) + .35)) * K
    d.ellipse((x * K - r, y * K - r, x * K + r, y * K + r), fill=col + (255,))
capa = capa.resize((W, H), Image.LANCZOS)
im = Image.alpha_composite(im, capa)
im.save(dst)
print("ok", dst)
