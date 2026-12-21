"""Lägg ett koordinatrutnät över en bildruta, för att läsa av klickytor i pixlar.

Användning:
  uv run --with pillow python rutnat.py BILDRUTA.png UT.png [--steg 50] [--beskar x,y,b,h]

Med --beskar visas bara ett utsnitt (förstorat 2x), men etiketterna anger
fortfarande koordinater i hela bilden. Ytor anges i utbildningen som
[x, y, bredd, höjd] i bildens pixlar.
"""
import argparse
from PIL import Image, ImageDraw
from _ff import font

p = argparse.ArgumentParser()
p.add_argument('bild'); p.add_argument('ut')
p.add_argument('--steg', type=int, default=50)
p.add_argument('--beskar')
a = p.parse_args()
im = Image.open(a.bild).convert('RGB')
ox = oy = 0
scale = 1
if a.beskar:
    x, y, w, h = map(int, a.beskar.split(','))
    im = im.crop((x, y, x + w, y + h)); ox, oy = x, y
    scale = 2; im = im.resize((w * 2, h * 2), Image.LANCZOS)
d = ImageDraw.Draw(im, 'RGBA')
f = font(13)
st = a.steg if not a.beskar else max(10, a.steg // 5)
W, H = im.size
gx = (ox // st + 1) * st
while (gx - ox) * scale < W:
    X = (gx - ox) * scale
    major = gx % (st * 2 if not a.beskar else st * 5) == 0
    d.line([(X, 0), (X, H)], fill=(255, 0, 80, 150 if major else 60))
    if major: d.text((X + 2, 2), str(gx), fill=(200, 0, 60, 255), font=f)
    gx += st
gy = (oy // st + 1) * st
while (gy - oy) * scale < H:
    Y = (gy - oy) * scale
    major = gy % (st * 2 if not a.beskar else st * 5) == 0
    d.line([(0, Y), (W, Y)], fill=(0, 90, 255, 150 if major else 60))
    if major: d.text((2, Y + 2), str(gy), fill=(0, 60, 200, 255), font=f)
    gy += st
im.save(a.ut)
print('Sparad:', a.ut)
