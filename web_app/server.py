from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"


def read_template(name: str) -> str:
    with (TEMPLATES / name).open(encoding="utf-8") as file:
        return file.read()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        routes = {
            "/contacts": ("contacts.html", 200),
            "/404": ("404.html", 404),
            "/500": ("500.html", 500),
        }
        name, status = routes.get(self.path, ("contacts.html", 200))
        self.send_html(name, status)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        payload = self.rfile.read(length).decode("utf-8")
        data = parse_qs(payload)
        print("POST data:", data, flush=True)
        self.send_html("contacts.html", 200)

    def send_html(self, name: str, status: int) -> None:
        body = read_template(name).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        print("%s - %s" % (self.address_string(), format % args))


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("Server started at http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
