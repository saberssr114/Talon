import http.server, socketserver, os, sys
os.chdir(r'F:\bm-build\app')

class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8877
    with Server(('127.0.0.1', port), Handler) as httpd:
        httpd.serve_forever()
