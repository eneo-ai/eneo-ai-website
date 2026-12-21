"""Bygg utbildningens skärmbilder och steg-data ur en steglista.

Användning:
  uv run --with imageio-ffmpeg --with pillow python bygg_utbildning.py STEG.json \
      --video REPO/public/video/utbildning/SLUG.mp4 \
      --bilder REPO/public/images/utbildning/SLUG \
      --sida REPO/utbildning/SLUG.html \
      [--granska ARBETSMAPP/granska]

STEG.json:
{
  "chapters": ["Kapitel 1", "Kapitel 2"],
  "steps": [
    {"ch": 0, "t": 0.5, "title": "Bifoga en fil",
     "text": "... Klicka på gemet i frågerutan.",
     "target": {"r": [367, 473, 34, 34], "l": "Bifoga fil"}},
    {"ch": 1, "t": 22.0, "title": "Läs analysen", "text": "... Klicka på ytorna.",
     "spots": [{"r": [378, 195, 609, 255], "l": "Tabellen", "d": "Förklaring ..."}],
     "prompt": "Frågan som skickas (valfritt)",
     "blur": [[0, 40, 54, 600]],
     "v": 20.5}
  ]
}
  t      tidpunkt (s) i webbvideon där skärmbilden tas
  r      yta som [x, y, bredd, höjd] i videons pixlar
  v      (valfritt) var "Se det här i videon" börjar; standard t - 1,5 s
  blur   (valfritt) rutor [x0, y0, x1, y1] som suddas (profilbilder, andra fönster)

Bildrutan tas ur samma video som visas på sidan, så tiderna stämmer överens.
--granska ritar ut alla ytor på bilderna, för att kontrollera dem innan sidan testas.
"""
import argparse, json, re, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from _ff import run, probe, font

p = argparse.ArgumentParser()
p.add_argument('steg'); p.add_argument('--video', required=True)
p.add_argument('--bilder', required=True); p.add_argument('--sida')
p.add_argument('--granska')
a = p.parse_args()

spec = json.load(open(a.steg, encoding='utf-8'))
info = probe(a.video)
W, H = info['width'], info['height']
out = Path(a.bilder); out.mkdir(parents=True, exist_ok=True)
for f in out.glob('steg-*.webp'):
    f.unlink()
if a.granska:
    Path(a.granska).mkdir(parents=True, exist_ok=True)


def crop_for(rects):
    """Utsnitt för "Zooma in": runt ytorna, minst 700 px brett, i bildens proportioner."""
    x0 = min(r[0] for r in rects); y0 = min(r[1] for r in rects)
    x1 = max(r[0] + r[2] for r in rects); y1 = max(r[1] + r[3] for r in rects)
    w = max(x1 - x0 + 240, 700); cx = (x0 + x1) / 2; cy = (y0 + y1) / 2; h = w * H / W
    if w >= W * 0.92:
        return [0, 0, W]
    x = min(max(cx - w / 2, 0), W - w); y = min(max(cy - h / 2, 0), H - h)
    return [round(x), round(y), round(w)]


problems = []
steps = []
tmp = Path(tempfile.mkdtemp())
for k, s in enumerate(spec['steps'], 1):
    t = float(s['t'])
    if t > info['duration']:
        problems.append(f'Steg {k}: t={t} ligger efter videons slut ({info["duration"]:.1f} s)')
        continue
    png = tmp / f'{k}.png'
    run(['-y', '-ss', f'{t:.3f}', '-i', a.video, '-frames:v', '1', str(png)], check=True)
    im = Image.open(png).convert('RGB')
    for b in s.get('blur', []):
        reg = im.crop(tuple(b)).filter(ImageFilter.GaussianBlur(10)); im.paste(reg, tuple(b[:2]))
    fn = f'steg-{k:02d}.webp'
    im.save(out / fn, 'WEBP', quality=82, method=6)

    st = {'ch': s['ch'], 'img': fn, 'title': s['title'], 'text': s['text'],
          'v': s.get('v', max(0, round(t - 1.5, 1)))}
    if s.get('prompt'):
        st['prompt'] = s['prompt']
    if 'target' in s:
        st['target'] = s['target']; rects = [s['target']['r']]
    elif 'spots' in s:
        st['spots'] = s['spots']; rects = [x['r'] for x in s['spots']]
    else:
        problems.append(f'Steg {k}: saknar både target och spots'); rects = [[0, 0, W, H]]
    for r in rects:
        if r[0] < 0 or r[1] < 0 or r[0] + r[2] > W or r[1] + r[3] > H:
            problems.append(f'Steg {k}: ytan {r} går utanför bilden {W}x{H}')
        if 'target' in s and (r[2] < 24 or r[3] < 20):
            problems.append(f'Steg {k}: målytan {r} är mycket liten, kontrollera')
    st['crop'] = crop_for(rects)
    steps.append(st)

    if a.granska:
        g = im.copy(); d = ImageDraw.Draw(g); f = font(16)
        for n, r in enumerate(rects, 1):
            d.rectangle([r[0], r[1], r[0] + r[2], r[1] + r[3]], outline='#ff6a00', width=3)
            d.rectangle([r[0], r[1] - 22, r[0] + 22, r[1]], fill='#ff6a00')
            d.text((r[0] + 6, r[1] - 21), str(n), fill='white', font=f)
        d.rectangle([0, 0, W, 26], fill='#14213a')
        d.text((8, 4), f'Steg {k} (t={t} s): {s["title"]}', fill='white', font=f)
        g.save(Path(a.granska) / f'granska-{k:02d}.png')

data = {'width': W, 'height': H, 'chapters': spec['chapters'], 'steps': steps}
used = sorted({s['ch'] for s in steps})
if used != list(range(len(spec['chapters']))):
    problems.append(f'Kapitel som används: {used}, men det finns {len(spec["chapters"])} kapitel')
js = json.dumps(data, ensure_ascii=False)
Path(a.steg).with_suffix('.data.json').write_text(js, encoding='utf-8')

if a.sida:
    html = Path(a.sida).read_text(encoding='utf-8')
    pat = r'(<script type="application/json" id="ut-data">)(.*?)(</script>)'
    if not re.search(pat, html, re.S):
        problems.append(f'Hittade inte <script id="ut-data"> i {a.sida}')
    else:
        html = re.sub(pat, lambda m: m.group(1) + js + m.group(3), html, flags=re.S)
        Path(a.sida).write_text(html, encoding='utf-8')
        print('Steg-datan är inlagd i', a.sida)

print(f'{len(steps)} steg i {len(spec["chapters"])} kapitel, bilder {W}x{H} i {out}')
for c, name in enumerate(spec['chapters']):
    print(f'  {c + 1}. {name}: {sum(1 for s in steps if s["ch"] == c)} steg')
if problems:
    print('\nATT ÅTGÄRDA:'); [print(' -', x) for x in problems]; sys.exit(1)
