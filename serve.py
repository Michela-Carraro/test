# Local server for the Board Inspection Study.
# Serves the app on http://localhost:8000 AND saves autosave POSTs from the
# page to inspection_autosave_<pid>_<timestamp>.json in this folder,
# so participant data survives even if the browser tab freezes or is killed.
#
# Usage:  py serve.py        (from the folder with board-inspection-study-v4.html)
import http.server, socketserver, urllib.parse, datetime, re

PORT = 8000

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        path = urllib.parse.urlparse(self.path)
        if path.path == '/autosave':
            n = int(self.headers.get('Content-Length') or 0)
            body = self.rfile.read(n)
            pid = (urllib.parse.parse_qs(path.query).get('pid') or ['unknown'])[0]
            safe = re.sub(r'[^A-Za-z0-9_-]', '_', pid)
            fn = 'inspection_autosave_%s_%d.json' % (safe, int(datetime.datetime.now().timestamp() * 1000))
            with open(fn, 'wb') as f:
                f.write(body)
            self.send_response(204)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def log_message(self, *args):
        pass  # keep the console quiet

socketserver.TCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer(('', PORT), Handler) as httpd:
    print('Serving on http://localhost:%d  (autosaves land in this folder)' % PORT)
    httpd.serve_forever()
