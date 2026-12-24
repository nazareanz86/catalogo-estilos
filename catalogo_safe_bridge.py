import http.server, json, mimetypes, os, subprocess, threading, time

class Bridge(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_ok(self, body=b'{"ok":true}'):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()
        self.wfile.write(body)
    def do_OPTIONS(self): self.send_ok(b"")
    def do_GET(self):
        base = os.path.expanduser("~/Documents/catalogo-estilos")
        rel = "catalogo.html" if self.path in ("/", "") else self.path.lstrip("/").split("?")[0]
        fp = os.path.join(base, rel)
        if os.path.isfile(fp):
            ctype = mimetypes.guess_type(fp)[0] or "application/octet-stream"
            if fp.endswith(".html"): ctype = "text/html; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.end_headers()
            self.wfile.write(open(fp, "rb").read())
        else:
            self.send_ok(b'{"status":"ready"}')
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(n).decode("utf-8", "ignore") or "{}"
        if self.path == "/run-python":
            open("/tmp/catalogo_python_job.json", "w", encoding="utf-8").write(raw)
            subprocess.Popen(["python3", os.path.expanduser("~/Documents/catalogo-estilos/davinci_python_runner.py")])
            return self.send_ok()
        data = json.loads(raw) if raw.startswith("{") else {"prompt": raw}
        prompt = data.get("prompt", "").strip()
        if prompt:
            subprocess.run(["pbcopy"], input=prompt.encode("utf-8"))
            open("/tmp/claude_auto_prompt.txt", "w", encoding="utf-8").write(prompt)
        if "chat" in self.path:
            subprocess.run(["pbcopy"], input=prompt_txt, text=True)
            subprocess.Popen(["osascript", "-e", 'tell application "Claude" to activate', "-e", "delay 0.8", "-e", 'tell application "System Events" to tell process "Claude" to keystroke "n" using {command down}', "-e", "delay 0.5", "-e", 'tell application "System Events" to tell process "Claude" to keystroke "v" using {command down}', "-e", "delay 0.3", "-e", 'tell application "System Events" to tell process "Claude" to key code 36'])
tell application "System Events" to tell process "Claude"
keystroke "n" using {command down}
delay 0.5
keystroke "v" using {command down}
delay 0.3
key code 36
end tell'])
        else:
            subprocess.Popen(["open", "-a", "Claude Cyber API"])
        self.send_ok()

http.server.ThreadingHTTPServer.allow_reuse_address = True
for p in (8765, 8766, 8770):
    try:
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", p), Bridge)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    except Exception:
        pass

while True:
    time.sleep(60)
