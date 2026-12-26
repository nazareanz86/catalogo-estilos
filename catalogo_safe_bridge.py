import http.server, json, os, subprocess

PORT = 8770
ROOT = os.path.expanduser("~/Documents/catalogo-estilos")
RUNNER = os.path.join(ROOT, "davinci_python_runner.py")

class BridgeHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        if self.path == "/run-direct-python":
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            tpl = str(payload.get("template", "01"))
            sfx = str(payload.get("sfx", "1"))
            cmd = ["python3", "/Users/nazmini/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py", "--template", tpl, "--sfx", sfx]
            res = subprocess.run(cmd, capture_output=True, text=True)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": res.returncode == 0, "out": res.stdout[-300:], "error": res.stderr[-300:]}).encode("utf-8"))
            return
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8", errors="ignore")
        data = json.loads(raw) if raw else {}
        prompt_txt = data.get("prompt") or data.get("text") or ""
        mode = (data.get("mode") or self.path).lower()

        if "python" in mode or "run" in mode:
            open("/tmp/catalogo_python_job.json", "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False))
            subprocess.Popen(["python3", RUNNER])
            self._json({"ok": True})
        elif "terminal" in mode or "code" in mode:
            import re as _re
            m = _re.search(r'el video "([^"]+)"', prompt_txt)
            if m:
                vname = m.group(1)
                found = subprocess.check_output(["mdfind", "-name", vname], text=True).splitlines()
                valid = [p for p in found if os.path.isfile(p) and not "/.Trash/" in p]
                if valid:
                    prompt_txt = prompt_txt.replace(f'"{vname}"', f'"{valid[0]}"', 1)
            subprocess.run(["pbcopy"], input=prompt_txt, text=True)
            subprocess.Popen([
                "osascript",
                "-e", 'tell application "Terminal" to activate',
                "-e", 'tell application "Terminal" to do script "cd ~/Documents/catalogo-estilos && claude --dangerously-skip-permissions \\"$(pbpaste)\\""',
            ])
            self._json({"ok": True})
        else:
            subprocess.run(["pbcopy"], input=prompt_txt, text=True)
            subprocess.Popen([
                "osascript",
                "-e", 'tell application "Claude" to activate',
                "-e", "delay 0.8",
                "-e", 'tell application "System Events" to tell process "Claude" to keystroke "n" using {command down}',
                "-e", "delay 0.5",
                "-e", 'tell application "System Events" to tell process "Claude" to keystroke "v" using {command down}',
                "-e", "delay 0.3",
                "-e", 'tell application "System Events" to tell process "Claude" to key code 36',
            ])
            self._json({"ok": True})

    def _json(self, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

http.server.ThreadingHTTPServer.allow_reuse_address = True
with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), BridgeHandler) as httpd:
    httpd.serve_forever()
