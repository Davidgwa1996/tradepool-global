"""Local-only mock tests for the documentation release readiness checker."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import sys


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            b = b'<!doctype html><html><body>TradePool Test</body></html>'
        elif self.path == '/api/health/full':
            b = json.dumps({'frontend':'ready','backend':'ready','database':'reachable','financial_integrations':'disabled'}).encode()
        else:
            self.send_response(404); self.end_headers(); return
        self.send_response(200)
        self.send_header('Content-Type','application/json' if self.path != '/' else 'text/html')
        self.send_header('Content-Length',str(len(b)))
        self.end_headers(); self.wfile.write(b)

    def log_message(self, format, *args):
        return


def test_read_only_checker_mock():
    host = HTTPServer(('127.0.0.1',0),Handler)
    th=threading.Thread(target=host.serve_forever,daemon=True)
    th.start()
    try:
        script = Path(__file__).parent/'verify_public_release.py'
        r = subprocess.run([sys.executable,str(script),'--base-url',f'http://127.0.0.1:{host.server_port}','--allow-localhost'],capture_output=True,text=True,timeout=15)
        assert r.returncode == 0, r.stdout + r.stderr
        assert 'PASS: basic public app connectivity only.' in r.stdout
    finally:
        host.shutdown()


def test_reject_insecure_remote():
    script=Path(__file__).parent/'verify_public_release.py'
    r=subprocess.run([sys.executable,str(script),'--base-url','http://example.com'],capture_output=True,text=True,timeout=12)
    assert r.returncode == 1
    assert 'HTTPS origin only' in r.stderr
