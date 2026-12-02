import argparse
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable
from urllib.parse import urlparse

from dotenv import load_dotenv

from migrateiq.api import AssessmentAPI
from migrateiq.http import dispatch
from migrateiq.runtime import ConfigError, build
from migrateiq.security import Principal, Unauthenticated
from migrateiq.storage import Conflict, Store


def create_server(store: Store, token: str = "", port: int = 0, api: AssessmentAPI | None = None,
                  authenticate: Callable[[str | None], Principal] | None = None, mode: str = "synthetic"):
    if authenticate is None:
        if len(token) < 24:
            raise ValueError("Local API token must have at least 24 characters")

        def authenticate(header: str | None) -> Principal:
            if header is None or not secrets.compare_digest(header, f"Bearer {token}"):
                raise Unauthenticated("Valid local bearer token required")
            return Principal("local:architect", {"architect"})
    api = api or AssessmentAPI(store)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.handle_action()

        def do_POST(self):
            self.handle_action()

        def log_message(self, format, *args):
            return  # Do not log paths, credentials or body in this development server.

        def handle_action(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length < 0 or length > 3 * 1048576:
                    self.send_json(413, {"error": "Request exceeds upload limit"})
                    return
                self.connection.settimeout(30)
                payload = self.rfile.read(length)
                if len(payload) != length:
                    raise ValueError("Incomplete HTTP request body")
                principal = authenticate(self.headers.get("Authorization"))
                if urlparse(self.path).path == "/health":
                    self.send_json(200, {"status": "ready", "mode": mode, "cloud_verified": False})
                    return
                status, payload, mime = dispatch(api, principal, self.command, urlparse(self.path).path, payload)
                self.send_response(status)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(payload)
            except Unauthenticated as exc:
                self.send_json(401, {"error": str(exc)})
            except PermissionError as exc:
                self.send_json(403, {"error": str(exc)})
            except Conflict as exc:
                self.send_json(409, {"error": str(exc)})
            except KeyError:
                self.send_json(404, {"error": "Resource/required field not found"})
            except (ValueError, TypeError) as exc:
                self.send_json(400, {"error": str(exc)})

        def send_json(self, status, value):
            payload = json.dumps(value).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Loopback API; MIGRATEIQ_MODE in .env selects synthetic or cloud")
    parser.add_argument("--port", type=int, default=7071)
    args = parser.parse_args()
    try:
        runtime = build()
    except ConfigError as exc:
        raise SystemExit(f"Configuration problem: {exc}\nRun: python -m migrateiq.preflight")
    server = create_server(Store(runtime.store_path), port=args.port, api=runtime.api(),
                           authenticate=runtime.authenticate, mode=runtime.mode)
    print(f"MigrateIQ API ({runtime.mode} mode) at http://127.0.0.1:{server.server_port}; Ctrl+C to stop", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
