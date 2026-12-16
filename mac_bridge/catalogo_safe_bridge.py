#!/usr/bin/env python3
import json, mimetypes, subprocess
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

BASE_DIR = Path.home() / "Documents/catalogo-estilos"
PROMPT_FILE = Path.home() / ".catalogo_prompt.txt"

class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_GET(self):
        rel = self.path.split("?")[0].lstrip("/") or "catalogo.html"
        target = (BASE_DIR / rel).resolve()
        if not target.exists() or not target.is_file():
            target = BASE_DIR / "catalogo.html"
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self.send_response(200); self.send_header("Content-Type", ctype); self.end_headers()
        self.wfile.write(target.read_bytes())
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        prompt = data.get("prompt", "").strip()
        target = data.get("target", "code")
        if prompt:
            PROMPT_FILE.write_text(prompt, encoding="utf-8")
            if target == "chat":
                subprocess.run(["pbcopy"], input=prompt.encode("utf-8"), check=False)
                app = "Claude Normal" if Path("/Applications/Claude Normal.app").exists() or Path.home().joinpath("Applications/Claude Normal.app").exists() else "Claude"
                subprocess.run(["osascript", "-e", f'tell application "{app}" to activate', "-e", "delay 0.7", "-e", 'tell application "System Events" to keystroke "v" using command down'], check=False)
            else:
                cmd = 'cd ~/Documents/HyperFrames_Proyectos && claude --model sonnet --dangerously-skip-permissions "$(cat ~/.catalogo_prompt.txt)"'
                subprocess.run(["osascript", "-e", 'tell application "Terminal"', "-e", "activate", "-e", f'do script {json.dumps(cmd)}', "-e", "end tell"], check=False)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b"ok")
    def log_message(self, *args): pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
