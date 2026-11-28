"""
Local Unified AI Router for DeepSeek Harness & Continue (127.0.0.1:8300).
Routes ALL requests directly to local Magpie Gateway (127.0.0.1:23425),
completely replacing cli-proxy-api (8317) while preserving all existing
provider URL paths and model IDs in cordis.patch.yml and Continue config.yaml.
"""

import http.client
import http.server
import json
import socket
import socketserver

MAGPIE_HOST = "127.0.0.1"
MAGPIE_PORT = 23425  # was 3425; 3425 collides with the 1024-15000 dynamic port pool (Clash TUN)

LISTEN_HOST = "127.0.0.1"
LISTEN_PORT = 8300

ANTIGRAVITY_MODEL_ALIASES = {
    "gemini-4-hydrogen": "antigravity/gemini-4-hydrogen",
    "gemini-4-hydrogen-medium": "antigravity/gemini-4-hydrogen",
    "gemini-4-hydrogen-high": "antigravity/gemini-4-hydrogen",
    "gemini-4-hydrogen-xhigh": "antigravity/gemini-4-hydrogen",
    "gemini-4-hydrogen-junzan": "antigravity/gemini-4-hydrogen",
    "gemini-4-hydrogen-lili": "antigravity/gemini-4-hydrogen",
    "orchestrator-argon": "antigravity/gemini-4-argon",
    "orchestrator-argon-junzan": "antigravity/gemini-4-argon",
    "orchestrator-argon-lili": "antigravity/gemini-4-argon",
    "gemini-4-argon": "antigravity/gemini-4-argon",
    "gemini-4-argon-high": "antigravity/gemini-4-argon",
    "gemini-4-junzan": "antigravity/gemini-4-argon",
    "gemini-4-lili": "antigravity/gemini-4-argon",
    "gemini-3.8-flash": "antigravity/gemini-3.8-flash",
    "gemini-3.8-flash-high": "antigravity/gemini-3.8-flash-tiered",
    "gemini-3.8-flash-high-junzan": "antigravity/gemini-3.8-flash-tiered",
    "gemini-3.8-flash-high-lili": "antigravity/gemini-3.8-flash-tiered",
    "gemini-3-flash": "antigravity/gemini-3-flash",
    "gemini-3-flash-junzan": "antigravity/gemini-3-flash",
    "gemini-3-flash-lili": "antigravity/gemini-3-flash",
    "claude-opus-5-5": "antigravity/claude-opus-5-5",
    "claude-opus-5-5-high": "antigravity/claude-opus-5-5",
    "claude-sonnet-5-5": "antigravity/claude-sonnet-5-5",
    "claude-sonnet-5-5-high": "antigravity/claude-sonnet-5-5",
    "claude-opus-4-6-thinking": "antigravity/claude-opus-4-6-thinking",
    "claude-sonnet-4-6": "antigravity/claude-sonnet-4-6",
}


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def server_bind(self):
        super().server_bind()
        self.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)


def _rewrite_payload(route_prefix: str, body_bytes: bytes) -> bytes:
    """Map client model IDs to Magpie's unified <provider>/<model> IDs."""
    if not body_bytes:
        return body_bytes
    try:
        data = json.loads(body_bytes.decode("utf-8"))
    except Exception:
        return body_bytes

    model = data.get("model", "")

    if route_prefix in ("gemini-junzan", "gemini-lili", "claude"):
        if model in ANTIGRAVITY_MODEL_ALIASES:
            data["model"] = ANTIGRAVITY_MODEL_ALIASES[model]
        elif model and not model.startswith("antigravity/"):
            data["model"] = f"antigravity/{model}"
    elif route_prefix == "codex":
        if model and not model.startswith("codex/"):
            data["model"] = f"codex/{model}"
    elif route_prefix in ("workbuddy", "workbuddy2"):
        if model.endswith("-wb2"):
            model = model[:-4]
        if model == "hy4":
            model = "hy4-preview-f"
        if model and not model.startswith("workbuddy/"):
            data["model"] = f"workbuddy/{model}"
    elif route_prefix == "workbuddy-ai":
        if model.startswith("wb-ai-"):
            model = model[6:]
        if model and not model.startswith("workbuddy-ai/"):
            data["model"] = f"workbuddy-ai/{model}"
    else:
        if model in ANTIGRAVITY_MODEL_ALIASES:
            data["model"] = ANTIGRAVITY_MODEL_ALIASES[model]

    # The legacy High endpoint can report no capacity while Tiered is
    # available. Keep the requested thinking level on its Tiered endpoint.
    if data.get("model") == "antigravity/gemini-3.8-flash-tiered" and model in ANTIGRAVITY_MODEL_ALIASES:
        data.setdefault("reasoning_effort", "high")

    return json.dumps(data, ensure_ascii=False).encode("utf-8")


class LocalRouterHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        pass

    def _parse_route(self):
        path = self.path
        for prefix in ("gemini-junzan", "gemini-lili", "claude", "codex", "workbuddy2", "workbuddy-ai", "workbuddy"):
            tag = f"/{prefix}/"
            if path.startswith(tag):
                return prefix, "/" + path[len(tag):]
        return "default", path

    def _forward(self):
        route_prefix, upstream_path = self._parse_route()
        content_length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(content_length) if content_length > 0 else b""
        rewritten_body = _rewrite_payload(route_prefix, body)

        headers = {}
        for k, v in self.headers.items():
            kl = k.lower()
            if kl in ("host", "content-length", "connection", "transfer-encoding", "accept-encoding"):
                continue
            headers[k] = v
        if rewritten_body:
            headers["Content-Length"] = str(len(rewritten_body))
        headers["Connection"] = "close"

        conn = http.client.HTTPConnection(MAGPIE_HOST, MAGPIE_PORT, timeout=300)
        try:
            conn.connect()
            if conn.sock:
                conn.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            conn.request(
                self.command,
                upstream_path,
                body=rewritten_body if rewritten_body else None,
                headers=headers,
            )
            resp = conn.getresponse()

            self.send_response(resp.status, resp.reason)
            for hk, hv in resp.getheaders():
                hkl = hk.lower()
                if hkl in ("transfer-encoding", "connection", "keep-alive"):
                    continue
                self.send_header(hk, hv)
            self.send_header("Connection", "close")
            self.end_headers()

            while True:
                chunk = resp.read1(4096)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
            conn.close()
        except Exception as exc:
            conn.close()
            msg = json.dumps(
                {"error": {"message": f"Local router -> Magpie error: {exc}", "type": "server_error"}}
            ).encode("utf-8")
            self.send_response(502, "Bad Gateway")
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(msg)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(msg)
            self.wfile.flush()

    def do_GET(self):
        if self.path == "/healthz":
            self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self._forward()

    def do_POST(self):
        self._forward()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Connection", "close")
        self.end_headers()


def main():
    server = ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), LocalRouterHandler)
    print(f"[LocalRouter] Listening on http://{LISTEN_HOST}:{LISTEN_PORT} -> Magpie {MAGPIE_HOST}:{MAGPIE_PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
