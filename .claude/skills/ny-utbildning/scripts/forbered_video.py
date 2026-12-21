"""Steg 1: förbered en skärminspelning för analys.

Användning:
  uv run --with imageio-ffmpeg --with pillow python forbered_video.py VIDEO ARBETSMAPP

Skapar i ARBETSMAPP:
  info.json        längd, storlek, bildfrekvens, om det finns ljud
  bildrutor/       en PNG var 0,5 s (0001.png = 0,0 s, 0002.png = 0,5 s ...)
  ark/ark-NN.png   kontaktark: 20 bildrutor per ark, en per sekund, med tidsstämpel
  scener.txt       tidpunkter där bilden ändras tydligt (bra kandidater till steg)
"""
import json, os, re, sys
from pathlib import Path
from PIL import Image, ImageDraw
from _ff import run, probe, font

video, work = Path(sys.argv[1]), Path(sys.argv[2])
(work / 'bildrutor').mkdir(parents=True, exist_ok=True)
(work / 'ark').mkdir(exist_ok=True)

info = probe(video)
json.dump(info, open(work / 'info.json', 'w'), indent=1)
print('Video:', info)

# Bildrutor var 0,5 s, i full storlek (skärmbilderna i utbildningen tas härifrån)
for f in (work / 'bildrutor').glob('*.png'):
    f.unlink()
run(['-y', '-i', str(video), '-vf', 'fps=2', str(work / 'bildrutor' / '%04d.png')], check=True)
frames = sorted((work / 'bildrutor').glob('*.png'))
print(len(frames), 'bildrutor (0,5 s mellanrum)')

# Scenbyten: var i videon bilden ändras tydligt
err = run(['-i', str(video), '-vf', "select='gt(scene,0.015)',showinfo", '-f', 'null', '-']).stderr
times = [float(x) for x in re.findall(r'pts_time:([\d.]+)', err)]
with open(work / 'scener.txt', 'w') as f:
    for t in times:
        f.write(f'{t:7.2f} s  (bildruta {int(t * 2) + 1:04d}.png)\n')
print(len(times), 'scenbyten ->', work / 'scener.txt')

# Kontaktark: en bildruta per sekund, 5 x 4 per ark, med tidsstämpel
for f in (work / 'ark').glob('*.png'):
    f.unlink()
per_sec = frames[::2]
TW = 360
th = round(TW * info['height'] / info['width']) if info['width'] else 208
COLS, ROWS = 5, 4
for a in range(0, len(per_sec), COLS * ROWS):
    chunk = per_sec[a:a + COLS * ROWS]
    sheet = Image.new('RGB', (COLS * TW, ROWS * (th + 24)), 'white')
    d = ImageDraw.Draw(sheet)
    f = font(14)
    for k, fp in enumerate(chunk):
        idx = int(fp.stem) - 1          # 0-baserat bildindex
        t = idx / 2
        im = Image.open(fp).convert('RGB').resize((TW, th))
        x, y = (k % COLS) * TW, (k // COLS) * (th + 24)
        sheet.paste(im, (x, y + 24))
        d.rectangle([x, y, x + TW - 1, y + 23], fill='#14213a')
        d.text((x + 6, y + 5), f'{t:6.1f} s   bildruta {fp.name}', fill='white', font=f)
        d.rectangle([x, y, x + TW - 1, y + th + 23], outline='#888')
    sheet.save(work / 'ark' / f'ark-{a // (COLS * ROWS) + 1:02d}.png')
print(len(list((work / 'ark').glob('*.png'))), 'kontaktark ->', work / 'ark')
