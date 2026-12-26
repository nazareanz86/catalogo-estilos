import json, os, random, re, shutil, subprocess, sys, time

LOG = "/tmp/catalogo_python_last.log"
def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

open(LOG, "w", encoding="utf-8").write("=== RUNNER AUTOCAPTIONS DESDE EBM_CAPTIONS_V2.DRT ===\n")

job = json.load(open("/tmp/catalogo_python_job.json", encoding="utf-8")) if os.path.exists("/tmp/catalogo_python_job.json") else {}
if (job.get("page") or "").lower() == "scanner":
    subprocess.run(["python3", os.path.expanduser("~/Documents/catalogo-estilos/scanner_hyperframes.py")], check=False)
    sys.exit(0)
page_l = (job.get("page") or "").lower()
prompt_l = (job.get("prompt") or "").lower()
pct_base = job.get("pct_base", 80)  # Default 80% base phrases, 20% keywords
if "autocaptions" not in page_l and "autocaptions" not in prompt_l:
    # Ruta 1: Clonadora de estilos (index.html)
    if "clon" in prompt_l or "index" in page_l:
        clon_script = os.path.expanduser("~/.claude/skills/clonador-estilos-davinci/scripts/clonador_estilos.py")
        if not os.path.exists(clon_script):
            clon_script = os.path.expanduser("~/.claude/skills/mis-estilos/clonador_estilos.py")
        if os.path.exists(clon_script):
            log("RUTA CLONADORA -> Ejecutando clonador_estilos.py")
            subprocess.run(["python3", clon_script], check=False)
            sys.exit(0)
    # Ruta 2: Subtítulos HyperFrames / BigDeal Estate (catalogo.html)
    bd_script = os.path.expanduser("~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py")
    if os.path.exists(bd_script):
        log("RUTA HYPERFRAMES -> Ejecutando subtitulos_bigdeal_estate_davinci.py")
        subprocess.run(["python3", bd_script], check=False)
        sys.exit(0)

base_dir = os.path.expanduser("~/Documents/catalogo-estilos")
drt_path = os.path.join(base_dir, "presets_fusion", "EBM_Captions_V2.drt")
prompt_txt = job.get("prompt", "")
sel_nums = re.findall(r"Template\s*(\d+)", prompt_txt, re.I)
pool_idxs = [int(n) - 1 for n in sel_nums if 1 <= int(n) <= 14] or list(range(14))
sfx_enabled = ("sfx: desactivado" not in prompt_txt.lower())
force_vert = ("9:16" in prompt_txt)
force_horiz = ("16:9" in prompt_txt)
only_kw_mode = ("solo palabras clave" in prompt_txt.lower())
m_dens = re.search(r"Densidad Palabras Clave:\s*(\d+)%", prompt_txt, re.I)
kw_density = max(15, min(100, int(m_dens.group(1)))) if m_dens else pct_base

sys.path.insert(0, os.path.expanduser("~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts"))
from motor_bigdeal import *
sys.path.insert(0, "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules")
import DaVinciResolveScript as dvr

import time
resolve = dvr.scriptapp("Resolve")
if not resolve:
    subprocess.Popen(["open", "-a", "DaVinci Resolve"])
    for _ in range(45):
        time.sleep(1.5)
        resolve = dvr.scriptapp("Resolve")
        if resolve:
            time.sleep(3.0)
            break
pm = resolve.GetProjectManager()
proj = pm.GetCurrentProject()
if not proj or proj.GetName() != "Master":
    loaded = pm.LoadProject("Master")
    if loaded: proj = loaded
for _ in range(15):
    if proj and proj.GetMediaPool() and proj.GetMediaPool().GetRootFolder():
        break
    time.sleep(1.0)
mp = proj.GetMediaPool()
tl_orig = proj.GetCurrentTimeline()
fps = float(tl_orig.GetSetting("timelineFrameRate") or 30.0)

def get_or_make_bin(parent, name):
    for sub in (parent.GetSubFolderList() or []):
        if sub.GetName() == name: return sub
    return mp.AddSubFolder(parent, name)

