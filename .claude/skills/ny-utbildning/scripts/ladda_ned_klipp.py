"""Hämta ElevenLabs-klippen, koppla dem till manusets segment och kontrollera längden.

Användning:
  uv run --with imageio-ffmpeg python ladda_ned_klipp.py MANUS.vtt KLIPPMAPP KÄLLA [KÄLLA ...]

KÄLLA är en eller flera JSON-filer, antingen
  - svaret från creative_get_flow_run_status (sparat till fil; klippen kopplas
    till segmenten via texten i "prompt"), eller
  - en egen karta {"1": "https://...mp3", "2": "...", ...} (segmentnummer -> adress).

Skriver KLIPPMAPP/segNN.mp3 och KLIPPMAPP/plan.json, och listar segment där
klippet är längre än luckan. Ett klipp som redan finns laddas inte ned igen;
ta bort filen för att byta ut ett klipp.
"""
import json, subprocess, sys
from pathlib import Path
from _ff import parse_vtt, probe

vtt, folder, sources = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
folder.mkdir(parents=True, exist_ok=True)
segs = parse_vtt(vtt)
by_text, by_num = {}, {}
for src in sources:
    d = json.load(open(src, encoding='utf-8'))
    if isinstance(d, dict) and 'media' in d:
        for m in d['media']:
            by_text[' '.join(m['prompt'].split())] = m.get('url') or m.get('master_url')
    else:
        for k, v in d.items():
            by_num[int(k)] = v

plan, over, missing = [], [], []
for n, s, e, txt in segs:
    fn = folder / f'seg{n:02d}.mp3'
    url = by_num.get(n) or by_text.get(txt)
    if not fn.exists():
        if not url:
            missing.append(n); continue
        subprocess.run(['curl', '-sfL', '-o', str(fn), url], check=True)
    dur = probe(fn)['duration']
    lucka = e - s
    flag = 'ÖVER' if dur > lucka else ''
    if flag: over.append(n)
    print(f'{n:3d}  lucka {lucka:5.1f} s  klipp {dur:5.2f} s  marginal {lucka - dur:5.2f} s  {flag}')
    plan.append({'n': n, 'start': s, 'end': e, 'file': fn.name, 'dur': dur, 'text': txt})
json.dump(plan, open(folder / 'plan.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'\n{len(plan)} klipp i {folder}/plan.json')
if missing: print('Saknar klipp för segment:', missing)
if over: print('För långa (korta texten och gör om klippet):', over)
sys.exit(1 if missing or over else 0)
