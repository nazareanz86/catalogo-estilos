#!/usr/bin/env python3
"""AutoCaptions nativo en DaVinci Resolve - Genera subtítulos estilo BigDeal Estate"""
import glob, json, os, random, re, subprocess, sys, time
sys.path.append("/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules")
import DaVinciResolveScript as dvr

LOG = "/tmp/catalogo_python_last.log"
def log(msg):
    with open(LOG, "a", encoding="utf-8") as f: f.write(msg + "\n")

open(LOG, "w").close()

job = json.load(open("/tmp/catalogo_python_job.json", encoding="utf-8")) if os.path.exists("/tmp/catalogo_python_job.json") else {}
if "autocaptions" not in (job.get("page") or "").lower():
    bd_script = os.path.expanduser("~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py")
    if os.path.exists(bd_script):
        log("RUTA HYPERFRAMES -> Ejecutando subtitulos_bigdeal_estate_davinci.py original")
        subprocess.run(["python3", bd_script], check=False)
        sys.exit(0)


db = json.load(open(os.path.expanduser("~/Documents/catalogo-estilos/presets_fusion/presets_db.json"), encoding="utf-8"))

resolve = dvr.scriptapp("Resolve")
if not resolve:
    log("ERROR: No se pudo conectar a DaVinci Resolve"); sys.exit(1)

proj = resolve.GetProjectManager().GetCurrentProject()
if not proj:
    log("ERROR: No hay proyecto abierto"); sys.exit(1)

mp = proj.GetMediaPool()
base_tl = proj.GetCurrentTimeline()

if not base_tl or base_tl.GetName().startswith(("_TMP_", "_EBM_")):
    log("ERROR: Abre primero tu línea de tiempo principal en DaVinci Resolve"); sys.exit(1)

def get_or_create_bin(parent, name):
    for f in (parent.GetSubFolderList() or []):
        if f.GetName() == name: return f
    return mp.AddSubFolder(parent, name)

root_bin = mp.GetRootFolder()
sub_bin = get_or_create_bin(root_bin, "Subtitulos_AutoCaptions")
sfx_bin = get_or_create_bin(sub_bin, "SFX")
tl_bin = get_or_create_bin(sub_bin, "Timelines")
ebm_bin = get_or_create_bin(sub_bin, "Presets_EBM")

# Mover clips sueltos a sus carpetas
loose_sfx = [c for c in (root_bin.GetClipList() or []) if re.match(r"^\d+\.(mp3|wav)$", c.GetName(), re.I)]
if loose_sfx: mp.MoveClips(loose_sfx, sfx_bin)
loose_ebm = [c for c in (root_bin.GetClipList() or []) if "ebm" in c.GetName().lower() or c.GetName().startswith("_TMP_")]
if loose_ebm: mp.MoveClips(loose_ebm, ebm_bin)

def find_clip(folder, name):
    for c in (folder.GetClipList() or []):
        if name.lower() in c.GetName().lower(): return c
    for s in (folder.GetSubFolderList() or []):
        r = find_clip(s, name)
        if r: return r
    return None

plantilla_mp = find_clip(root_bin, "BigDeal Subtitulos")

dest_name = f"{base_tl.GetName()}_AutoCaptions"
for i in range(1, (proj.GetTimelineCount() or 0) + 1):
    t = proj.GetTimelineByIndex(i)
    if t and t.GetName() == dest_name and callable(getattr(mp, "DeleteTimelines", None)):
        mp.DeleteTimelines([t]); break

mp.SetCurrentFolder(tl_bin)
proj.SetCurrentTimeline(base_tl)
tl = base_tl.DuplicateTimeline(dest_name)
proj.SetCurrentTimeline(tl)

fps = float(tl.GetSetting("timelineFrameRate") or 30.0)
tl_start = int(tl.GetStartFrame() or 0)
orient = job.get("orient", "9:16")
if "16:9" in orient:
    tl.SetSetting("timelineResolutionWidth", "1920")
    tl.SetSetting("timelineResolutionHeight", "1080")
    y_shift, size_mult = -0.10, 1.18
else:
    tl.SetSetting("timelineResolutionWidth", "1080")
    tl.SetSetting("timelineResolutionHeight", "1920")
    y_shift, size_mult = -0.08, 1.10

