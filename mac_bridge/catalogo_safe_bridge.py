#!/usr/bin/env python3
import json, subprocess
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

CAT_FILE = Path.home() / "Documents/catalogo-estilos/catalogo.html"
PROMPT_FILE = Path.home() / ".catalogo_prompt.txt"

class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_GET(self):
        import mimetypes
        rel = self.path.split("?")[0].lstrip("/") or "catalogo.html"
        target = (Path.home() / "Documents/catalogo-estilos" / rel).resolve()
        if not target.exists() or not target.is_file():
            target = CAT_FILE
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self.send_response(200); self.send_header("Content-Type", ctype); self.end_headers()
        self.wfile.write(target.read_bytes())
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        prompt = data.get("prompt", "").strip()
        target = data.get("target", "terminal")
        if prompt:
            PROMPT_FILE.write_text(prompt, encoding="utf-8")
            if target == "claude":
                subprocess.run(["pbcopy"], input=prompt.encode("utf-8"), check=False)
                subprocess.run([
                    "osascript",
                    "-e", 'tell application "Claude" to activate',
                    "-e", "delay 0.7",
                    "-e", 'tell application "System Events" to keystroke "v" using command down',
                    "-e", "delay 0.2",
                    "-e", 'tell application "System Events" to key code 36'
                ], check=False)
            else:
                cmd = 'cd ~/Documents/HyperFrames_Proyectos && claude --model sonnet --dangerously-skip-permissions "$(cat ~/.catalogo_prompt.txt)"'
                subprocess.run([
                    "osascript",
                    "-e", 'tell application "Terminal"',
                    "-e", "activate",
                    "-e", f'do script {json.dumps(cmd)}',
                    "-e", "end tell"
                ], check=False)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *args): pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