root_bin = mp.GetRootFolder()
main_bin = get_or_make_bin(root_bin, "Subtitulos_AutoCaptions")
tl_bin = get_or_make_bin(main_bin, "Timelines")
sfx_bin = get_or_make_bin(main_bin, "SFX")

tl_ebm = next((proj.GetTimelineByIndex(i) for i in range(1, proj.GetTimelineCount() + 1) if proj.GetTimelineByIndex(i).GetName() == "EBM_Captions_V2"), None)
if not tl_ebm and os.path.exists(drt_path):
    mp.SetCurrentFolder(tl_bin)
    tl_ebm = mp.ImportTimelineFromFile(drt_path)

ebm_live_path = os.path.join(base_dir, "presets_fusion", "ebm_live_comps.json")
ebm_live = json.load(open(ebm_live_path, encoding="utf-8")) if os.path.exists(ebm_live_path) else {}
ebm_columns = []
if tl_ebm:
    v1_list = sorted(tl_ebm.GetItemListInTrack("video", 1) or [], key=lambda x: x.GetStart())
    v2_list = sorted(tl_ebm.GetItemListInTrack("video", 2) or [], key=lambda x: x.GetStart())
    v3_list = sorted(tl_ebm.GetItemListInTrack("video", 3) or [], key=lambda x: x.GetStart())
    for c1 in v1_list[:14]:
        s1, e1 = int(c1.GetStart()), int(c1.GetEnd())
        raw_items = [c1] + [c2 for c2 in v2_list if int(c2.GetStart()) < e1 and int(c2.GetEnd()) > s1] + [c3 for c3 in v3_list if int(c3.GetStart()) < e1 and int(c3.GetEnd()) > s1]
        col_comps = []
        for it in raw_items:
            comp_src = it.GetFusionCompByIndex(1)
            if comp_src:
                copied = comp_src.Copy()
                if copied: col_comps.append(copied)
        ebm_columns.append(col_comps)
plantilla_mp = next((c for c in (root_bin.GetClipList() or []) if c.GetName() == "BigDeal Subtitulos"), None)
mp.SetCurrentFolder(tl_bin)
copia = tl_orig.DuplicateTimeline(tl_orig.GetName() + "_AutoCaptions")
proj.SetCurrentTimeline(copia)

if copia.GetTrackCount("subtitle") == 0: copia.AddTrack("subtitle")
if not any(copia.GetItemListInTrack("subtitle", 1) or []):
    try:
        copia.CreateSubtitlesFromAudio()
        for _ in range(16):
            time.sleep(0.5)
            if copia.GetItemListInTrack("subtitle", 1): break
    except Exception: pass

subs = copia.GetItemListInTrack("subtitle", 1) or []
crudos = [(int(s.GetStart()), int(s.GetEnd()), s.GetName()) for s in subs if (s.GetName() or "").strip()]
bloques = [b for ini_s, fin_s, txt_s in crudos for b in repartir(ini_s, fin_s, agrupar(limpiar(txt_s)))]

base_v = copia.GetTrackCount("video")
while copia.GetTrackCount("video") < base_v + 2: copia.AddTrack("video")
tg, tp = base_v + 1, base_v + 2

presets_db = json.load(open(os.path.join(base_dir, "presets_fusion/presets_db.json"), encoding="utf-8")) if os.path.exists(os.path.join(base_dir, "presets_fusion/presets_db.json")) else {"templates": {}}
def extract_kw_vals(tk):
    tpl = presets_db.get("templates", {}).get(tk, {})
    specs = [t for l in tpl.get("layers", []) for t in l.get("tools", []) if t.get("reg") == "TextPlus"]
    chosen = next((s for s in specs if s.get("inputs", {}).get("Red1", 1.0) < 0.98), specs[0] if specs else {})
    out = dict(vals_base)
    out.update(chosen.get("inputs", {}))
    return out

