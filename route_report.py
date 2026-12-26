"""Exercise local HTTP route handling concurrently using a real ephemeral loopback server, verify response bodies and summarize HTTP status codes."""
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.request import urlopen
from urllib.error import HTTPError
from collections import Counter
import json
from http_router import route

def base_run(data):

    class Handler(BaseHTTPRequestHandler):

        def log_message(self, *args):
            pass

        def do_GET(self):
            status, body = route(self.path)
            raw = json.dumps(body).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()

    def probe(path):
        if not path.startswith('/') or path.startswith('//'):
            raise ValueError('Local route required')
        try:
            with urlopen(f'http://127.0.0.1:{server.server_port}' + path, timeout=5) as response:
                return {'path': path, 'status': response.status, 'body': json.load(response)}
        except HTTPError as exc:
            return {'path': path, 'status': exc.code, 'body': json.load(exc)}
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(probe, data['paths']))
    finally:
        server.shutdown()
        server.server_close()
        thread.join(2)
    return {'responses': rows, 'status_counts': dict(Counter((str(r['status']) for r in rows)))}


from request_statistics import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