# Crear subtítulos nativos ST1 con el analizador propio de DaVinci Resolve (si aún no existen)
if (tl.GetTrackCount("subtitle") or 0) == 0 or not (tl.GetItemListInTrack("subtitle", 1) or []):
    if callable(getattr(tl, "CreateSubtitlesFromAudio", None)):
        tl.CreateSubtitlesFromAudio({"language": "Spanish", "captionPreset": "Subtitle Default", "charsPerLine": 24, "lineBreak": "Single"})
        for _ in range(40):
            if tl.GetItemListInTrack("subtitle", 1): break
            time.sleep(0.5)

st_items = tl.GetItemListInTrack("subtitle", 1) or []
blocks = []
for it in st_items:
    txt = " ".join((it.GetName() or "").strip().split())
    if txt:
        blocks.append((int(it.GetStart()), int(it.GetEnd()), txt))

max_occ_v = 2
for v_i in range(1, (tl.GetTrackCount("video") or 1) + 1):
    if tl.GetItemListInTrack("video", v_i):
        max_occ_v = max(max_occ_v, v_i)

v_base, v_cap1, v_cap2, v_cap3 = max_occ_v + 1, max_occ_v + 2, max_occ_v + 3, max_occ_v + 4
while (tl.GetTrackCount("video") or 0) < v_cap3:
    tl.AddTrack("video")
for v_i in range(1, v_cap3 + 1):
    tl.SetTrackLock("video", v_i, False)

tl.SetTrackName("video", v_base, "Sub_Base_BigDeal")
tl.SetTrackName("video", v_cap1, "Sub_Destacada_L1")
tl.SetTrackName("video", v_cap2, "Sub_Destacada_L2")
tl.SetTrackName("video", v_cap3, "Sub_Destacada_L3")

pct_base = float(job.get("pct_base", 60)) / 100.0
dest_mode = job.get("dest_mode", "single")
all_tpls = sorted(db.get("templates", {}).keys()) or ["template_01"]
sel_tpls = [t for t in (job.get("selected_templates") or [job.get("destacada", "template_01")]) if t in db.get("templates", {})] or ["template_01"]
pool_tpls = all_tpls if dest_mode == "random" else sel_tpls[:10]

sfx_dir = "/Volumes/Generadores/Generadores/Sonidos/SFX/Sonidos para textos"
sfx_files = [f for f in glob.glob(os.path.join(sfx_dir, "*")) if f.lower().endswith((".wav", ".mp3", ".aif", ".aiff", ".m4a"))]
random.shuffle(sfx_files)
sfx_pool = sfx_files[:]
sfx_enabled = bool(job.get("sfx", True)) and len(sfx_pool) > 0

if sfx_enabled:
    while (tl.GetTrackCount("audio") or 0) < 2:
        tl.AddTrack("audio")
    tl.SetTrackLock("audio", 2, False)
    tl.SetTrackName("audio", 2, "SFX_Captions")
tl.SetTrackLock("audio", 1, True)

