"""Local web server for a library site + floating chat widget.

    uv run python bot/web.py                 # default port from workspace.json
    uv run python bot/web.py --port 8080

Serves the built ``site/`` directory and two chat endpoints. Answers can come
from a local Ollama model, OpenRouter via OPENROUTER_API_KEY, or both:

- ``GET  /api/config`` — available models/providers + document count
- ``POST /api/ask``    — newline-delimited JSON stream: sources, tokens, done
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from dotenv import load_dotenv

import assistant
import providers
from corpus import load_documents
from retrieval import BM25Index

ROOT = Path(__file__).resolve().parent
LIBRARY_ROOT = ROOT.parent
SITE_DIR = LIBRARY_ROOT / "site"
WORKSPACE_FILE = LIBRARY_ROOT / "workspace.json"
ENV_FILE = LIBRARY_ROOT / ".env"
load_dotenv(ENV_FILE)
load_dotenv()

LOCAL_PROVIDER = providers.PROVIDERS["ollama"]
OPENROUTER_PROVIDER = providers.PROVIDERS["openrouter"]
PREFERRED_LOCAL_MODEL = "mistral:7b"
INDEX = BM25Index(load_documents())


def _workspace():
    if WORKSPACE_FILE.exists():
        try:
            return json.loads(WORKSPACE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def default_port():
    try:
        return int(_workspace().get("chat_port", 8000))
    except (TypeError, ValueError):
        return 8000


def local_models():
    try:
        client = providers.make_client(LOCAL_PROVIDER)
        return providers.available_models(LOCAL_PROVIDER, client), None
    except Exception as error:  # Ollama not running, etc.
        return [], str(error)


def provider_options():
    models, local_error = local_models()
    options = [
        {
            "value": f"ollama:{name}",
            "label": name,
            "provider": "ollama",
            "model": name,
        }
        for name in models
    ]
    if os.environ.get("OPENROUTER_API_KEY"):
        model_name = OPENROUTER_PROVIDER.default_model
        options.append(
            {
                "value": f"openrouter:{model_name}",
                "label": f"OpenRouter · {model_name}",
                "provider": "openrouter",
                "model": model_name,
            }
        )
    return options, local_error


def provider_config():
    options, local_error = provider_options()
    names = {option["provider"] for option in options}
    preferred = f"ollama:{PREFERRED_LOCAL_MODEL}"
    default_model = preferred if any(option["value"] == preferred for option in options) else (
        options[0]["value"] if options else ""
    )
    if names == {"ollama"}:
        provider = "ollama"
        label = "Local Ollama"
    elif names == {"openrouter"}:
        provider = "openrouter"
        label = "OpenRouter"
    elif names:
        provider = "ollama+openrouter"
        label = "Local Ollama + OpenRouter"
    else:
        provider = "none"
        label = "No provider"
    error = None
    if not options:
        error = (
            "No chat provider is ready. Add OPENROUTER_API_KEY to .env "
            "or start Ollama with a local model."
        )
    return {
        "provider": provider,
        "provider_label": label,
        "providers": sorted(names),
        "models": [option["value"] for option in options],
        "model_options": options,
        "default_model": default_model,
        "available": bool(options),
        "error": error,
        "local_error": local_error if not options else None,
        "documents": len(INDEX.documents),
    }


def resolve_selection(requested):
    options, _ = provider_options()
    if not options:
        raise providers.ProviderError(
            "No chat provider is ready. Add OPENROUTER_API_KEY to .env "
            "or start Ollama with a local model."
        )
    selected = next((option for option in options if option["value"] == requested), None)
    if selected is None:
        selected = options[0]
    provider = providers.PROVIDERS[selected["provider"]]
    client = providers.make_client(provider)
    model = providers.resolve_model(provider, selected["model"], [selected["model"]])
    return provider, client, model


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"  # close-delimited stream responses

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

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/config":
            self._send_json(provider_config())
            return
        if path == "/":
            path = "/index.html"
        candidate = (SITE_DIR / unquote(path).lstrip("/")).resolve()
        site_root = SITE_DIR.resolve()
        if not candidate.is_relative_to(site_root):
            self.send_error(404)
            return
        if candidate.is_dir():
            candidate = candidate / "index.html"
        if not candidate.is_file():
            self.send_error(404)
            return
        self._send_file(candidate)

    def do_POST(self):
        if urlparse(self.path).path != "/api/ask":
            self.send_error(404)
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
        self._stream_answer(payload)

    def _event(self, payload):
        self.wfile.write((json.dumps(payload) + "\n").encode("utf-8"))
        self.wfile.flush()

    def _stream_answer(self, payload):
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
        results = INDEX.search(question, k=k)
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
            provider, client, model = resolve_selection(payload.get("model"))
            for token in assistant.stream_answer(client, model, question, passages):
                self._event({"token": token})
        except providers.ProviderError as error:
            self._event({"error": str(error)})
        except Exception as error:  # network/model failure mid-stream
            prefix = provider.name if provider else "chat"
            self._event({"error": f"{prefix}: {error}"})
        self._event({"done": True})


def create_server(host="127.0.0.1", port=None):
    return ThreadingHTTPServer((host, default_port() if port is None else port), Handler)


def main(argv=None):
    load_dotenv(ENV_FILE)
    load_dotenv()
    parser = argparse.ArgumentParser(description="Serve the library site and grounded chat API.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=default_port())
    args = parser.parse_args(argv)
    server = create_server(args.host, args.port)
    print(f"Serving {SITE_DIR} at http://{args.host}:{args.port}")
    print(f"Chat provider: {provider_config()['provider']} · {len(INDEX.documents)} documents indexed")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
