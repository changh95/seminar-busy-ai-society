"""로컬 미리보기 서버. 브라우저가 옛 CSS/JS를 붙잡고 있지 않도록 캐시를 끔.

    python3 serve.py        # http://127.0.0.1:8000
    python3 serve.py 8080
"""
import http.server
import sys


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
print(f"http://127.0.0.1:{port}/")
http.server.ThreadingHTTPServer(("127.0.0.1", port), NoCacheHandler).serve_forever()
