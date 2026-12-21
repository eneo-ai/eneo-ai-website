"""Plocka ut ljudspåret ur en video som mono-mp3 (för transkribering).

  uv run --with imageio-ffmpeg python extrahera_ljud.py VIDEO UT.mp3
"""
import sys
from pathlib import Path
from _ff import run, probe

r = run(['-y', '-i', sys.argv[1], '-vn', '-ac', '1', '-b:a', '64k', sys.argv[2]])
if r.returncode:
    sys.exit(r.stderr[-1500:])
print(f'{sys.argv[2]}: {probe(sys.argv[2])["duration"]:.1f} s, {Path(sys.argv[2]).stat().st_size} byte')
