import json, os, random, re, shutil, subprocess, sys, time

LOG = "/tmp/catalogo_python_last.log"
def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

open(LOG, "w", encoding="utf-8").write("=== RUNNER AUTOCAPTIONS DESDE EBM_CAPTIONS_V2.DRT ===\n")

job = json.load(open("/tmp/catalogo_python_job.json", encoding="utf-8")) if os.path.exists("/tmp/catalogo_python_job.json") else {}
if "autocaptions" not in (job.get("page") or "").lower():
    bd_script = os.path.expanduser("~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py")
    if os.path.exists(bd_script):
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

sys.path.insert(0, os.path.expanduser("~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts"))
from motor_bigdeal import *
sys.path.insert(0, "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules")
import DaVinciResolveScript as dvr

resolve = dvr.scriptapp("Resolve")
pm = resolve.GetProjectManager()
proj = pm.GetCurrentProject()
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

vals_base = {"Font": "Poppins", "Style": "Bold", "Red1": 1.0, "Green1": 1.0, "Blue1": 1.0, "Alpha1": 1.0}
is_horiz = force_horiz or (not force_vert and int(copia.GetSetting("timelineResolutionWidth") or 1080) > int(copia.GetSetting("timelineResolutionHeight") or 1920))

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

def aplicar_base_ctx(item, txt, geom):
    comp = item.GetFusionCompByIndex(1)
    tools = list((comp.GetToolList(False, "TextPlus") or {}).values()) if comp else []
    if not tools: return False
    tool = tools[0]
    for k, v in vals_base.items():
        try: tool.SetInput(k, v)
        except Exception: pass
    try: tool.StyledText = txt
    except Exception: pass
    tool.SetInput("StyledText", txt)
    tool.SetInput("Font", "Poppins")
    tool.SetInput("Style", "Bold")
    tool.SetInput("Size", geom["size"])
    tool.SetInput("Center", {1: geom["x"], 2: geom["y"], 3: 0.0})
    return True

sfx_dir = "/Volumes/Generadores/Generadores/Sonidos/SFX/Sonidos para textos/"
sfx_files = [os.path.join(sfx_dir, f) for f in os.listdir(sfx_dir) if not f.startswith(".") and f.lower().endswith((".wav", ".mp3", ".aif", ".m4a"))] if os.path.isdir(sfx_dir) else []
sfx_pool = []
modos, ultimo_modo = ["apilado", "escalonado", "invertido"], None
idx_cycle = pool_idxs[:]
random.shuffle(idx_cycle)

n, sfx_added = 0, 0
for idx_b, (ini, fin, tg_txt, tp_txt, pos_rel) in enumerate(bloques):
    next_ini = bloques[idx_b + 1][0] if idx_b + 1 < len(bloques) else (fin + int(fps * 0.9))
    fin = max(ini + 14, next_ini - 1)
    modo = random.choice([m for m in modos if m != ultimo_modo] or modos)
    ultimo_modo = modo
    geom_g, geom_p = construir_geometria(tg_txt, tp_txt, pos_rel, modo)
    if is_horiz:
        geom_g["size"], geom_p["size"] = round(geom_g["size"] * 0.62, 4), round(geom_p["size"] * 0.68, 4)
        mid_y = max(0.28, min(0.42, (geom_g["y"] + geom_p["y"]) / 2.0))
        _sep = 0.032 if (idx_b % 3 == 1) else 0.044
        geom_g["y"], geom_p["y"] = (round(mid_y + _sep, 4), round(mid_y - _sep, 4)) if geom_g["y"] >= geom_p["y"] else (round(mid_y - _sep, 4), round(mid_y + _sep, 4))

    if not idx_cycle:
        idx_cycle = pool_idxs[:]
        random.shuffle(idx_cycle)
    tpl_idx = idx_cycle.pop()

    if tg_txt and ebm_live:
        tpl_k = f"template_{(tpl_idx % 14) + 1:02d}"
        lua_clip = ebm_live.get(tpl_k) or next(iter(ebm_live.values()))
        for layer_pos, comp_data in enumerate([lua_clip]):
            if plantilla_mp:
                ins = mp.AppendToTimeline([{"mediaPoolItem": plantilla_mp, "startFrame": 0, "endFrame": fin - ini - 1, "mediaType": 1, "trackIndex": tg + layer_pos, "recordFrame": ini}])
                nuevo = ins[0] if ins else None
            else:
                copia.SetCurrentTimecode(a_tc(ini))
                nuevo = copia.InsertFusionTitleIntoTimeline("Text+")
            if nuevo:
                comp_dst = nuevo.GetFusionCompByIndex(1)
                if comp_dst:
                    try:
                        mout_orig = next((t for t in (comp_dst.GetToolList(False) or {}).values() if t.GetAttrs("TOOLS_RegID") == "MediaOut"), None)
                        for old_t in list((comp_dst.GetToolList(False) or {}).values()):
                            if old_t != mout_orig:
                                old_t.Delete()
                        subprocess.run(["pbcopy"], input=comp_data, text=True); comp_dst.Paste()
                        mouts = [t for t in (comp_dst.GetToolList(False) or {}).values() if t.GetAttrs("TOOLS_RegID") == "MediaOut"]
                        pasted_mout = next((m for m in mouts if m != mout_orig), None)
                        src_out = None
                        if pasted_mout and pasted_mout.FindMainInput(1):
                            conn = pasted_mout.FindMainInput(1).GetConnectedOutput()
                            if conn: src_out = conn.GetTool()
                        if not src_out:
                            src_out = next((t for t in (comp_dst.GetToolList(False, "TextPlus") or {}).values()), None)
                        if pasted_mout:
                            pasted_mout.Delete()
                        if mout_orig and src_out:
                            mout_orig.ConnectInput("Input", src_out)
                    except Exception:
                        pass
                if update_ebm_clip(nuevo, tg_txt, geom_g, layer_pos == 0):
                    n += 1

    if tp_txt:
        if plantilla_mp:
            ins = mp.AppendToTimeline([{"mediaPoolItem": plantilla_mp, "startFrame": 0, "endFrame": fin - ini - 1, "mediaType": 1, "trackIndex": tp, "recordFrame": ini}])
            nuevo = ins[0] if ins else None
        else:
            copia.SetCurrentTimecode(a_tc(ini))
            nuevo = copia.InsertFusionTitleIntoTimeline("Text+")
        if nuevo and aplicar_base_ctx(nuevo, tp_txt, geom_p): n += 1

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
log(f"OK | {copia.GetName()} | EBM_Cols: {len(ebm_columns)} | Cajas: {n} | SFX: {sfx_added}")
