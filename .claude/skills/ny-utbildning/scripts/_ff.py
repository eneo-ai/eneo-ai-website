"""Gemensamma hjälpfunktioner: ffmpeg via imageio-ffmpeg (ingen systeminstallation behövs)."""
import re, subprocess


def ffmpeg_exe():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(args, **kw):
    """Kör ffmpeg och returnera stderr (där ffmpeg skriver sin information)."""
    r = subprocess.run([ffmpeg_exe(), '-hide_banner', *args], capture_output=True, text=True, **kw)
    return r


def probe(path):
    """Längd (s), bredd, höjd, bildfrekvens och om filen har ett ljudspår."""
    err = run(['-i', str(path)]).stderr
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', err)
    dur = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)) if d else None
    v = re.search(r'Video: .*?, (\d{2,5})x(\d{2,5})', err)
    fps = re.search(r'([\d.]+) fps', err)
    return {
        'duration': dur,
        'width': int(v.group(1)) if v else None,
        'height': int(v.group(2)) if v else None,
        'fps': float(fps.group(1)) if fps else None,
        'has_audio': 'Audio:' in err,
    }


def parse_vtt(path):
    """Segment ur en WebVTT-fil: [(nummer, start, slut, text)]."""
    t = open(path, encoding='utf-8').read().replace('\r\n', '\n')

    def s(x):
        h, m, r = x.split(':')
        return int(h) * 3600 + int(m) * 60 + float(r)
    out = []
    for n, a, b, txt in re.findall(r'\n(\d+)\n([\d:.]+) --> ([\d:.]+)[^\n]*\n((?:.+\n?)+?)(?=\n|$)', t):
        out.append((int(n), s(a), s(b), ' '.join(txt.split())))
    return out


def font(size=15):
    """Typsnitt med svenska tecken för etiketter i kontaktark och granskningsbilder.
    Använder sajtens eget typsnitt i repot, annars DejaVu."""
    from pathlib import Path
    from PIL import ImageFont
    here = Path(__file__).resolve()
    for p in (here.parents[4] / 'public/fonts/plus-jakarta-sans-latin.woff2',
              Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')):
        try:
            return ImageFont.truetype(str(p), size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)
