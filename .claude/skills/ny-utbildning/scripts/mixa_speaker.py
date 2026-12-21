"""Lägg speakerklippen på videon, vart och ett på sin starttid.

Användning:
  uv run --with imageio-ffmpeg python mixa_speaker.py VIDEO.mp4 KLIPPMAPP UT.mp4

Läser KLIPPMAPP/plan.json (från ladda_ned_klipp.py). Bara bildspåret tas från
VIDEO.mp4, så det går bra att mixa om mot en video som redan har ljud.
Bilden kodas inte om. Ljudet normaliseras till -16 LUFS (lagom för webbvideo),
monokanal AAC 96 kbit/s, och fylls ut med tystnad så att videon behåller sin
fulla längd.
"""
import json, sys
from pathlib import Path
from _ff import run, probe

video, folder, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
plan = json.load(open(folder / 'plan.json', encoding='utf-8'))
args = ['-y', '-i', video]
for p in plan:
    args += ['-i', str(folder / p['file'])]
fl = [f"[{i}:a]aresample=48000,adelay={int(round(p['start'] * 1000))}:all=1[a{i}]" for i, p in enumerate(plan, 1)]
fl.append(''.join(f'[a{i}]' for i in range(1, len(plan) + 1)) +
          f'amix=inputs={len(plan)}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,apad[aout]')
args += ['-filter_complex', ';'.join(fl), '-map', '0:v', '-map', '[aout]', '-c:v', 'copy',
         '-c:a', 'aac', '-b:a', '96k', '-ac', '1', '-shortest', '-movflags', '+faststart', out]
r = run(args)
if r.returncode:
    sys.exit(r.stderr[-1500:])
a, b = probe(video), probe(out)
print(f'{out}: {b["duration"]:.1f} s (videon {a["duration"]:.1f} s), ljud: {b["has_audio"]}, '
      f'{Path(out).stat().st_size / 1e6:.1f} MB')
if abs(a['duration'] - b['duration']) > 0.2:
    sys.exit('Längden skiljer sig från originalet - kontrollera')
