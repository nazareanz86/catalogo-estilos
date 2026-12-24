import json, os, random, re, shutil, subprocess, sys, time

LOG = "/tmp/catalogo_python_last.log"
def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

open(LOG, "w", encoding="utf-8").write("=== RUNNER AUTOCAPTIONS SOBRE BASE BIGDEAL ===\n")

job = json.load(open("/tmp/catalogo_python_job.json", encoding="utf-8")) if os.path.exists("/tmp/catalogo_python_job.json") else {}
if "autocaptions" not in (job.get("page") or "").lower():
    bd_script = os.path.expanduser("~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py")
    if os.path.exists(bd_script):
        log("RUTA HYPERFRAMES -> Ejecutando subtitulos_bigdeal_estate_davinci.py puro")
        subprocess.run(["python3", bd_script], check=False)
        sys.exit(0)

base_dir = os.path.expanduser("~/Documents/catalogo-estilos")
presets_db = json.load(open(os.path.join(base_dir, "presets_fusion/presets_db.json"), encoding="utf-8")) if os.path.exists(os.path.join(base_dir, "presets_fusion/presets_db.json")) else {"templates": {}}
all_tpls = sorted(presets_db.get("templates", {}).keys())

prompt_txt = job.get("prompt", "")
sel_nums = re.findall(r"Template\s*(\d+)", prompt_txt, re.I)
pool_tpls = [f"template_{int(n):02d}" for n in sel_nums if f"template_{int(n):02d}" in presets_db.get("templates", {})] or all_tpls
sfx_enabled = ("sfx: desactivado" not in prompt_txt.lower())
force_vert = ("9:16" in prompt_txt)
force_horiz = ("16:9" in prompt_txt)

sys.path.insert(0, os.path.expanduser("~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts"))
from motor_bigdeal import *
sys.path.insert(0, "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules")
import DaVinciResolveScript as dvr

resolve = dvr.scriptapp("Resolve")
pm = resolve.GetProjectManager()
proj = pm.GetCurrentProject()
mp = proj.GetMediaPool()
tl = proj.GetCurrentTimeline()
fps = float(tl.GetSetting("timelineFrameRate") or 30.0)

def get_or_make_bin(parent, name):
    for sub in (parent.GetSubFolderList() or []):
        if sub.GetName() == name: return sub
    return mp.AddSubFolder(parent, name)

root_bin = mp.GetRootFolder()
main_bin = get_or_make_bin(root_bin, "Subtitulos_AutoCaptions")
tl_bin = get_or_make_bin(main_bin, "Timelines")
sfx_bin = get_or_make_bin(main_bin, "SFX")

plantilla_mp = next((c for c in (root_bin.GetClipList() or []) if c.GetName() == "BigDeal Subtitulos"), None)
mp.SetCurrentFolder(tl_bin)
copia = tl.DuplicateTimeline(tl.GetName() + "_AutoCaptions")
proj.SetCurrentTimeline(copia)

if copia.GetTrackCount("subtitle") == 0: copia.AddTrack("subtitle")
if not any(copia.GetItemListInTrack("subtitle", 1) or []):
    try:
        copia.CreateSubtitlesFromAudio()
        for _ in range(16):
            time.sleep(0.5)
            if copia.GetItemListInTrack("subtitle", 1):
                break
    except Exception: pass

subs = copia.GetItemListInTrack("subtitle", 1) or []
crudos = [(int(s.GetStart()), int(s.GetEnd()), s.GetName()) for s in subs if (s.GetName() or "").strip()]
bloques = [b for ini_s, fin_s, txt_s in crudos for b in repartir(ini_s, fin_s, agrupar(limpiar(txt_s)))]

base_v = copia.GetTrackCount("video")
while copia.GetTrackCount("video") < base_v + 2: copia.AddTrack("video")
tg, tp = base_v + 1, base_v + 2

vals_base = {"Font": "Poppins", "Style": "Bold", "Red1": 1.0, "Green1": 1.0, "Blue1": 1.0, "Alpha1": 1.0}
mg = {"track": tg, "size": 0.22, "vals": dict(vals_base)}
mpq = {"track": tp, "size": 0.09, "vals": dict(vals_base)}
is_horiz = force_horiz or (not force_vert and int(copia.GetSetting("timelineResolutionWidth") or 1080) > int(copia.GetSetting("timelineResolutionHeight") or 1920))
drb_path = os.path.join(base_dir, "presets_fusion", "Textos_Virales.drb")
tv_bin = next((f for f in (main_bin.GetSubFolderList() or []) if "Textos Virales" in f.GetName()), None)
if not tv_bin and os.path.exists(drb_path):
    mp.SetCurrentFolder(main_bin)
    mp.ImportFolderFromFile(drb_path)
    tv_bin = next((f for f in (main_bin.GetSubFolderList() or []) if "Textos Virales" in f.GetName()), None)
