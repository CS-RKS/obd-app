"""Local, offline diagnostic backend. Read-only.

Serves the static pages locally and exposes read-only helpers:
database inspection (ODX/PDX/DBC), network adapter listing, ping,
and DoIP vehicle discovery + UDS read (ReadDataByIdentifier / ReadDTC).
There is NO endpoint that writes, codes, flashes or unlocks anything.
"""
import hashlib
import io
import json
import sys
import tempfile
import zipfile
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import doip  # noqa: E402
import netutil  # noqa: E402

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


def doip_read(req):
    """Read-only DoIP/UDS: routing activation + ReadDataByIdentifier + ReadDTC."""
    ip = str(req.get('ip', ''))
    if not netutil.is_allowed_target(ip):
        return {'ok': False, 'error': 'Target must be a private / link-local vehicle address.'}
    port = int(req.get('port', 13400))
    source = int(req.get('source', 0x0E00))
    target = int(req.get('target', 0x1001))
    c = doip.DoIPClient(ip, port=port, source=source, target=target, timeout=float(req.get('timeout', 5)))
    try:
        c.connect()
        entity = c.routing_activation()
        ids = c.read_identification()
        dtc = c.read_dtc()
        return {'ok': True, 'ip': ip, 'routing_entity': f'0x{entity:04X}',
                'target': f'0x{target:04X}', 'identification': ids, 'dtc': dtc,
                'writes_enabled': False, 'log': c.log}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)[:300], 'log': c.log}
    finally:
        c.close()


def run_doip_selftest():
    """Start the local simulator and exercise the read-only client. No vehicle."""
    import time
    sim = doip.DoIPSimulator(port=13401)
    sim.start()
    sim.ready.wait(3)
    time.sleep(0.2)
    c = doip.DoIPClient('127.0.0.1', port=13401, target=sim.logical)
    try:
        c.connect()
        entity = c.routing_activation()
        ids = c.read_identification()
        dtc = c.read_dtc()
        vin = ids.get('F190', {})
        return {'ok': True, 'simulated': True, 'routing_entity': f'0x{entity:04X}',
                'vin': vin.get('ascii'), 'part_number': ids.get('F187', {}).get('ascii'),
                'dtc_count': len(dtc.get('dtcs', [])), 'log_lines': len(c.log)}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)[:300]}
    finally:
        c.close()
        sim.stop()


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
            return self.send_json(200, {'mode': 'offline', 'vehicle_connected': False,
                                        'writes_enabled': False, 'doip': True})
        if self.path == '/api/net/adapters':
            return self.send_json(200, netutil.list_adapters())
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
        if self.path not in ('/api/inspect', '/api/net/ping', '/api/doip/read', '/api/doip/selftest'):
            return self.send_json(404, {'error': 'Not found'})
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if not 0 < n <= MAX_BYTES:
                raise ValueError('Body must be between 1 byte and 32 MiB')
            body = self.rfile.read(n)
            if self.path == '/api/inspect':
                self.connection.settimeout(15)
                return self.send_json(200, inspect_database(self.headers.get('X-Filename', ''), body))
            req = json.loads(body.decode('utf-8'))
            if self.path == '/api/net/ping':
                return self.send_json(200, netutil.ping(str(req.get('ip', '')), int(req.get('count', 4))))
            if self.path == '/api/doip/selftest':
                return self.send_json(200, run_doip_selftest())
            if self.path == '/api/doip/read':
                return self.send_json(200, doip_read(req))
        except ImportError:
            self.send_json(503, {'error': 'Install backend/requirements.txt first'})
        except Exception as exc:
            self.send_json(400, {'error': str(exc)[:500]})


if __name__ == '__main__':
    print(f'Open http://{HOST}:{PORT}/mercedes.html')
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
