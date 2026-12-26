import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def route(path):
    if path == '/health':
        return (200, {'status': 'ok'})
    if path == '/':
        return (200, {'name': 'threaded-server'})
    return (404, {'error': 'not found'})

def serve(port=9090):

    class Handler(BaseHTTPRequestHandler):

        def do_GET(self):
            status, data = route(self.path)
            body = json.dumps(data).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
if __name__ == '__main__':
    serve()
