"""Serve the repository root, the bookshelf index, all library sites, and chat APIs.

    python3 serve.py                # http://localhost:8000
    ./serve.sh                      # uses a library venv so openai/dotenv exist

Routes:
- `/` and `/libraries/.../site/...` serve static files from the repo root.
- `/api/<library>/config` returns provider/model info for that library.
- `/api/<library>/ask` streams newline-delimited JSON answers for that library.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import mimetypes
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parent
LIBRARIES_DIR = ROOT / "libraries"


def load_library_bots():
    bots = {}
    for library_dir in sorted(LIBRARIES_DIR.glob("*-library")):
        web_path = library_dir / "bot" / "web.py"
        if not web_path.is_file():
            continue
        bot_dir = str(library_dir / "bot")
        for name in ("assistant", "providers", "corpus", "retrieval", "prompts"):
            sys.modules.pop(name, None)
        sys.path.insert(0, bot_dir)
        try:
            module_name = f"library_bot_{library_dir.name.replace('-', '_')}"
            spec = importlib.util.spec_from_file_location(module_name, web_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            bots[library_dir.name] = module
        finally:
            sys.path.remove(bot_dir)
    return bots


BOTS = load_library_bots()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, format, *args):
        pass

    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path):
        try:
            content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            data = path.read_bytes()
        except OSError:
            self.send_error(404)
            return
        if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
            content_type += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _blocked(self, candidate):
        try:
            relative = candidate.relative_to(ROOT)
        except ValueError:
            return True
        for part in relative.parts:
            if part.startswith(".") or part in {"__pycache__", "node_modules"}:
                return True
        return candidate.suffix == ".env"

    def _api_parts(self, path):
        parts = [part for part in path.strip("/").split("/") if part]
        if len(parts) == 3 and parts[0] == "api" and parts[2] in {"config", "ask"}:
            return parts[1], parts[2]
        if len(parts) == 2 and parts[0] == "api" and parts[1] in {"config", "ask"}:
            return None, parts[1]
        return None, None

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        slug, endpoint = self._api_parts(path)
        if endpoint == "config":
            if slug is None:
                query = parse_qs(parsed.query)
                slug = (query.get("library") or [None])[0]
            bot = BOTS.get(slug or "")
            if not bot:
                self._send_json({"available": False, "error": f"Unknown library: {slug}"}, status=404)
                return
            self._send_json(bot.provider_config())
            return
        if path == "/api/config":
            self._send_json({"libraries": sorted(BOTS), "error": "Use /api/<library>/config"})
            return
        if path == "/":
            path = "/index.html"
        candidate = (ROOT / unquote(path).lstrip("/")).resolve()
        if self._blocked(candidate):
            self.send_error(404)
            return
        if candidate.is_dir():
            candidate = candidate / "index.html"
        if not candidate.is_file():
            self.send_error(404)
            return
        self._send_file(candidate)

    def do_POST(self):
        parsed = urlparse(self.path)
        slug, endpoint = self._api_parts(parsed.path)
        if endpoint != "ask":
            self.send_error(404)
            return
        if slug is None:
            query = parse_qs(parsed.query)
            slug = (query.get("library") or [None])[0]
        bot = BOTS.get(slug or "")
        if not bot:
            self._send_json({"error": f"Unknown library: {slug}"}, status=404)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            length = 0
        if length > 1_000_000:
            self._send_json({"error": "request too large"}, status=413)
            return
        try:
            payload = json.loads(self.rfile.read(length) or "{}")
        except json.JSONDecodeError:
            self._send_json({"error": "invalid JSON"}, status=400)
            return
        self._stream_answer(bot, payload)

    def _event(self, payload):
        self.wfile.write((json.dumps(payload) + "\n").encode("utf-8"))
        self.wfile.flush()

    def _stream_answer(self, bot, payload):
        question = (payload.get("question") or "").strip()
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not question:
            self._event({"error": "Ask a question first."})
            self._event({"done": True})
            return
        try:
            k = max(1, min(10, int(payload.get("k", 6))))
        except (TypeError, ValueError):
            k = 6
        results = bot.INDEX.search(question, k=k)
        self._event(
            {
                "sources": [
                    {"title": doc.title, "url": doc.url, "score": round(score, 2), "kind": doc.kind}
                    for doc, score in results
                ]
            }
        )
        if not results:
            self._event({"error": "Nothing in the vault matched that question."})
            self._event({"done": True})
            return
        passages = [doc for doc, _ in results]
        provider = None
        try:
            provider, client, model = bot.resolve_selection(payload.get("model"))
            for token in bot.assistant.stream_answer(client, model, question, passages):
                self._event({"token": token})
        except bot.providers.ProviderError as error:
            self._event({"error": str(error)})
        except Exception as error:
            prefix = provider.name if provider else "chat"
            self._event({"error": f"{prefix}: {error}"})
        self._event({"done": True})


def main(argv=None):
    parser = argparse.ArgumentParser(description="Serve the library shelf and per-library chat APIs.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Serving {ROOT} at http://{args.host}:{args.port}")
    print("Libraries: " + (", ".join(sorted(BOTS)) or "(none)"))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
