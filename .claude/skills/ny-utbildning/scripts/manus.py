"""Speakermanus (WebVTT): kontrollera att texterna ryms, och gör textningsfilen.

  python manus.py kontroll MANUS.vtt [--ord-per-sek 1.9]
      Listar segment som troligen blir för långa för sin lucka.
  python manus.py textning MANUS.vtt REPO/public/video/utbildning/SLUG.sv.vtt
      Skriver en ren textningsfil (utan NOTE-block) för <track kind="captions">.

Manusformat: ett block per uppläst segment. Tiden före pilen är när rösten
börjar, tiden efter är när nästa segment börjar.
"""
import argparse, sys
from _ff import parse_vtt

p = argparse.ArgumentParser()
p.add_argument('cmd', choices=['kontroll', 'textning']); p.add_argument('vtt'); p.add_argument('ut', nargs='?')
p.add_argument('--ord-per-sek', type=float, default=1.9)
a = p.parse_args()
segs = parse_vtt(a.vtt)
if not segs:
    sys.exit('Hittade inga segment i ' + a.vtt)


def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f'{h:02d}:{m:02d}:{s:06.3f}'


if a.cmd == 'kontroll':
    bad = 0
    for i, (n, s, e, txt) in enumerate(segs):
        w = len(txt.split()); est = w / a.ord_per_sek + 0.4; lucka = e - s
        flag = 'FÖR LÅNG' if est > lucka - 0.3 else ''
        bad += bool(flag)
        print(f'{n:3d}  {ts(s)}  lucka {lucka:5.1f} s  {w:3d} ord  ~{est:5.1f} s  {flag}')
        if i and s < segs[i - 1][2] - 0.01:
            print(f'     Varning: segment {n} börjar före föregående segments slut')
    print(f'\n{len(segs)} segment, {bad} troligen för långa (vid {a.ord_per_sek} ord/s).')
    print(f'Tecken totalt: {sum(len(t) for *_, t in segs)}')
else:
    if not a.ut:
        sys.exit('Ange utfil')
    with open(a.ut, 'w', encoding='utf-8') as f:
        f.write('WEBVTT\n\n' + '\n\n'.join(f'{n}\n{ts(s)} --> {ts(e)}\n{txt}' for n, s, e, txt in segs) + '\n')
    print(f'{len(segs)} textningsrader ->', a.ut)
