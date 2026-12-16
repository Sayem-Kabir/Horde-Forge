"""Unscored factory test fixture. Never use as a BAND submission."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class Counter(BaseHTTPRequestHandler):
    def reply(self, status, data=None):
        body = json.dumps(data).encode() if data is not None else b""
        self.send_response(status)
        if body:
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.reply(200, {"status":"ok"})
        elif self.path == "/counter":
            self.reply(200, {"value":self.server.value})
        else:
            self.reply(404)

    def do_POST(self):
        size = int(self.headers.get("Content-Length", "0"))
        if not 0 <= size <= 1024:
            return self.reply(413)
        try:
            data = json.loads(self.rfile.read(size) or b"{}")
        except ValueError:
            return self.reply(400)
        if self.path == "/counter/increment" and data == {}:
            self.server.value += 1
            self.reply(200, {"value":self.server.value})
        elif self.path == "/_test/reset":
            value = data.get("value") if isinstance(data,dict) else None
            if type(value) is not int or not 0 <= value <= 1000000:
                return self.reply(400)
            self.server.value = value
            self.reply(204)
        else:
            self.reply(404)


server = HTTPServer(("0.0.0.0",int(os.environ.get("PORT","8080"))),Counter)
server.value = 0
server.serve_forever()
