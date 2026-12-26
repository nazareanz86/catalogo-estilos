import os, random, time, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor_bigdeal import *

import urllib.request as _urlreq
ONLINE_BASE = "https://githubusercontent.com"
CACHE_DIR = os.path.expanduser("~/.claude/cache_captions_online")
os.makedirs(os.path.join(CACHE_DIR, "sfx"), exist_ok=True)
def obtener_sfx_online():
    local_sfx = []
    try:
        data = json.loads(_urlreq.urlopen(ONLINE_BASE + "/sfx_captions/manifest.json", timeout=8).read().decode("utf-8"))
        for item in data.get("items", []):
            dst = os.path.join(CACHE_DIR, "sfx", item["file"])
            if not os.path.exists(dst):
                _urlreq.urlretrieve(item["url"], dst)
            if os.path.exists(dst):
                local_sfx.append(dst)
    except Exception:
        pass
    return local_sfx


def aplicar_caja(item, estilo, txt, geom):
    comp = item.GetFusionCompByIndex(1)
    tools = list((comp.GetToolList(False, "TextPlus") or {}).values()) if comp else []
    if not tools: return False
    tool = tools[0]
    for k, v in estilo["vals"].items():
        try: tool.SetInput(k, v)
        except Exception: pass
    try: tool.StyledText = txt
    except Exception: pass
    tool.SetInput("StyledText", txt)
    tool.SetInput("Font", estilo["vals"].get("Font", "Poppins"))
    tool.SetInput("Style", estilo["vals"].get("Style", "Bold"))
    tool.SetInput("Size", geom["size"])
    tool.SetInput("Center", {1: geom["x"], 2: geom["y"], 3: 0.0})
    try:
        dur_f = max(8, int(geom.get("dur", 24)))
        exit_type = geom.get("exit", "dissolve")
        t_out = max(1, dur_f - 6)
        comp.CurrentTime = 0
        tool.AddModifier("Opacity1", "BezierSpline")
        tool.Opacity1[0] = 1.0
        tool.Opacity1[t_out] = 1.0
        tool.Opacity1[dur_f] = 0.0
        if exit_type == "blur":
            tool.AddModifier("Softness1", "BezierSpline")
            tool.Softness1[t_out] = 1.0
            tool.Softness1[dur_f] = 18.0
        elif exit_type in ("pop_elastic", "zoom_punch", "hook_explosive", "stamp_impact"):
            tool.AddModifier("Size", "BezierSpline")
            tool.Size = 1.38 if exit_type in ("hook_explosive", "stamp_impact") else 0.72
            tool.Size[min(6, dur_f)] = 1.0
        elif exit_type in ("slide_diagonal", "kinetic_drop", "tilt_dynamic", "wave_rhythm"):
            tool.AddModifier("Center", "Path")
            dx = 0.06 if exit_type == "slide_diagonal" else 0.0
            dy = 0.08 if exit_type in ("kinetic_drop", "slide_diagonal") else 0.04
            tool.Center = {1: geom["x"] + dx, 2: geom["y"] + dy, 3: 0.0}
            tool.Center[min(7, dur_f)] = {1: geom["x"], 2: geom["y"], 3: 0.0}
        elif exit_type in ("slide_up", "slide_down", "slide_left", "slide_right"):
            dx = -0.10 if exit_type == "slide_left" else (0.10 if exit_type == "slide_right" else 0.0)
            dy = 0.07 if exit_type == "slide_up" else (-0.07 if exit_type == "slide_down" else 0.0)
            tool.AddModifier("Center", "Path")
            tool.Center[t_out] = {1: geom["x"], 2: geom["y"], 3: 0.0}
            tool.Center[dur_f] = {1: geom["x"] + dx, 2: geom["y"] + dy, 3: 0.0}
    except Exception:
        pass
    return True


