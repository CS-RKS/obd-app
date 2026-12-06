"""Local, offline database inspector. No vehicle commands or remote API."""
import hashlib
import io
import json
import tempfile
import zipfile
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 32 * 1024 * 1024
HOST = '127.0.0.1'
PORT = 8765


def inspect_database(name, data):
    ext = Path(name).suffix.lower()
    result = {'filename': Path(name).name, 'sha256': hashlib.sha256(data).hexdigest(),
              'bytes': len(data), 'format': ext, 'compatibility': 'unverified'}
    if ext == '.dbc':
        import cantools
        db = cantools.database.load_string(data.decode('utf-8-sig'), database_format='dbc')
        result.update(messages=[{'name': m.name, 'frame_id': hex(m.frame_id),
                                 'signals': [s.name for s in m.signals]}
                                for m in db.messages[:500]], count=len(db.messages))
    elif ext in ('.pdx', '.odx', '.odx-d'):
        import odxtools
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ('input' + ext)
            path.write_bytes(data)
            if ext == '.pdx':
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    if len(z.infolist()) > 5000 or sum(x.file_size for x in z.infolist()) > 128 * 1024 * 1024:
                        raise ValueError('PDX exceeds expanded size limit')
                db = odxtools.load_pdx_file(str(path))
            else:
                db = odxtools.load_odx_d_file(str(path))
            result.update(ecus=[{'name': e.short_name, 'services': [s.short_name for s in e.services][:1000]}
                                for e in list(db.ecus)[:500]], count=len(db.ecus))
    else:
        raise ValueError('Unsupported format. SMR-D needs an authorized compatible parser.')
    return result


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, obj):
        data = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def valid_host(self):
        return self.headers.get('Host') in {f'127.0.0.1:{PORT}', f'localhost:{PORT}'}

    def do_GET(self):
        if not self.valid_host():
            return self.send_json(403, {'error': 'Local host only'})
        if self.path == '/api/status':
            return self.send_json(200, {'mode': 'offline', 'vehicle_connected': False})
        name = self.path.split('?')[0]
        if name == '/':
            name = '/mercedes.html'
        if name not in {'/index.html', '/config.html', '/mercedes.html'}:
            return self.send_json(404, {'error': 'Not found'})
        data = (ROOT / name[1:]).read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if not self.valid_host() or self.headers.get('Origin') not in {f'http://127.0.0.1:{PORT}', f'http://localhost:{PORT}'}:
            return self.send_json(403, {'error': 'Same-origin local requests only'})
        if self.path != '/api/inspect':
            return self.send_json(404, {'error': 'Not found'})
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if not 0 < n <= MAX_BYTES:
                raise ValueError('File must be between 1 byte and 32 MiB')
            name = self.headers.get('X-Filename', '')
            self.connection.settimeout(15)
            result = inspect_database(name, self.rfile.read(n))
            self.send_json(200, result)
        except ImportError:
            self.send_json(503, {'error': 'Install backend/requirements.txt first'})
        except Exception as exc:
            self.send_json(400, {'error': str(exc)[:500]})


if __name__ == '__main__':
    print(f'Open http://{HOST}:{PORT}/mercedes.html')
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