def apply_tools(item, tools_spec, text_str, scale_boost=1.0, anim_style="pop", pos_xy=(0.5, 0.40)):
    if not item or not callable(getattr(item, "GetFusionCompByIndex", None)): return
    comp = item.GetFusionCompByIndex(1)
    if not comp or not callable(getattr(comp, "GetToolList", None)): return
    try: item.SetProperty("CompositeMode", 0)
    except Exception: pass
    t_list = list((comp.GetToolList(False) or {}).values())
    text_tools = [t for t in t_list if callable(getattr(t, "GetAttrs", None)) and t.GetAttrs("TOOLS_RegID") == "TextPlus"]
    spec_texts = [s for s in tools_spec if s.get("reg") == "TextPlus"]
    is_vert = ("16:9" not in orient)
    max_w_ratio = 0.42 if is_vert else 0.32
    node = text_tools[0] if text_tools else comp.AddTool("TextPlus")
    inp = (spec_texts[0].get("inputs", {}) if spec_texts else {})
    font_name = str(inp.get("Font") or node.GetInput("Font") or "Poppins")
    font_style = str(inp.get("Style") or "Bold")
    is_script = any(k in font_name.lower() for k in ("script", "snell", "brush", "cursive", "hand", "sign", "callig", "edward", "vibes", "pacifico", "lobster", "italic", "savoye", "zapfino"))
    clean_txt = text_str.capitalize() if is_script else (text_str if scale_boost < 1.0 else text_str.upper())

    try:
        node.SetInput("Font", font_name)
        node.SetInput("Style", font_style)
    except Exception: pass

    for en_key in ("Enabled1", "Enabled2", "Enabled3", "Enabled4"):
        if en_key in inp:
            val_en = 0 if (en_key == "Enabled2" and float(inp.get("Alpha2", 1.0)) == 0.0) else int(inp[en_key])
            try: node.SetInput(en_key, val_en)
            except Exception: pass

    for k, v in inp.items():
        if k in ("StyledText", "Font", "Style", "Enabled1", "Enabled2", "Enabled3", "Enabled4", "Alpha2", "ElementShape2", "Size", "Center"): continue
        if k == "Alpha1": v = 1.0
        try: node.SetInput(k, v)
        except Exception: pass

    raw_sz = max(0.088, float(inp.get("Size", 0.095))) * size_mult * scale_boost * (0.68 if is_script else 1.0)
    target_sz = round(max(0.034, min(raw_sz, max_w_ratio / max(len(clean_txt), 5))), 4)
    try:
        node.SetInput("Size", target_sz)
        node.SetInput("Center", {1: pos_xy[0], 2: pos_xy[1], 3: 0.0})
        node.SetInput("StyledText", clean_txt)
    except Exception: pass

    # Aplicar efectos completos del preset (SoftGlow, Shadow, Background, contornos)
    for spec in tools_spec:
        reg = spec.get("reg")
        if reg in ("Shadow", "SoftGlow", "Background", "Transform"):
            existing = [t for t in (comp.GetToolList(False) or {}).values() if callable(getattr(t, "GetAttrs", None)) and t.GetAttrs("TOOLS_RegID") == reg]
            fx_node = existing[0] if existing else comp.AddTool(reg)
            if fx_node:
                for fk, fv in spec.get("inputs", {}).items():
                    if fk == "Center": continue
                    try: fx_node.SetInput(fk, fv)
                    except Exception: pass

    try:
        comp.CurrentTime = 0
        if anim_style == "pop":
            node.AddModifier("Size", "BezierSpline")
            node.Size[0] = target_sz * 0.25
            node.Size[4] = target_sz * 1.12
            node.Size[7] = target_sz
        elif anim_style == "bounce":
            node.AddModifier("Size", "BezierSpline")
            node.Size[0] = target_sz * 0.10
            node.Size[3] = target_sz * 1.22
            node.Size[6] = target_sz * 0.94
            node.Size[9] = target_sz
        elif anim_style == "reveal":
            node.AddModifier("WriteOn", "BezierSpline")
            node.WriteOn[0] = {1: 0.0, 2: 0.0}
            node.WriteOn[8] = {1: 0.0, 2: 1.0}
        elif anim_style == "flicker":
            node.AddModifier("Alpha1", "BezierSpline")
            node.Alpha1[0] = 0.0
            node.Alpha1[2] = 1.0
            node.Alpha1[4] = 0.2
            node.Alpha1[6] = 1.0
    except Exception: pass

created, sfx_added = 0, 0
# Regla BigDeal: limpiar puntuación innecesaria y unir conectores cortos con su palabra vecina
CONECTORES = {"y","e","o","u","de","del","al","en","la","las","el","los","un","una","que","con","por","para","se","me","te","le","nos","su","tu","mi","sin","no","a","es","son","más","muy"}

def clean_word_token(w):
    return re.sub(r"[,;:¡!¿?\"«»()\[\]]+", "", w).rstrip(".")

