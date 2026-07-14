"""mock_server.py -- local gate endpoint for testing. ?mode=pass|fail|malformed."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs


class _H(BaseHTTPRequestHandler):
    last_body = None

    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0))
        _H.last_body = self.rfile.read(n)
        mode = (parse_qs(urlparse(self.path).query).get('mode', ['pass'])[0])
        if mode == 'fail':
            body = {'pass': False, 'score': 0.3, 'message': 'below bar'}
        elif mode == 'malformed':
            body = {'score': 0.9}
        else:
            body = {'pass': True, 'score': 0.8, 'message': 'ok'}
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def make_server():
    return HTTPServer(('127.0.0.1', 0), _H)
