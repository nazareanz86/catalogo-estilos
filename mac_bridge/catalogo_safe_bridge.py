#!/usr/bin/env python3
import json, mimetypes, subprocess, os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

BASE_DIR = Path.home() / "Documents/catalogo-estilos"
PROMPT_FILE = Path.home() / ".catalogo_prompt.txt"
SFX_BASE = Path("/Volumes/Generadores/Generadores/Sonidos")

def get_sfx_files():
    """Indexa archivos SFX en 3 categorías"""
    categories = {
        "textos": [],
        "transiciones": [],
        "soundtracks": []
    }

    if not SFX_BASE.exists():
        return categories

    # Textos: Solo en SFX/Sonidos para textos
    textos_dir = SFX_BASE / "SFX" / "Sonidos para textos"
    if textos_dir.exists():
        for f in textos_dir.rglob("*"):
            if f.is_file() and not f.name.startswith(".") and not f.name.startswith("._"):
                categories["textos"].append({
                    "name": f.stem,
                    "path": str(f.relative_to(SFX_BASE)),
                    "ext": f.suffix
                })

    # Transiciones: Transiciones/ y SFX/ (excluyendo "Sonidos para textos")
    transiciones_dir = SFX_BASE / "Transiciones"
    if transiciones_dir.exists():
        for f in transiciones_dir.rglob("*"):
            if f.is_file() and not f.name.startswith(".") and not f.name.startswith("._"):
                categories["transiciones"].append({
                    "name": f.stem,
                    "path": str(f.relative_to(SFX_BASE)),
                    "ext": f.suffix
                })

    sfx_dir = SFX_BASE / "SFX"
    if sfx_dir.exists():
        for f in sfx_dir.rglob("*"):
            if f.is_file() and not f.name.startswith(".") and not f.name.startswith("._"):
                parent = str(f.parent)
                if "Sonidos para textos" not in parent:
                    categories["transiciones"].append({
                        "name": f.stem,
                        "path": str(f.relative_to(SFX_BASE)),
                        "ext": f.suffix
                    })

    # Soundtracks: Soundtrack/
    soundtracks_dir = SFX_BASE / "Soundtrack"
    if soundtracks_dir.exists():
        for f in soundtracks_dir.rglob("*"):
            if f.is_file() and not f.name.startswith(".") and not f.name.startswith("._"):
                categories["soundtracks"].append({
                    "name": f.stem,
                    "path": str(f.relative_to(SFX_BASE)),
                    "ext": f.suffix
                })

    return categories

class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def log_message(self, *args):
        pass

    def do_GET(self):
        path = self.path.split("?")[0].lstrip("/") or "catalogo.html"

        # Endpoint para indexar SFX
        if path == "api/sfx/index":
            data = get_sfx_files()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self._cors()
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
            return

        # Endpoint para servir preview de SFX
        if path.startswith("api/sfx/preview/"):
            # Decodificar path del archivo
            import urllib.parse
            file_path = urllib.parse.unquote(path[len("api/sfx/preview/"):])
            full_path = SFX_BASE / file_path
            if full_path.exists() and full_path.is_file():
                ctype = mimetypes.guess_type(str(full_path))[0] or "audio/mpeg"
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", full_path.stat().st_size)
                self.end_headers()
                self.wfile.write(full_path.read_bytes())
            else:
                self.send_response(404)
                self.end_headers()
            return

        # Endpoint para enviar SFX a timeline (placeholder)
        if path == "api/sfx/send":
            # Esto enviaría el archivo a DaVinci vía MCP
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self._cors()
            self.end_headers()
            self.wfile.write(json.dumps({"status": "sent"}).encode())
            return

        # Servir archivo estático
        target = (BASE_DIR / path).resolve()
        if not target.exists() or not target.is_file():
            target = BASE_DIR / "catalogo.html"
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.end_headers()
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
        self.send_response(200)
        self._cors()
        self.end_headers()
        self.wfile.write(b"ok")

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()