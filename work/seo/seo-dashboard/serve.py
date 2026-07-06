#!/usr/bin/env python3
"""Server locale con compressione gzip (mirror del comportamento plausible:
brotli/gzip sul filo). `python -m http.server` NON comprime -> spara 1.4MB raw;
qui gli stessi file viaggiano a ~7-13% (es. grafo pyvis 1.4MB -> ~107KB).

Va lanciato dalla ROOT del repo (pursuance-hub) cosi gli iframe
(/work/seo/entity/viz, /work/seo/new-transcript) sono raggiungibili. `serve.sh` lo fa.
"""
import gzip
import io
import os
import sys
from http.server import SimpleHTTPRequestHandler
from socketserver import ThreadingTCPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
COMPRESSIBLE = {".html", ".js", ".css", ".json", ".svg", ".xml", ".txt", ".map"}
MIN_GZIP = 1024  # sotto questa soglia il gzip non conviene


class GzipHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path = self.translate_path(self.path)
        # directory / file inesistente -> lascia gestire al default (redirect, index, 404)
        if os.path.isdir(path) or not os.path.isfile(path):
            return super().do_GET()

        ext = os.path.splitext(path)[1].lower()
        try:
            with open(path, "rb") as f:
                body = f.read()
        except OSError:
            self.send_error(404)
            return

        gz = ("gzip" in self.headers.get("Accept-Encoding", "")
              and ext in COMPRESSIBLE and len(body) > MIN_GZIP)
        if gz:
            buf = io.BytesIO()
            with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=6, mtime=0) as g:
                g.write(body)
            body = buf.getvalue()

        self.send_response(200)
        self.send_header("Content-Type", self.guess_type(path))
        if gz:
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    do_HEAD = do_GET


ThreadingTCPServer.allow_reuse_address = True
with ThreadingTCPServer(("", PORT), GzipHandler) as httpd:
    print(f"SEO Dashboard (gzip) -> http://localhost:{PORT}/work/seo/seo-dashboard/")
    print("Ctrl+C per fermare.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