STOPWORDS_ES = {
    "y", "e", "o", "u", "de", "del", "la", "el", "los", "las", "un", "una", "unos", "unas",
    "que", "qué", "como", "cómo", "porque", "por", "para", "con", "sin", "sobre", "entre",
    "pero", "sino", "aunque", "mientras", "cuando", "cuándo", "donde", "dónde", "quien",
    "este", "esta", "estos", "estas", "ese", "esa", "esos", "esas", "aquel", "aquella",
    "algo", "alguien", "alguno", "alguna", "algunos", "algunas", "todo", "toda", "todos", "todas",
    "mucho", "mucha", "muchos", "muchas", "poco", "poca", "pocos", "pocas", "muy", "más", "menos",
    "tan", "tanto", "tanta", "tantos", "tantas", "así", "aquí", "ahí", "allí", "ahora", "antes",
    "después", "luego", "entonces", "además", "también", "tampoco", "solo", "sólo", "solamente",
    "simplemente", "realmente", "básicamente", "literalmente", "exactamente", "obviamente",
    "hacer", "hace", "hacen", "hizo", "tener", "tiene", "tienen", "tuvo", "poder", "puede", "pueden",
    "estar", "está", "están", "estaba", "ser", "es", "son", "era", "eran", "fue", "fueron",
    "hay", "había", "ver", "ves", "dar", "dale", "dando", "ir", "va", "van", "vamos", "mira",
    "yo", "tú", "vos", "él", "ella", "nosotros", "ustedes", "ellos", "ellas", "me", "te", "se", "nos", "le", "les", "lo"
}

def analizar_bloque_clave(tg_txt, tp_txt):
    full_phrase = " ".join(f"{tg_txt or ''} {tp_txt or ''}".split()).strip()
    words = [w.strip(".,;:¡!¿?()\"'") for w in full_phrase.split()]
    valid_kws = [w for w in words if len(w) >= 4 and w.lower() not in STOPWORDS_ES]
    has_num = any(any(ch.isdigit() for ch in w) for w in words)
    if not valid_kws and not has_num:
        return "", full_phrase, 0
    # Si hay 2 palabras clave seguidas o cercanas con significado, formar micro-frase clave (2 palabras)
    best_kw = max(valid_kws, key=lambda w: (any(ch.isdigit() for ch in w), len(w))) if valid_kws else ""
    idx_best = next((i for i, w in enumerate(words) if w.lower() == best_kw.lower()), -1)
    if idx_best != -1 and idx_best + 1 < len(words):
        nxt = words[idx_best + 1]
        if len(nxt) >= 4 and nxt.lower() not in STOPWORDS_ES:
            best_kw = f"{words[idx_best]} {nxt}"
    # Resto de la oración queda como contexto limpio BigDeal (80% blanco)
    ctx_words = [w for w in words if w.lower() not in [k.lower() for k in best_kw.split()]]
    ctx_clean = " ".join(ctx_words).strip()
    score = len(valid_kws) * 2 + (3 if has_num else 0) + (2 if " " in best_kw else 0)
    return best_kw, ctx_clean, score

TPL_COLORS = {
    "template_01": ((1.0, 1.0, 1.0), False),  # Blanco limpio Pop
    "template_02": ((1.00, 0.35, 0.25), True),   # Coral/Naranja neon ("viral")
    "template_03": ((0.22, 1.00, 0.45), True),   # Verde neon ("More Motion")
    "template_04": ((1.00, 0.88, 0.05), True),   # Amarillo dorado brillante ("purpose.")
    "template_05": ((0.95, 0.20, 0.35), True),   # Rojo carmesi ("MATTER.")
    "template_06": ((0.20, 0.85, 1.00), True),   # Cian electrico ("Your Edits.")
    "template_07": ((1.00, 0.65, 0.10), False),  # Ambar calido
    "template_08": ((0.85, 0.35, 1.00), True),   # Purpura/Magenta glow
    "template_09": ((0.25, 0.95, 0.80), False),  # Turquesa menta
    "template_10": ((1.00, 0.85, 0.20), True),   # Oro calido glow
    "template_11": ((0.40, 0.70, 1.00), False),  # Azul cielo
    "template_12": ((1.00, 0.28, 0.65), True),   # Rosa intenso glow
    "template_13": ((0.75, 1.00, 0.25), False),  # Lima fresco
    "template_14": ((1.00, 0.50, 0.15), True),   # Naranja fuego glow
}

