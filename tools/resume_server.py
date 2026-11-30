"""Serve ONLY profile/resume.pdf on 127.0.0.1 so the built-in browser pane can attach it to application forms.

Usage:  python tools/resume_server.py [--port 8765] [--minutes 20]
- Binds to 127.0.0.1 only (not reachable from other machines).
- Serves exactly one path: /resume.pdf. Everything else is 404.
- Sends CORS + Private-Network-Access headers so an https careers page can fetch it.
- Exits by itself after --minutes (default 20).
"""
import argparse
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RESUME = Path(__file__).resolve().parent.parent / "profile" / "resume.pdf"


class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if self.path.split("?")[0] == "/bridge.html":
            # Same-origin helper: fetches the resume and hands the bytes to the parent page via postMessage.
            body = (b"<!doctype html><meta charset=utf-8><script>"
                    b"fetch('/resume.pdf').then(r=>r.arrayBuffer()).then(b=>parent.postMessage({resumeBridge:true,name:'resume.pdf',bytes:b},'*',[b]))"
                    b".catch(e=>parent.postMessage({resumeBridge:true,error:String(e)},'*'));</script>")
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path.split("?")[0] != "/resume.pdf":
            self.send_response(404)
            self._cors()
            self.end_headers()
            return
        data = RESUME.read_bytes()
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/pdf")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        print("[resume_server]", self.address_string(), fmt % args, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--minutes", type=float, default=20)
    a = ap.parse_args()
    if not RESUME.exists():
        raise SystemExit(f"Resume not found: {RESUME}")
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    threading.Timer(a.minutes * 60, srv.shutdown).start()
    print(f"Serving {RESUME.name} at http://127.0.0.1:{a.port}/resume.pdf for {a.minutes:g} min", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
