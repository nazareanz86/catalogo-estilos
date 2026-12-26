#!/usr/bin/env python3
import os, sys, json, re, subprocess

repo = os.path.expanduser("~/Documents/catalogo-estilos")
idx_path = os.path.join(repo, "davinci_captions_index.json")
cfg = json.load(open(idx_path, encoding="utf-8")) if os.path.exists(idx_path) else {}

dest_raw = str(cfg.get("destacada") or "04")
m_num = re.search(r"(\d+)", dest_raw)
tpl_num = str(int(m_num.group(1))) if m_num else "4"
sfx_flag = "1" if cfg.get("sfx", True) else "0"

bigdeal_script = os.path.expanduser("~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py")
cmd = [sys.executable, bigdeal_script, "--template", tpl_num, "--sfx", sfx_flag]
print("Ejecutando motor BigDeal Estate:", " ".join(cmd))
sys.exit(subprocess.call(cmd))