vals_base = {"Font": "Poppins", "Style": "Bold", "Red1": 1.0, "Green1": 1.0, "Blue1": 1.0, "Alpha1": 1.0}
tl_w = int(copia.GetSetting("timelineResolutionWidth") or 1080)
tl_h = int(copia.GetSetting("timelineResolutionHeight") or 1920)
is_horiz = (tl_w > tl_h)

def update_ebm_clip(item, new_txt, geom, is_primary_layer):
    comp = item.GetFusionCompByIndex(1)
    if not comp: return False
    tools = list((comp.GetToolList(False, "TextPlus") or {}).values())
    if not tools: return False
    for t_i, tool in enumerate(tools):
        val = new_txt if t_i == 0 else ""
        try: tool.StyledText = val
        except Exception: pass
        try: tool.SetInput("StyledText", val)
        except Exception: pass
        if t_i == 0:
            try:
                cur_sz = float(tool.GetInput("Size") or 0.12)
                if cur_sz > 0.14 or cur_sz < 0.04:
                    tool.SetInput("Size", geom["size"])
                tool.SetInput("Center", {1: geom["x"], 2: geom["y"], 3: 0.0})
                tool.SetInput("Opacity1", 1.0)
            except Exception:
                pass
    return True


# CARGADOR DIRECTO DE LOS 33 .SETTING REALES DE EBM_CAPTIONS_V2 (3 CANALES LIMPIOS)
def aplicar_ebm_3ch_real(comp, tpl_num, ch_idx, palabra, geom):
    if not comp:
        return False
    tps = list((comp.GetToolList(False, "TextPlus") or {}).values())
    if not tps:
        return False
    # Elegir el TextPlus que realmente este conectado al MediaOut (o el primero con texto)
    mout = next((t for t in (comp.GetToolList(False) or {}).values() if t.GetAttrs("TOOLS_RegID") == "MediaOut"), None)
    tool = tps[0]
    for extra in tps:
        if extra != tool:
            try:
                extra.StyledText = ""
                extra.SetInput("Alpha1", 0.0)
                extra.SetInput("Enabled1", 0)
            except Exception:
                pass
    if mout:
        try:
            mout.Input = tool
            tool.SetInput("Opacity1", 1.0)
            tool.SetInput("Alpha", 1.0)
        except Exception:
            pass

    TPL_EBM_SPECS = {
        "template_01": ("SF Pro Display", "Bold", (1.0, 1.0, 1.0), False),
        "template_02": ("Helvetica Neue", "Bold", (1.0, 0.89, 0.10), False),
        "template_03": ("Apple Garamond", "Bold", (0.16, 0.95, 0.10), False),
        "template_04": ("SF Pro Display", "Bold", (1.0, 0.88, 0.05), True),
        "template_05": ("Rubik", "Bold", (0.88, 0.09, 1.0), False),
        "template_06": ("Inter", "Bold", (1.0, 0.59, 0.0), True),
        "template_07": ("Apple Garamond", "Bold", (0.16, 0.95, 0.10), False),
        "template_08": ("Impact", "Regular", (1.0, 0.25, 0.25), False),
        "template_09": ("Helvetica Neue", "Bold", (0.16, 0.95, 0.10), False),
        "template_10": ("Playfair Display", "Bold", (0.96, 0.98, 1.0), False),
        "template_11": ("LEMON MILK", "Bold", (1.0, 0.75, 0.0), True),
        "template_12": ("Inter", "Bold", (1.0, 0.59, 0.0), False),
        "template_13": ("Helvetica Neue", "Bold", (0.96, 0.98, 1.0), False),
        "template_14": ("Tempting", "Regular", (0.96, 0.98, 1.0), True),
    }
    f_name, f_style, rgb, has_glow = TPL_EBM_SPECS.get(f"template_{tpl_num:02d}", ("SF Pro Display", "Bold", (1.0, 1.0, 1.0), False))
    if ch_idx == 1 and tpl_num != 1:
        rgb = (1.0, 1.0, 1.0)
    try:
        try:
            tool.StyledText = None
        except Exception:
            pass
        tool.StyledText = str(palabra)
    except Exception:
        pass
    try:
        tool.SetInput("Font", f_name)
        tool.SetInput("Style", f_style)
    except Exception:
        pass
    tool.SetInput("Red1", rgb[0])
    tool.SetInput("Green1", rgb[1])
    tool.SetInput("Blue1", rgb[2])
    tool.SetInput("Alpha1", 1.0)
    tool.SetInput("Enabled1", 1)
    for _en in ("Enabled2", "Enabled3", "Enabled4", "Enabled5"):
        try:
            tool.SetInput(_en, 0)
        except Exception:
            pass
    scale_mult = 1.18 if ch_idx == 2 else 1.0
    tool.SetInput("Size", geom["size"] * scale_mult)
    tool.SetInput("Center", {1: geom["x"], 2: geom["y"], 3: 0.0})
    return True

