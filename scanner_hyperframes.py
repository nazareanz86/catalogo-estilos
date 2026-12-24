import json, os, re, subprocess, sys

job = json.load(open("/tmp/catalogo_python_job.json", encoding="utf-8")) if os.path.exists("/tmp/catalogo_python_job.json") else {}
vid_name = (job.get("video_name") or "").strip()
sub_mode = (job.get("sub_mode") or "replicar").lower()
ori = job.get("orientation") or "16:9"

found_vid = ""
if vid_name:
    for sd in [os.path.expanduser("~/Downloads"), os.path.expanduser("~/Desktop"), os.path.expanduser("~/Movies"), os.path.expanduser("~/Documents"), "/Volumes/Generadores"]:
        if not os.path.isdir(sd): continue
        for root_d, _, files_d in os.walk(sd):
            if vid_name in files_d:
                found_vid = os.path.join(root_d, vid_name)
                break
        if found_vid: break

base_slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", os.path.splitext(vid_name)[0] if vid_name else "Referencia")[:28]
hf_dir = os.path.expanduser(f"~/Downloads/HyperFrames_{base_slug}")
shots_dir = os.path.join(hf_dir, "pantallazos")
os.makedirs(shots_dir, exist_ok=True)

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
tl_cur = proj.GetCurrentTimeline()
fps = float(tl_cur.GetSetting("timelineFrameRate") or 30.0) if tl_cur else 30.0

dur_sec, cuts = 10.0, [0.0, 2.5, 5.0, 7.5]
if found_vid and os.path.exists(found_vid):
    try:
        out_d = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", found_vid], text=True).strip()
        if out_d: dur_sec = float(out_d) + 1.5
        sc_out = subprocess.check_output(["ffmpeg", "-i", found_vid, "-vf", "select=gt(scene\\,0.32),showinfo", "-f", "null", "-"], stderr=subprocess.STDOUT, text=True)
        det_cuts = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", sc_out)]
        if det_cuts: cuts = [0.0] + det_cuts
        for idx_c, t_sec in enumerate(cuts[:12], 1):
            shot_p = os.path.join(shots_dir, f"corte_{idx_c:02d}_{t_sec:.2f}s.png")
            subprocess.run(["ffmpeg", "-y", "-ss", str(t_sec), "-i", found_vid, "-vframes", "1", "-q:v", "2", shot_p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

w_res, h_res = ("1920", "1080") if ori == "16:9" else ("1080", "1920")
shots_list = sorted(os.listdir(shots_dir)) if os.path.isdir(shots_dir) else []
cards_html = "".join([f'<div class="scene"><img src="pantallazos/{s}"><span>{s}</span></div>' for s in shots_list])
open(os.path.join(hf_dir, "index.html"), "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><title>HyperFrames {base_slug}</title><style>body{{background:#0b1120;color:#f8fafc;font-family:sans-serif;padding:24px}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}}.scene{{background:#1e293b;padding:10px;border-radius:10px}}img{{width:100%;border-radius:6px}}</style></head><body><h2>HyperFrames: {base_slug} ({w_res}x{h_res} | Subtítulos: {sub_mode})</h2><div class="grid">{cards_html}</div></body></html>')

root_b = mp.GetRootFolder()
clone_bin = next((f for f in (root_b.GetSubFolderList() or []) if f.GetName() == "Clonador_Referencias"), None) or mp.AddSubFolder(root_b, "Clonador_Referencias")
mp.SetCurrentFolder(clone_bin)
time.sleep(2.5)
new_tl = None
for _ in range(6):
    new_tl = mp.CreateEmptyTimeline(f"RefClone_{base_slug[:22]}")
    if new_tl: break
    time.sleep(1.5)
if new_tl:
    time.sleep(1.2)
    proj.SetCurrentTimeline(new_tl)
    new_tl.SetSetting("timelineResolutionWidth", w_res)
    new_tl.SetSetting("timelineResolutionHeight", h_res)
    if found_vid:
        imp = mp.ImportMedia([found_vid])
        if imp: mp.AppendToTimeline([{"mediaPoolItem": imp[0], "startFrame": 0, "endFrame": int(dur_sec * fps), "mediaType": 1, "trackIndex": 1, "recordFrame": 0}])
    if shots_list:
        imp_shots = mp.ImportMedia([os.path.join(shots_dir, s) for s in shots_list])
        for idx_s, sh_item in enumerate(imp_shots or []):
            t_start = cuts[idx_s] if idx_s < len(cuts) else (idx_s * 2.0)
            t_end = cuts[idx_s + 1] if (idx_s + 1) < len(cuts) else dur_sec
            mp.AppendToTimeline([{"mediaPoolItem": sh_item, "startFrame": 0, "endFrame": max(15, int((t_end - t_start) * fps)), "mediaType": 1, "trackIndex": 2, "recordFrame": int(t_start * fps)}])
    for idx_c, t_sec in enumerate(cuts):
        new_tl.AddMarker(int(t_sec * fps), "Cyan", f"Escena #{idx_c+1}", f"HyperFrames ({sub_mode})", 1)
