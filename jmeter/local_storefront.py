"""Local HTTP fixture for the five read-only requests in the load plan."""
import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

PAGES = {
    "/": "Automation Exercise",
    "/products": "All Products",
    "/product_details/1": "Blue Top",
    "/login": "Login to your account",
    "/view_cart": "Cart is empty",
}


class StorefrontFixture(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        heading = PAGES.get(urlsplit(self.path).path)
        status = 200 if heading is not None else 404
        heading = escape(heading or "Page not found")
        data = (
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            f'<title>{heading}</title><body><main><h1>{heading}</h1>'
            '<p>Local coursework load-test fixture.</p></main></body></html>'
        ).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_args):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default=8765, type=int)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), StorefrontFixture) as server:
        print(f"Coursework fixture listening on http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