shared_clips = (tv_bin.GetClipList() or []) if tv_bin else []

TPL_TO_CLIP = {
    "template_01": "Pop - Basic", "template_02": "Pop - Styled",
    "template_03": "Flicker - Basic", "template_04": "Flicker - Styled",
    "template_05": "Blur In - Basic", "template_06": "Blur In - Styled",
    "template_07": "Slide - Basic", "template_08": "Slide - Styled",
    "template_09": "Words Bounce", "template_10": "Word by Word",
    "template_11": "Typewriter", "template_12": "Dynamic",
    "template_13": "Fastest", "template_14": "Trendy",
}

def find_shared_layers(tpl_key):
    try:
        num = int(tpl_key.split("_")[1])
        title_name = f"Title {num:02d}".lower()
        exact_title = next((c for c in shared_clips if c.GetName().strip().lower() == title_name), None)
        if exact_title:
            return [exact_title]
    except Exception:
        pass
    target = TPL_TO_CLIP.get(tpl_key, "").lower()
    exact = next((c for c in shared_clips if target and target in c.GetName().lower()), None)
    return [exact] if exact else []

def extract_kw_vals(tpl_key):
    tpl = presets_db.get("templates", {}).get(tpl_key, {})
    specs = [t for l in tpl.get("layers", []) for t in l.get("tools", []) if t.get("reg") == "TextPlus"]
    chosen = next((s for s in specs if s.get("inputs", {}).get("Red1", 1.0) < 0.98), specs[0] if specs else {})
    inp = dict(chosen.get("inputs", {}))
    out = dict(vals_base)
    for k, v in inp.items():
        if k in ("StyledText", "Size", "Center", "Alpha2", "ElementShape2", "ElementShape3", "Offset2", "Offset3"): continue
        if k in ("Enabled3", "Enabled4"): v = 0
        if k == "Enabled2" and float(inp.get("Alpha2", 1.0)) == 0.0: v = 0
        if k == "Alpha1": v = 1.0
        out[k] = v
    return out

def aplicar_caja_ac(item, estilo, txt, geom):
    try: item.SetProperty("CompositeMode", 0)
    except Exception: pass
    comp = item.GetFusionCompByIndex(1)
    tools = list((comp.GetToolList(False, "TextPlus") or {}).values()) if comp else []
    if not tools: return False
    tool = tools[0]
    for extra_t in tools[1:]:
        try: extra_t.StyledText = ""; extra_t.SetInput("StyledText", "")
        except Exception: pass
    font_name = str(estilo["vals"].get("Font", "Poppins"))
    is_script = any(k in font_name.lower() for k in ("script", "snell", "brush", "cursive", "hand", "sign", "callig", "edward", "vibes", "pacifico", "lobster", "italic", "savoye", "zapfino"))
    clean_txt = txt.capitalize() if is_script else txt
    sz = round(geom["size"] * (0.84 if is_script else 1.0), 4)
    if not estilo.get("keep_native_anim"):
        for k, v in estilo["vals"].items():
            try: tool.SetInput(k, v)
            except Exception: pass
    try: tool.StyledText = clean_txt
    except Exception: pass
    tool.SetInput("StyledText", clean_txt)
    if not estilo.get("keep_native_anim"):
        tool.SetInput("Font", font_name)
        tool.SetInput("Style", estilo["vals"].get("Style", "Bold"))
    tool.SetInput("Size", sz)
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
        elif exit_type in ("slide_up", "slide_down", "slide_left", "slide_right"):
            dx = -0.10 if exit_type == "slide_left" else (0.10 if exit_type == "slide_right" else 0.0)
            dy = 0.07 if exit_type == "slide_up" else (-0.07 if exit_type == "slide_down" else 0.0)
            tool.AddModifier("Center", "Path")
            tool.Center[t_out] = {1: geom["x"], 2: geom["y"], 3: 0.0}
            tool.Center[dur_f] = {1: geom["x"] + dx, 2: geom["y"] + dy, 3: 0.0}
    except Exception:
        pass
    return True

