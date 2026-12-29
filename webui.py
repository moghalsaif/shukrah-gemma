"""A very small local web server for the app's screen. It listens on your own machine only."""
import json
import os
import sys
import threading
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

UI = Path(__file__).resolve().parent / "ui"
TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}
LOCK = threading.Lock()  # a local model and DuckDB handle one request at a time


def model():
    """Use LLM_URL and LLM_MODEL if set, else the first model of a local Ollama. None if nothing answers."""
    url = os.environ.setdefault("LLM_URL", "http://127.0.0.1:11434/v1")
    try:
        with urllib.request.urlopen(url + "/models", timeout=3) as r:
            names = [m["id"] for m in json.load(r)["data"] if "embed" not in m["id"]]
        os.environ.setdefault("LLM_MODEL", names[0])
    except Exception:
        return None
    return os.environ["LLM_MODEL"]


def need_model():
    if not model():
        raise ValueError("No model is running. Start Ollama, or set LLM_URL and LLM_MODEL, then try again.")


def status(_):
    name = model()
    return {"model": name.split("/")[-1] if name else None}


def serve(port, *routes):
    port = int(os.environ.get("PORT", port))
    table = {f.__name__: f for f in (status, *routes)}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, code, body, kind="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)

        def local(self):
            return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

        def do_GET(self):
            if not self.local():
                return self.reply(403, {"error": "local use only"})
            file = UI / ("index.html" if self.path == "/" else self.path.lstrip("/"))
            if file.parent != UI or not file.is_file():
                return self.reply(404, {"error": "not found"})
            self.reply(200, file.read_bytes(), TYPES.get(file.suffix, "application/octet-stream"))

        def do_POST(self):
            # The custom header stops other web pages from calling this server through your browser.
            if not self.local() or self.headers.get("X-App") != "1":
                return self.reply(403, {"error": "local use only"})
            route = table.get(self.path.removeprefix("/api/"))
            if not route:
                return self.reply(404, {"error": "not found"})
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                self.reply(200, route(body))
            except ValueError as e:
                self.reply(400, {"error": str(e)})
            except (FileNotFoundError, StopIteration, ImportError) as e:
                self.reply(400, {"error": f"Something is missing ({type(e).__name__}). Run fetch_data.sh and install the requirements."})
            except Exception as e:
                print(type(e).__name__, e, file=sys.stderr)
                self.reply(500, {"error": f"It failed: {type(e).__name__}"})

    print(f"Open http://127.0.0.1:{port}")
    if os.environ.get("OPEN_BROWSER"):
        threading.Timer(0.5, webbrowser.open, (f"http://127.0.0.1:{port}",)).start()
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