def get_real_textplus(comp):
    tps = list((comp.GetToolList(False, "TextPlus") or {}).values()) if comp else []
    if not tps:
        return None
    real = None
    for t in tps:
        n1 = str(t.GetInput("Name1") or "")
        st = str(t.GetInput("StyledText") or "")
        if "Solid" in n1 or t.Name == "WhiteSolidFill":
            try:
                t.StyledText = ""
                t.SetInput("Alpha1", 0.0)
                t.SetInput("Enabled1", 0)
            except Exception:
                pass
        elif real is None:
            real = t
    if real is None:
        real = tps[-1]
    for t in tps:
        if t != real:
            try:
                t.StyledText = ""
                t.SetInput("Alpha1", 0.0)
                t.SetInput("Enabled1", 0)
            except Exception:
                pass
    return real

def aplicar_base_ctx(item, txt, geom):
    comp = item.GetFusionCompByIndex(1)
    if aplicar_ebm_3ch_real(comp, 1, 1, txt, geom):
        return True
    tool = get_real_textplus(comp)
    if not tool:
        return False
    try:
        tool.StyledText = txt
    except Exception:
        pass
    tool.SetInput("Font", "Poppins")
    tool.SetInput("Style", "Bold")
    tool.SetInput("Red1", 1.0)
    tool.SetInput("Green1", 1.0)
    tool.SetInput("Blue1", 1.0)
    tool.SetInput("Alpha1", 1.0)
    try:
        tool.SetInput("Name1", "Text Fill")
    except Exception:
        pass
    for _sh in ("ElementShape1", "ElementShape2", "ElementShape3"):
        try:
            tool.SetInput(_sh, 0)
        except Exception:
            pass
    tool.SetInput("Red", 1.0)
    tool.SetInput("Green", 1.0)
    tool.SetInput("Blue", 1.0)
    tool.SetInput("Alpha", 1.0)
    for _en in ("Enabled2", "Enabled3", "Enabled4", "Enabled5"):
        try:
            tool.SetInput(_en, 0)
        except Exception:
            pass
    tool.SetInput("Size", geom["size"])
    tool.SetInput("Center", {1: geom["x"], 2: geom["y"], 3: 0.0})
    return True

sfx_dir = "/Volumes/Generadores/Generadores/Sonidos/SFX/Sonidos para textos/"
sfx_files = [os.path.join(sfx_dir, f) for f in os.listdir(sfx_dir) if not f.startswith(".") and f.lower().endswith((".wav", ".mp3", ".aif", ".m4a"))] if os.path.isdir(sfx_dir) else []
sfx_pool = []
modos, ultimo_modo = ["apilado", "escalonado", "invertido"], None
idx_cycle = pool_idxs[:]
random.shuffle(idx_cycle)