def cargar_config_preset():
    job = {}
    job_fp = "/tmp/catalogo_python_job.json"
    if os.path.exists(job_fp):
        try:
            job = json.load(open(job_fp, encoding="utf-8"))
        except Exception:
            pass
    tpl_num = str(job.get("template") or os.environ.get("AUTOCAPTIONS_TEMPLATE") or "04").zfill(2)
    prompt_str = str(job.get("prompt") or "")
    m = re.search(r"#(\d{2})\s*·\s*Template", prompt_str)
    if m:
        tpl_num = m.group(1)
    sfx_on = bool(job.get("sfx", True))
    if "Audio SFX: Desactivado" in prompt_str:
        sfx_on = False

    perfiles = {
        "01": {"font": "Poppins", "style": "Bold", "color": (1.0, 1.0, 1.0), "hi_font": "Poppins", "hi_style": "Black", "hi_color": (0.22, 0.74, 0.97), "exits": ["pop_elastic"]},
        "02": {"font": "Montserrat", "style": "ExtraBold", "color": (1.0, 1.0, 1.0), "hi_font": "Montserrat", "hi_style": "Black", "hi_color": (0.98, 0.80, 0.08), "exits": ["zoom_punch"]},
        "03": {"font": "Poppins", "style": "SemiBold", "color": (0.96, 0.96, 0.98), "hi_font": "Poppins", "hi_style": "Bold", "hi_color": (0.65, 0.55, 0.98), "exits": ["blur"]},
        "04": None,  # INTACTO: usa la configuracion original exacta que ya funciona
        "05": {"font": "Rubik", "style": "Bold", "color": (1.0, 1.0, 1.0), "hi_font": "Rubik", "hi_style": "Black", "hi_color": (0.96, 0.45, 0.71), "exits": ["slide_diagonal"]},
        "06": {"font": "Playfair Display", "style": "Bold", "color": (1.0, 0.95, 0.82), "hi_font": "Playfair Display", "hi_style": "Italic", "hi_color": (0.98, 0.75, 0.14), "exits": ["dissolve", "blur"]},
        "07": {"font": "Inter", "style": "Bold", "color": (1.0, 1.0, 1.0), "hi_font": "Inter", "hi_style": "Black", "hi_color": (0.13, 0.83, 0.93), "exits": ["slide_left", "slide_right"]},
        "08": {"font": "Menlo", "style": "Bold", "color": (0.85, 1.0, 0.90), "hi_font": "Menlo", "hi_style": "Bold", "hi_color": (0.20, 0.83, 0.60), "exits": ["stamp_impact"]},
        "09": {"font": "Poppins", "style": "Black", "color": (1.0, 1.0, 1.0), "hi_font": "Poppins", "hi_style": "Black", "hi_color": (0.98, 0.44, 0.52), "exits": ["kinetic_drop"]},
        "10": {"font": "Montserrat", "style": "Bold", "color": (1.0, 1.0, 1.0), "hi_font": "Montserrat", "hi_style": "ExtraBold", "hi_color": (0.38, 0.65, 0.98), "exits": ["tilt_dynamic"]},
        "11": {"font": "Poppins", "style": "ExtraBold", "color": (1.0, 1.0, 1.0), "hi_font": "Poppins", "hi_style": "Black", "hi_color": (0.98, 0.45, 0.09), "exits": ["hook_explosive"]},
        "12": {"font": "Rubik", "style": "Bold", "color": (0.98, 0.98, 1.0), "hi_font": "Rubik", "hi_style": "Black", "hi_color": (0.22, 0.74, 0.97), "exits": ["kinetic_drop", "slide_down"]},
        "13": {"font": "Inter", "style": "SemiBold", "color": (0.95, 0.96, 0.98), "hi_font": "Inter", "hi_style": "Bold", "hi_color": (0.89, 0.91, 0.94), "exits": ["dissolve"]},
        "14": {"font": "Montserrat", "style": "Black", "color": (0.90, 0.98, 1.0), "hi_font": "Montserrat", "hi_style": "Black", "hi_color": (0.91, 0.47, 0.98), "exits": ["wave_rhythm", "zoom_punch"]}
    }
    return tpl_num, perfiles.get(tpl_num), sfx_on

