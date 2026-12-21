"""Koda den redigerade videon för webben: utan ljud, 10 bilder/s, H.264, snabbstart.

Användning:
  uv run --with imageio-ffmpeg python koda_webbvideo.py REDIGERAD.mp4 REPO/public/video/utbildning/SLUG.mp4 \
      [--sudda x0,y0,x1,y1@t0-t1 ...]

Samma storlek i pixlar som originalet (skärmbilderna och klickytorna utgår
från den). Ljudet tas bort; speakerrösten läggs på senare med mixa_speaker.py.

--sudda suddar en ruta (pixlar i originalet) under ett tidsintervall i sekunder,
till exempel en filväljare som visar nätverksenheter eller webbläsarens
statusrad med en intern adress. Flaggan kan anges flera gånger. Skärmbilderna
tas ur webbvideon, så det som suddas här är suddat även i dem.
"""
import re
import sys
from pathlib import Path
from _ff import run, probe

args = sys.argv[1:]
rutor = []
while '--sudda' in args:
    i = args.index('--sudda')
    m = re.fullmatch(r'(\d+),(\d+),(\d+),(\d+)@([\d.]+)-([\d.]+)', args[i + 1])
    if not m:
        sys.exit(f"--sudda ska skrivas x0,y0,x1,y1@t0-t1, inte {args[i + 1]}")
    x0, y0, x1, y1 = map(int, m.groups()[:4])
    rutor.append((x0, y0, x1 - x0, y1 - y0, float(m.group(5)), float(m.group(6))))
    del args[i:i + 2]
src, out = Path(args[0]), Path(args[1])
out.parent.mkdir(parents=True, exist_ok=True)

vf = []
if rutor:
    # Varje ruta: beskär, sudda kraftigt och lägg tillbaka på samma plats under sitt intervall
    kedja, senast = [], '0:v'
    for n, (x, y, w, h, t0, t1) in enumerate(rutor):
        kedja.append(f'[{senast}]split[b{n}][k{n}];[k{n}]crop={w}:{h}:{x}:{y},gblur=sigma=12:steps=3[s{n}];'
                     f"[b{n}][s{n}]overlay={x}:{y}:enable='between(t,{t0},{t1})'[v{n}]")
        senast = f'v{n}'
    vf = ['-filter_complex', ';'.join(kedja), '-map', f'[{senast}]']
r = run(['-y', '-i', str(src), *vf, '-an', '-r', '10', '-c:v', 'libx264', '-preset', 'slow', '-crf', '28',
         '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)])
if r.returncode:
    sys.exit(r.stderr[-1500:])
i = probe(out)
print(f"{out}: {i['width']}x{i['height']}, {i['duration']:.1f} s, {out.stat().st_size / 1e6:.1f} MB"
      + (f", {len(rutor)} rutor suddade" if rutor else ""))
