"""Serve the Arabic demo website on this computer only, and open it in the browser.

Usage: python -m src.app.serve [--port 8765] [--no-browser]
Run python -m src.app.export first. No internet is needed: fonts and data are local.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import urllib.parse
import webbrowser
from pathlib import Path

WEB = Path(__file__).resolve().parent / "web"


class NoCache(http.server.SimpleHTTPRequestHandler):
    """Always send the current files, so a re-export or an update shows at once."""

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *args) -> None:  # keep the console quiet during the demo
        pass

    def do_POST(self) -> None:
        """POST /api/analyze: a batch file in the body, its name in X-Filename. Answers JSON."""
        if self.path != "/api/analyze":
            self.send_error(404)
            return
        size = int(self.headers.get("Content-Length", 0))
        if size > 20_000_000:
            res = {"ok": False, "errors": ["الملف أكبر من 20 ميجابايت."]}
        else:
            from src.app.analyze import analyse  # loaded on first upload, so the site starts at once
            raw = self.rfile.read(size)
            name = urllib.parse.unquote(self.headers.get("X-Filename", "batch.csv"))
            try:
                res = analyse(raw, name)
            except Exception as e:  # show the reason instead of a broken page
                res = {"ok": False, "errors": [f"خطأ غير متوقع أثناء التحليل: {e}"]}
        body = json.dumps(res, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if not (WEB / "data" / "data.js").exists():
        raise SystemExit("No data yet: run  python -m src.app.export  first.")
    handler = functools.partial(NoCache, directory=str(WEB))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Agent Watch demo (synthetic data) at {url}  -  press Ctrl+C to stop")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