smart_chunks = []
for ini, fin, phrase in blocks:
    raw_ws = [clean_word_token(w) for w in phrase.split() if clean_word_token(w)]
    if not raw_ws: continue
    # Unir conectores cortos a la palabra siguiente
    merged = []
    i = 0
    while i < len(raw_ws):
        if raw_ws[i].lower() in CONECTORES and i + 1 < len(raw_ws):
            merged.append(raw_ws[i] + " " + raw_ws[i + 1])
            i += 2
        else:
            merged.append(raw_ws[i])
            i += 1
    step = max(4, (fin - ini) // max(1, len(merged)))
    for mi, token in enumerate(merged):
        smart_chunks.append((ini + mi * step, ini + (mi + 1) * step, token))

# Construir grupos variables de 1, 2 o 3 piezas según ritmo (Patrones A, B, C, D, E)
groups = []
idx_c = 0
patterns = ["center_3", "diag_lr", "diag_rl", "duo_2", "impact_1"]
last_pat = None
while idx_c < len(smart_chunks):
    avail_pats = [p for p in patterns if p != last_pat]
    pat = random.choice(avail_pats)
    last_pat = pat
    take = 1 if pat == "impact_1" else (2 if pat == "duo_2" else 3)
    grp = smart_chunks[idx_c:idx_c + take]
    if grp:
        groups.append((pat, grp))
    idx_c += max(1, len(grp))

tpl_cycle = pool_tpls[:]
random.shuffle(tpl_cycle)
anim_cycle = ["pop", "bounce", "reveal", "flicker"]

for g_idx, (pat, grp) in enumerate(groups):
    ini_g = max(tl_start, grp[0][0] - 2)
    next_g = groups[g_idx + 1][1][0][0] if g_idx + 1 < len(groups) else (grp[-1][1] + int(fps * 0.85))
    fin_g = min(next_g - 1, grp[-1][1] + int(fps * 0.35))
    dur_g = fin_g - ini_g
    if dur_g < 5 or not plantilla_mp: continue

    is_vert = ("16:9" not in orient)
    y_top, y_mid, y_bot = (0.45, 0.39, 0.33) if is_vert else (0.44, 0.385, 0.33)

    if len(grp) == 1:
        coords = [(0.50, y_mid)]
        kw_pos = 0
    elif len(grp) == 2:
        coords = [(0.50, 0.43 if is_vert else 0.42), (0.50, 0.36 if is_vert else 0.355)]
        kw_pos = 1
    else:
        if pat == "diag_lr":
            coords = [(0.37, y_top), (0.50, y_mid), (0.63, y_bot)]
        elif pat == "diag_rl":
            coords = [(0.63, y_top), (0.50, y_mid), (0.37, y_bot)]
        else:
            coords = [(0.50, y_top), (0.50, y_mid), (0.50, y_bot)]
        kw_pos = 1

    if not tpl_cycle:
        tpl_cycle = pool_tpls[:]
        random.shuffle(tpl_cycle)
    tpl = db["templates"][tpl_cycle.pop()]
    anim_kind = anim_cycle[g_idx % len(anim_cycle)]
    tools_dest = [t for l in tpl.get("layers", []) for t in l.get("tools", [])]

    for idx_w, (w_ini, w_fin, w_txt) in enumerate(grp):
        is_kw = (idx_w == kw_pos)
        st_f = max(ini_g, w_ini - 1)
        d_f = max(4, fin_g - st_f)
        sc = (1.26 if len(grp) == 1 else 1.15) if is_kw else 0.78
        ins = mp.AppendToTimeline([{"mediaPoolItem": plantilla_mp, "startFrame": 0, "endFrame": d_f, "mediaType": 1, "trackIndex": v_base + idx_w, "recordFrame": st_f}])
        if ins:
            apply_tools(ins[0], tools_dest if is_kw else db.get("bigdeal", []), w_txt, scale_boost=sc, anim_style=(anim_kind if is_kw else "pop"), pos_xy=coords[idx_w])
            created += 1

    if sfx_enabled:
        if not sfx_pool:
            sfx_pool = sfx_files[:]; random.shuffle(sfx_pool)
        mp.SetCurrentFolder(sfx_bin)
        imp = mp.ImportMedia([sfx_pool.pop()])
        if imp:
            mp.AppendToTimeline([{"mediaPoolItem": imp[0], "startFrame": 0, "endFrame": int(fps * 1.0), "trackIndex": 2, "recordFrame": ini_g, "mediaType": 2}])
            sfx_added += 1

for a2 in (tl.GetItemListInTrack("audio", 2) or []):
    a2.SetProperty("Volume", -12.0)

if (tl.GetTrackCount("subtitle") or 0) >= 1:
    tl.SetTrackEnable("subtitle", 1, False)

mp.SetCurrentFolder(root_bin)
log(f"COMPLETADO | ST1 nativo: {len(blocks)} | Cajas V{v_base}-V{v_cap3}: {created} | SFX A2 (-12 dB): {sfx_added}")