"""Lokal testserver med stöd för Range-anrop (behövs för att spola i video).

Python http.server klarar inte Range, så videon går inte att spola där.
GitHub Pages stöder Range. Kör från repots rot:
  python3 .claude/skills/ny-utbildning/scripts/lokal_server.py [port]   (standard 8090)
"""
import http.server, os, re, sys


class H(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        rng = self.headers.get('Range')
        path = self.translate_path(self.path)
        if not rng or not os.path.isfile(path):
            return super().send_head()
        m = re.match(r'bytes=(\d*)-(\d*)', rng)
        size = os.path.getsize(path)
        start = int(m.group(1)) if m.group(1) else 0
        end = min(int(m.group(2)) if m.group(2) else size - 1, size - 1)
        f = open(path, 'rb'); f.seek(start)
        self.send_response(206)
        self.send_header('Content-Type', self.guess_type(path))
        self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.send_header('Content-Length', str(end - start + 1))
        self.end_headers()
        self._range_left = end - start + 1
        return f

    def copyfile(self, source, outputfile):
        left = getattr(self, '_range_left', None)
        if left is None:
            return super().copyfile(source, outputfile)
        while left > 0:
            buf = source.read(min(65536, left))
            if not buf: break
            outputfile.write(buf); left -= len(buf)
        self._range_left = None

    def end_headers(self):
        self.send_header('Accept-Ranges', 'bytes'); super().end_headers()


port = int(sys.argv[1]) if len(sys.argv) > 1 else 8090
# Valfri adress som andra argument; 0.0.0.0 behövs för att nå servern från Windows-webbläsaren i WSL
host = sys.argv[2] if len(sys.argv) > 2 else '127.0.0.1'
print(f'http://localhost:{port}/')
http.server.ThreadingHTTPServer((host, port), H).serve_forever()
