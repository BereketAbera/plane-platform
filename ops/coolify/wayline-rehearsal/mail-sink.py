"""Rehearsal-only SMTP sink. Stores message counts/hashes, never delivers mail."""
import hashlib
import http.server
import json
import socketserver
import threading

messages = []
lock = threading.Lock()

class SMTP(socketserver.StreamRequestHandler):
    def reply(self, text):
        self.wfile.write((text + '\r\n').encode())

    def handle(self):
        self.request.settimeout(30)
        self.reply('220 rehearsal-only SMTP sink')
        while True:
            line = self.rfile.readline(16384)
            if not line:
                return
            command = line.decode(errors='replace').strip().split(' ', 1)[0].upper()
            if command in ('EHLO', 'HELO', 'MAIL', 'RCPT', 'RSET', 'NOOP'):
                self.reply('250 OK')
            elif command == 'DATA':
                self.reply('354 End data with <CRLF>.<CRLF>')
                digest = hashlib.sha256()
                size = 0
                while True:
                    chunk = self.rfile.readline(1024 * 1024)
                    if chunk in (b'.\r\n', b'.\n'):
                        break
                    if not chunk or size > 10 * 1024 * 1024:
                        return
                    size += len(chunk)
                    digest.update(chunk)
                with lock:
                    messages.append({'bytes': size, 'sha256': digest.hexdigest()})
                self.reply('250 Captured locally, never delivered')
            elif command == 'QUIT':
                self.reply('221 Goodbye')
                return
            else:
                self.reply('502 Unsupported')

class Stats(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        with lock:
            body = json.dumps({'message_count': len(messages), 'messages': messages[-20:]}).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

threading.Thread(target=Server(('0.0.0.0', 1025), SMTP).serve_forever, daemon=True).start()
http.server.ThreadingHTTPServer(('0.0.0.0', 8025), Stats).serve_forever()