def main():
    tpl_arg = sys.argv[sys.argv.index('--template') + 1] if '--template' in sys.argv and sys.argv.index('--template') + 1 < len(sys.argv) else '01'
    sfx_arg = sys.argv[sys.argv.index('--sfx') + 1] if '--sfx' in sys.argv and sys.argv.index('--sfx') + 1 < len(sys.argv) else '1'
    os.environ['AUTOCAPTIONS_TEMPLATE'] = tpl_arg
    os.environ['AUTOCAPTIONS_SFX'] = sfx_arg
    ruta_srt = sys.argv[sys.argv.index("--srt") + 1] if "--srt" in sys.argv and sys.argv.index("--srt") + 1 < len(sys.argv) else None
    sys.path.insert(0, "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules")
    import DaVinciResolveScript as dvr
    resolve = dvr.scriptapp("Resolve")
    pm = resolve.GetProjectManager()
    proj = pm.GetCurrentProject()
    mp = proj.GetMediaPool()
    tl = proj.GetCurrentTimeline()
    fps = float(tl.GetSetting("timelineFrameRate") or 30.0)
    _root = mp.GetRootFolder()
    _sub_bin = next((f for f in (_root.GetSubFolderList() or []) if f.GetName() == "Subtitulos"), None) or mp.AddSubFolder(_root, "Subtitulos")
    def _find_bd(fld):
        for c in (fld.GetClipList() or []):
            if c.GetName().strip() == "BigDeal Subtitulos" and c.GetClipProperty("Type") != "Timeline": return c
        for sf in (fld.GetSubFolderList() or []):
            r = _find_bd(sf)
            if r: return r
        return None
    plantilla_mp = _find_bd(_root)
    if not plantilla_mp:
        _drb = os.path.expanduser("~/Documents/catalogo-estilos/presets_fusion/Textos_Virales.drb")
        if os.path.exists(_drb):
            mp.SetCurrentFolder(_sub_bin or _root)
            if hasattr(mp, "ImportFolderFromFile"): mp.ImportFolderFromFile(_drb)
            else: mp.ImportMedia([_drb])
            plantilla_mp = _find_bd(_root)
    copia = tl.DuplicateTimeline(tl.GetName() + "_BigDeal_Subtitulos")
    proj.SetCurrentTimeline(copia)
    if copia.GetTrackCount("subtitle") == 0: copia.AddTrack("subtitle")
    if not any(copia.GetItemListInTrack("subtitle", 1) or []):
        try: copia.CreateSubtitlesFromAudio(); time.sleep(2.5)
        except Exception: pass
    subs = copia.GetItemListInTrack("subtitle", 1) or []
    crudos = [(int(s.GetStart()), int(s.GetEnd()), s.GetName()) for s in subs if (s.GetName() or "").strip()]
    if not crudos:
        with tempfile.TemporaryDirectory() as tmp:
            wav = os.path.join(tmp, "a.wav")
            for a_idx in range(1, copia.GetTrackCount("audio") + 1):
                for ai in (copia.GetItemListInTrack("audio", a_idx) or []):
                    fp_a = ai.GetMediaPoolItem().GetClipProperty("File Path") if ai.GetMediaPoolItem() else ""
                    if fp_a and os.path.exists(fp_a):
                        subprocess.run(["ffmpeg", "-y", "-i", fp_a, "-ar", "16000", "-ac", "1", wav], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        break
            if os.path.exists(wav):
                subprocess.run(["whisper-cli", "-m", "/opt/homebrew/var/www/new/models/whisper-cpp/ggml-base.bin", "-l", "auto", "-osrt", "-of", os.path.join(tmp, "out"), wav], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                srt_p = os.path.join(tmp, "out.srt")
                if os.path.exists(srt_p):
                    raw = open(srt_p, encoding="utf-8", errors="ignore").read()
                    for m in re.finditer(r"(\d+):(\d+):(\d+),(\d+)\s*-->\s*(\d+):(\d+):(\d+),(\d+)\s*\n([\s\S]*?)(?=\n\n|\Z)", raw):
                        t1 = int(m[1])*3600 + int(m[2])*60 + int(m[3]) + int(m[4])/1000.0
                        t2 = int(m[5])*3600 + int(m[6])*60 + int(m[7]) + int(m[8])/1000.0
                        txt_s = " ".join(m[9].split())
                        if txt_s: crudos.append((int(t1 * fps), int(t2 * fps), txt_s))
    base_v = copia.GetTrackCount("video")
    while copia.GetTrackCount("video") < base_v + 2: copia.AddTrack("video")
    tg, tp = base_v + 1, base_v + 2
    vals_base = {"Font": "Poppins", "Style": "Bold", "Red1": 1.0, "Green1": 1.0, "Blue1": 1.0, "Alpha1": 1.0}
    mg = {"track": tg, "size": 0.22, "vals": dict(vals_base)}
    mpq = {"track": tp, "size": 0.09, "vals": dict(vals_base)}
    modos, ultimo_modo = ["apilado", "escalonado", "invertido"], None
    bloques = [b for ini_s, fin_s, txt_s in crudos for b in repartir(ini_s, fin_s, agrupar(limpiar(txt_s)))]
    is_horiz = int(copia.GetSetting("timelineResolutionWidth") or 1080) > int(copia.GetSetting("timelineResolutionHeight") or 1920)
    n = 0
    perfil_tpl = locals().get("cfg_tpl") or globals().get("cfg_tpl")
    exits = perfil_tpl["exits"] if perfil_tpl else ["dissolve", "blur", "slide_up", "slide_down", "slide_left", "slide_right"]
    last_exit = None
    for idx_b, (ini, fin, tg_txt, tp_txt, pos_rel) in enumerate(bloques):
        next_ini = bloques[idx_b + 1][0] if idx_b + 1 < len(bloques) else (fin + int(fps * 0.9))
        fin = max(ini + 14, next_ini - 1)
        exit_fx = random.choice([e for e in exits if e != last_exit] or exits)
        last_exit = exit_fx
        modo = random.choice([m for m in modos if m != ultimo_modo] or modos)
        ultimo_modo = modo
        geom_g, geom_p = construir_geometria(tg_txt, tp_txt, pos_rel, modo)
        geom_g["dur"], geom_p["dur"] = fin - ini, fin - ini
        geom_g["exit"], geom_p["exit"] = exit_fx, exit_fx
        if is_horiz:
            geom_g["size"], geom_p["size"] = round(geom_g["size"] * 0.62, 4), round(geom_p["size"] * 0.68, 4)
            mid_y = max(0.28, min(0.42, (geom_g["y"] + geom_p["y"]) / 2.0))
            _sep = 0.032 if (n % 3 == 1) else 0.044
            geom_g["y"], geom_p["y"] = (round(mid_y + _sep, 4), round(mid_y - _sep, 4)) if geom_g["y"] >= geom_p["y"] else (round(mid_y - _sep, 4), round(mid_y + _sep, 4))
        mg_use = {"track": mg["track"], "size": mg["size"], "vals": dict(mg["vals"])}
        if (n % 5 == 2) and tg_txt and len(tg_txt.split()) == 1:
            tg_txt = tg_txt.capitalize()
            mg_use["vals"]["Font"] = "Snell Roundhand"
            mg_use["vals"]["Style"] = "Regular"
            geom_g["size"] = round(geom_g["size"] * 1.15, 4)
        for m, txt, td, geom in ((mg_use, tg_txt, tg, geom_g), (mpq, tp_txt, tp, geom_p)):
            if not txt: continue
            if plantilla_mp:
                mp = proj.GetMediaPool()
                ins = mp.AppendToTimeline([{"mediaPoolItem": plantilla_mp, "startFrame": 0, "endFrame": fin - ini - 1, "mediaType": 1, "trackIndex": td, "recordFrame": ini}])
                nuevo = ins[0] if ins else None
            else:
                copia.SetCurrentTimecode(a_tc(ini))
                nuevo = copia.InsertFusionTitleIntoTimeline("Text+")
            if nuevo and aplicar_caja(nuevo, m, txt, geom): n += 1
    sfx_activo = locals().get("sfx_activo", False)
    if sfx_activo and "obtener_sfx_online" in globals():
        try:
            pool_sfx = obtener_sfx_online()
            if pool_sfx:
                while copia.GetTrackCount("audio") < 2:
                    copia.AddTrack("audio")
                sfx_clips = mp.ImportMedia(pool_sfx[:18]) or []
                if sfx_clips:
                    for idx_b, (ini_b, _, _, _) in enumerate(bloques[::2]):
                        clip_s = sfx_clips[idx_b % len(sfx_clips)]
                        mp.AppendToTimeline([{"mediaPoolItem": clip_s, "startFrame": 0, "endFrame": min(24, int(fps)), "mediaType": 2, "trackIndex": 2, "recordFrame": ini_b}])
        except Exception:
            pass
    if copia.GetTrackCount("subtitle") > 0: copia.SetTrackEnable("subtitle", 1, False)
    print(f"OK | {copia.GetName()} | Cajas autonomas creadas: {n}")

if __name__ == "__main__":
    main()