scored_blocks = []
for b_i, (ini, fin, tg_txt, tp_txt, pos_rel) in enumerate(bloques):
    kw_s, ctx_s, sc = analizar_bloque_clave(tg_txt, tp_txt)
    scored_blocks.append((sc, b_i))
allowed_idxs = set(range(len(bloques)))
if only_kw_mode and scored_blocks:
    valid_scored = [x for x in scored_blocks if x[0] > 0]
    keep_n = max(1, round(len(valid_scored) * (kw_density / 100.0)))
    top_b = sorted(valid_scored, key=lambda x: (-x[0], x[1]))[:keep_n]
    allowed_idxs = {x[1] for x in top_b}

# Determinar qué bloques serán "palabras clave" vs "base" según pct_base
# pct_base = % de bloques que recibirán tratamiento base (80% por defecto)
# El resto recibirán highlighting de palabras clave con template
n_total = len(bloques)
n_base = max(1, round(n_total * (pct_base / 100.0)))
n_kw = n_total - n_base

# Clasificar bloques por su score semántico
if scored_blocks:
    sorted_by_score = sorted(scored_blocks, key=lambda x: (-x[0], x[1]))
    # Los de mayor score → palabras clave, los de menor → base
    kw_block_indices = set(x[1] for x in sorted_by_score[:n_kw])
    base_block_indices = set(x[1] for x in sorted_by_score[n_kw:])
else:
    # Si no hay scores, repartir aleatoriamente
    all_indices = set(range(n_total))
    kw_block_indices = set(random.sample(all_indices, n_kw))
    base_block_indices = all_indices - kw_block_indices