sfx_dir = "/Volumes/Generadores/Generadores/Sonidos/SFX/Sonidos para textos/"
sfx_files = [os.path.join(sfx_dir, f) for f in os.listdir(sfx_dir) if not f.startswith(".") and f.lower().endswith((".wav", ".mp3", ".aif", ".m4a"))] if os.path.isdir(sfx_dir) else []
sfx_pool = []

modos, ultimo_modo = ["apilado", "escalonado", "invertido"], None
exits = ["dissolve", "blur", "slide_up", "slide_down", "slide_left", "slide_right"]
last_exit = None
tpl_cycle = pool_tpls[:]
random.shuffle(tpl_cycle)

n, sfx_added = 0, 0
for idx_b, (ini, fin, tg_txt, tp_txt, pos_rel) in enumerate(bloques):
    next_ini = bloques[idx_b + 1][0] if idx_b + 1 < len(bloques) else (fin + int(fps * 0.9))
    fin = max(ini + 14, next_ini - 1)
    modo = random.choice([m for m in modos if m != ultimo_modo] or modos)
    ultimo_modo = modo
    exit_fx = random.choice([e for e in exits if e != last_exit] or exits)
    last_exit = exit_fx

    geom_g, geom_p = construir_geometria(tg_txt, tp_txt, pos_rel, modo)
    geom_g["dur"], geom_p["dur"] = fin - ini, fin - ini
    geom_g["exit"], geom_p["exit"] = exit_fx, exit_fx
    if is_horiz:
        geom_g["size"], geom_p["size"] = round(geom_g["size"] * 0.62, 4), round(geom_p["size"] * 0.68, 4)
        mid_y = max(0.28, min(0.42, (geom_g["y"] + geom_p["y"]) / 2.0))
        _sep = 0.032 if (idx_b % 3 == 1) else 0.044
        geom_g["y"], geom_p["y"] = (round(mid_y + _sep, 4), round(mid_y - _sep, 4)) if geom_g["y"] >= geom_p["y"] else (round(mid_y - _sep, 4), round(mid_y + _sep, 4))

    if not tpl_cycle:
        tpl_cycle = pool_tpls[:]
        random.shuffle(tpl_cycle)
    tpl_key = tpl_cycle.pop()
    mg_kw = {"track": tg, "size": mg["size"], "vals": extract_kw_vals(tpl_key), "keep_native_anim": bool(shared_clips)}

    if tg_txt:
        kw_layers = find_shared_layers(tpl_key) or ([plantilla_mp] if plantilla_mp else [])
        for l_idx, src_clip in enumerate(kw_layers):
            ins = mp.AppendToTimeline([{"mediaPoolItem": src_clip, "startFrame": 0, "endFrame": fin - ini - 1, "mediaType": 1, "trackIndex": tg + l_idx, "recordFrame": ini}])
            nuevo = ins[0] if ins else None
            if nuevo and aplicar_caja_ac(nuevo, mg_kw, tg_txt, geom_g): n += 1
    if tp_txt:
        if plantilla_mp:
            ins = mp.AppendToTimeline([{"mediaPoolItem": plantilla_mp, "startFrame": 0, "endFrame": fin - ini - 1, "mediaType": 1, "trackIndex": tp, "recordFrame": ini}])
            nuevo = ins[0] if ins else None
        else:
            copia.SetCurrentTimecode(a_tc(ini))
            nuevo = copia.InsertFusionTitleIntoTimeline("Text+")
        if nuevo and aplicar_caja_ac(nuevo, mpq, tp_txt, geom_p): n += 1

    if sfx_enabled and sfx_files and tg_txt:
        if not sfx_pool:
            sfx_pool = sfx_files[:]; random.shuffle(sfx_pool)
        mp.SetCurrentFolder(sfx_bin)
        imp = mp.ImportMedia([sfx_pool.pop()])
        if imp:
            mp.AppendToTimeline([{"mediaPoolItem": imp[0], "startFrame": 0, "endFrame": int(fps * 1.0), "trackIndex": 2, "recordFrame": ini, "mediaType": 2}])
            sfx_added += 1

for a2 in (copia.GetItemListInTrack("audio", 2) or []):
    try: a2.SetProperty("Volume", -12.0)
    except Exception: pass

if copia.GetTrackCount("subtitle") > 0: copia.SetTrackEnable("subtitle", 1, False)
log(f"OK | {copia.GetName()} | Subs: {len(subs)} | SharedPresets: {len(shared_clips)} | Cajas: {n} | SFX: {sfx_added}")
