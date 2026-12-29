"""Shows the page and answers what a cart costs."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from shop.cart import total

PAGE = Path(__file__).with_name("page.html")


class Shop(BaseHTTPRequestHandler):
    def do_GET(self):
        self.reply(200, "text/html; charset=utf-8", PAGE.read_bytes())

    def do_POST(self):
        if self.path != "/api/total":
            return self.reply(404, "application/json", b"{}")
        cart = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        answer = total(cart["items"])
        self.reply(200, "application/json", json.dumps(answer).encode())

    def reply(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8000), Shop).serve_forever()
