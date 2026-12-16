"""Local web interface. Start with: python supermarket.py"""
import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import urlparse
from testing import validate_case, normalize_expected

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'my_tests.json'
LOCK = Lock()


def load():
    with LOCK:
        return json.loads(DB.read_text(encoding='utf-8')) if DB.exists() else []


def save(records):
    if not isinstance(records, list):
        raise ValueError('Tests must be a list')
    ids = set()
    for record in records:
        if not isinstance(record['id'], str) or record['id'] in ids:
            raise ValueError('Duplicate or invalid test ID')
        ids.add(record['id'])
        validate_case(record['case'])
        record['expected'] = normalize_expected(record['expected'])
    with LOCK:
        tmp = DB.with_suffix('.tmp')
        tmp.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding='utf-8')
        tmp.replace(DB)


def run(record):
    try:
        p = subprocess.run([sys.executable, str(ROOT / 'testing.py')], cwd=ROOT,
                           input=json.dumps(record['case']), text=True, capture_output=True, timeout=3,
                           env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
        if p.returncode:
            return {'error': p.stderr[-1000:] or 'Python process failed'}
        result = json.loads(p.stdout)
        if 'error' in result:
            return result
        result['passed'] = result['actual'] == normalize_expected(record['expected'])
        return result
    except subprocess.TimeoutExpired:
        return {'error': 'Execution exceeded 3 seconds'}
    except Exception as exc:
        return {'error': str(exc)}


class Handler(BaseHTTPRequestHandler):
    def respond(self, obj, status=200):
        data = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/':
            data = (ROOT / 'index.html').read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif path == '/api/tests':
            self.respond(load())
        else:
            self.respond({'error': 'Not found'}, 404)

    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length > 2_000_000:
                raise ValueError('Request too large')
            data = json.loads(self.rfile.read(length))
            path = urlparse(self.path).path
            if path == '/api/tests':
                save(data)
                self.respond({'ok': True})
            elif path == '/api/run':
                records = load()
                if data.get('id') is not None:
                    records = [r for r in records if r['id'] == data['id']]
                self.respond({r['id']: run(r) for r in records})
            else:
                self.respond({'error': 'Not found'}, 404)
        except Exception as exc:
            self.respond({'error': str(exc)}, 400)


if __name__ == '__main__':
    print('Open port 8000 in Codespaces (keep the port private).', flush=True)
    ThreadingHTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