n, sfx_added, last_kw_end = 0, 0, -9999
for idx_b, (ini, fin, tg_txt, tp_txt, pos_rel) in enumerate(bloques):
    next_ini = bloques[idx_b + 1][0] if idx_b + 1 < len(bloques) else (fin + int(fps * 0.9))
    fin = max(ini + 14, next_ini - 1)
    modo = random.choice([m for m in modos if m != ultimo_modo] or modos)
    ultimo_modo = modo
    geom_g, geom_p = construir_geometria(tg_txt, tp_txt, pos_rel, modo)
    if is_horiz:
        geom_g["size"], geom_p["size"] = round(geom_g["size"] * 0.62, 4), round(geom_p["size"] * 0.68, 4)
        mid_y = max(0.28, min(0.42, (geom_g["y"] + geom_p["y"]) / 2.0))
        _sep = 0.042 if (idx_b % 3 == 1) else 0.052
        geom_g["y"], geom_p["y"] = (round(mid_y + _sep, 4), round(mid_y - _sep, 4)) if geom_g["y"] >= geom_p["y"] else (round(mid_y - _sep, 4), round(mid_y + _sep, 4))


    import re as _re_tpl
    _dest_raw = str(job.get("destacada", ""))
    _m_num = _re_tpl.search(r"(\d{1,2})", _dest_raw)
    if str(job.get("dest_mode", "single")) == "single" and _m_num:
        _single_idx = max(0, min(13, int(_m_num.group(1)) - 1))
        pool_idxs = [_single_idx]
    elif not pool_idxs:
        pool_idxs = list(range(14))
    
    if not idx_cycle:
        idx_cycle = pool_idxs[:]
        random.shuffle(idx_cycle)
    tpl_idx = idx_cycle.pop()

    kw_smart, ctx_smart, kw_score = analizar_bloque_clave(tg_txt, tp_txt)
    if kw_smart:
        tg_txt, tp_txt = kw_smart, ctx_smart
    if only_kw_mode:
        if idx_b not in allowed_idxs:
            continue
        fin = min(fin, ini + int(fps * 1.8))
        last_kw_end = fin
        is_base_block = False  # En modo solo palabras clave, todos son keywords
    else:
        is_base_block = idx_b in base_block_indices
    is_real_kw = bool(kw_smart) and (kw_score >= 2) and not is_base_block
    if tg_txt and not is_real_kw:
        if not plantilla_mp and os.path.exists(os.path.expanduser("~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Templates/Edit/Titles/EBM_Clean_AutoCaptions.setting")):
            _imp = mp.ImportMedia([os.path.expanduser("~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Templates/Edit/Titles/EBM_Clean_AutoCaptions.setting")]) or []
            if _imp: plantilla_mp = _imp[0]
        if plantilla_mp:
            ins = mp.AppendToTimeline([{"mediaPoolItem": plantilla_mp, "startFrame": 0, "endFrame": fin - ini - 1, "mediaType": 1, "trackIndex": tg, "recordFrame": ini}])
            nuevo = ins[0] if ins else None
        else:
            copia.SetCurrentTimecode(a_tc(ini))
            nuevo = copia.InsertFusionTitleIntoTimeline("BigDeal Subtitulos") or copia.InsertFusionTitleIntoTimeline("Text+")
        if nuevo and aplicar_base_ctx(nuevo, tg_txt, geom_g): n += 1
    if is_real_kw:
        tpl_k = f"template_{(tpl_idx % 14) + 1:02d}"
        if plantilla_mp:
            ins = mp.AppendToTimeline([{"mediaPoolItem": plantilla_mp, "startFrame": 0, "endFrame": fin - ini - 1, "mediaType": 1, "trackIndex": tg, "recordFrame": ini}])
            nuevo = ins[0] if ins else None
        else:
            copia.SetCurrentTimecode(a_tc(ini))
            nuevo = copia.InsertFusionTitleIntoTimeline("BigDeal Subtitulos") or copia.InsertFusionTitleIntoTimeline("Text+")
        if nuevo:
            comp_dst = nuevo.GetFusionCompByIndex(1)
            tools_tp = list((comp_dst.GetToolList(False, "TextPlus") or {}).values()) if comp_dst else []
            if tools_tp:
                tool = tools_tp[0]
                for extra_tp in tools_tp[1:]:
                    try:
                        extra_tp.StyledText = ""
                        extra_tp.SetInput("Opacity1", 0.0)
                        extra_tp.SetInput("Enabled1", 0)
                    except Exception: pass
                kw_vals = extract_kw_vals(tpl_k)
                raw_font = str(kw_vals.get("Font", "Poppins"))
                font_n = raw_font if any(k in raw_font.lower() for k in ("script", "snell", "brush", "cursive", "hand", "sign", "callig", "edward", "vibes", "pacifico", "lobster", "italic", "savoye", "zapfino", "rubik")) else "Poppins"
                is_scr = any(k in font_n.lower() for k in ("script", "snell", "brush", "cursive", "hand", "sign", "callig", "edward", "vibes", "pacifico", "lobster", "italic", "savoye", "zapfino"))
                final_kw = tg_txt.capitalize() if is_scr else tg_txt
                sz_kw = round(geom_g["size"] * (0.84 if is_scr else 1.0), 4)
                for k, v in kw_vals.items():
                    if k in ("StyledText", "Size", "Center", "Alpha2", "ElementShape2", "ElementShape3", "Offset2", "Offset3"): continue
                    if tpl_k != "template_04":
                        if k in ("Enabled2", "Enabled3", "Enabled4", "Enabled5"): v = 0
                        if k == "Name1" and "Solid" in str(v): v = "Text Fill"
                    else:
                        if k in ("Enabled3", "Enabled4"): v = 0
                    try: tool.SetInput(k, v)
                    except Exception: pass
                tool.SetInput("Font", font_n)
                tool.SetInput("Style", "Regular" if is_scr else "Bold")
                tool.SetInput("Size", sz_kw)
                tool.SetInput("Center", {1: geom_g["x"], 2: geom_g["y"], 3: 0.0})
                rgb_col, has_glow = TPL_COLORS.get(tpl_k, ((1.0, 0.88, 0.05), True))
                tool.SetInput("Red1", rgb_col[0])
                tool.SetInput("Green1", rgb_col[1])
                tool.SetInput("Blue1", rgb_col[2])
                if has_glow:
                    try:
                        mout = next((t for t in (comp_dst.GetToolList(False) or {}).values() if t.GetAttrs("TOOLS_RegID") == "MediaOut"), None)
                        if mout:
                            sg = comp_dst.AddTool("SoftGlow")
                            sg.SetInput("Gain", 0.45)
                            sg.SetInput("XGlowSize", 14.0)
                            sg.ConnectInput("Input", tool)
                            mout.ConnectInput("Input", sg)
                    except Exception:
                        pass
                if tpl_k == "template_04" or (len(pool_idxs) > 1 and idx_b % 4 == 0):
                    try:
                        comp_dst.CurrentTime = 0
                        tool.AddModifier("StyledText", "TextScramble")
                        scram = tool.StyledText.GetConnectedOutput().GetTool()
                        scram.SetInput("InputText", final_kw)
                        scram.AddModifier("Randomness", "BezierSpline")
                        scram.Randomness[0] = 1.0
                        scram.Randomness[10] = 0.0
                    except Exception:
                        tool.SetInput("StyledText", final_kw)
                else:
                    try: tool.StyledText = final_kw
                    except Exception: pass
                    tool.SetInput("StyledText", final_kw)
                n += 1

    if tp_txt:
        if plantilla_mp:
            ins = mp.AppendToTimeline([{"mediaPoolItem": plantilla_mp, "startFrame": 0, "endFrame": fin - ini - 1, "mediaType": 1, "trackIndex": tp, "recordFrame": ini}])
            nuevo = ins[0] if ins else None
        else:
            copia.SetCurrentTimecode(a_tc(ini))
            nuevo = copia.InsertFusionTitleIntoTimeline("BigDeal Subtitulos") or copia.InsertFusionTitleIntoTimeline("Text+")
        if nuevo and aplicar_base_ctx(nuevo, tp_txt, geom_p): n += 1

    if sfx_enabled and sfx_files and is_real_kw:
        if len(pool_idxs) == 1:
            if not sfx_pool:
                sfx_pool = [sorted(sfx_files)[pool_idxs[0] % len(sfx_files)]]
            chosen_sfx = sfx_pool[0]
        else:
            if not sfx_pool:
                sfx_pool = sfx_files[:]; random.shuffle(sfx_pool)
            chosen_sfx = sfx_pool.pop()
        mp.SetCurrentFolder(sfx_bin)
        imp = mp.ImportMedia([chosen_sfx])
        if imp:
            mp.AppendToTimeline([{"mediaPoolItem": imp[0], "startFrame": 0, "endFrame": int(fps * 1.0), "trackIndex": 2, "recordFrame": ini, "mediaType": 2}])
            sfx_added += 1

