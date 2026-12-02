import argparse
import json
import os
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

from migrateiq.api import AssessmentAPI
from migrateiq.http import dispatch
from migrateiq.security import Principal
from migrateiq.storage import Conflict, Store


def create_server(store: Store, token: str, port: int = 0):
    if len(token) < 24:
        raise ValueError("Local API token must have at least 24 characters")
    api = AssessmentAPI(store)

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
                if self.headers.get("Authorization") is None or not secrets.compare_digest(
                        self.headers["Authorization"], f"Bearer {token}"):
                    self.send_json(401, {"error": "Valid local bearer token required"})
                    return
                if urlparse(self.path).path == "/health":
                    self.send_json(200, {"status": "ready", "mode": "offline-local", "cloud_verified": False})
                    return
                status, payload, mime = dispatch(api, Principal("local:architect", {"architect"}),
                                                  self.command, urlparse(self.path).path,
                                                  payload)
                self.send_response(status)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(payload)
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
    parser = argparse.ArgumentParser(description="Authenticated loopback-only POC API, no Azure connections")
    parser.add_argument("--port", type=int, default=7071)
    args = parser.parse_args()
    token = os.environ.get("MIGRATEIQ_LOCAL_TOKEN", "")
    server = create_server(Store(Path(os.getenv("MIGRATEIQ_STORE", ".migrateiq/assessments.db"))), token, args.port)
    print(f"Local POC API ready at http://127.0.0.1:{server.server_port}; Ctrl+C to stop", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