for a2 in (copia.GetItemListInTrack("audio", 2) or []):
    try: a2.SetProperty("Volume", -12.0)
    except Exception: pass

# LIMPIEZA FINAL GARANTIZADA DE WHITE SOLID FILL Y GLOW GIGANTE
try:
    for _vtr in range(1, copia.GetTrackCount("video") + 1):
        for _it in (copia.GetItemListInTrack("video", _vtr) or []):
            _c = _it.GetFusionCompByIndex(1)
            if not _c: continue
            _tps = list((_c.GetToolList(False, "TextPlus") or {}).values())
            for _ex in _tps[1:]:
                try:
                    _ex.StyledText = " "
                    _ex.SetInput("Alpha1", 0.0)
                    _ex.SetInput("Alpha2", 0.0)
                    _ex.SetInput("Alpha3", 0.0)
                    _ex.SetInput("Enabled1", 0)
                except Exception:
                    pass
            if tpl_k != "template_04":
                for _gl in list((_c.GetToolList(False, "Glow") or {}).values()) + list((_c.GetToolList(False, "SoftGlow") or {}).values()):
                    try: _gl.Delete()
                    except Exception: pass
except Exception:
    pass

if copia.GetTrackCount("subtitle") > 0: copia.SetTrackEnable("subtitle", 1, False)
log(f"OK | {copia.GetName()} | EBM_Cols: {len(ebm_columns)} | Cajas: {n} | SFX: {sfx_added}")
