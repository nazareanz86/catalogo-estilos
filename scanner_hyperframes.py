import json, os, re, subprocess, sys, time

job = json.load(open("/tmp/catalogo_python_job.json", encoding="utf-8")) if os.path.exists("/tmp/catalogo_python_job.json") else {}
vid_name = (job.get("video_name") or "").strip()
sub_mode = (job.get("sub_mode") or "replicar").lower()
ori = job.get("orientation") or "16:9"
use_alpha = bool(job.get("alpha"))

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
        sc_out = subprocess.check_output(["ffmpeg", "-i", found_vid, "-vf", "select=gt(scene\\,0.30),showinfo", "-f", "null", "-"], stderr=subprocess.STDOUT, text=True)
        det_cuts = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", sc_out)]
        if det_cuts: cuts = [0.0] + det_cuts
        for idx_c, t_sec in enumerate(cuts[:16], 1):
            shot_p = os.path.join(shots_dir, f"corte_{idx_c:02d}_{t_sec:.2f}s.png")
            subprocess.run(["ffmpeg", "-y", "-ss", str(t_sec), "-i", found_vid, "-vframes", "1", "-q:v", "2", shot_p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

scene_colors = []
shots_list = sorted(os.listdir(shots_dir)) if os.path.isdir(shots_dir) else []
for s in shots_list:
    sp = os.path.join(shots_dir, s)
    try:
        raw_rgb = subprocess.check_output(["ffmpeg", "-v", "error", "-i", sp, "-vf", "scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stderr=subprocess.DEVNULL)
        if len(raw_rgb) >= 3:
            r, g, b = raw_rgb[0]/255.0, raw_rgb[1]/255.0, raw_rgb[2]/255.0
            scene_colors.append((r, g, b, f"#{raw_rgb[0]:02x}{raw_rgb[1]:02x}{raw_rgb[2]:02x}"))
        else:
            scene_colors.append((0.08, 0.12, 0.22, "#141f38"))
    except Exception:
        scene_colors.append((0.08, 0.12, 0.22, "#141f38"))
if not scene_colors:
    scene_colors = [(0.08, 0.12, 0.22, "#141f38")] * len(cuts)

w_res, h_res = ("1920", "1080") if ori == "16:9" else ("1080", "1920")
bg_css = "transparent" if use_alpha else "#060b16"
slides_js = []
for i, t_start in enumerate(cuts):
    t_end = cuts[i + 1] if (i + 1) < len(cuts) else dur_sec
    col_hex = scene_colors[i % len(scene_colors)][3]
    slides_js.append({"idx": i + 1, "start": round(t_start, 2), "end": round(t_end, 2), "color": col_hex})

open(os.path.join(hf_dir, "hyperframes.json"), "w", encoding="utf-8").write(json.dumps({"slug": base_slug, "width": int(w_res), "height": int(h_res), "alpha": use_alpha, "sub_mode": sub_mode, "scenes": slides_js}, indent=2))

html_player = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>HyperFrames Clone - {base_slug}</title>
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ background:{bg_css}; color:#fff; font-family:Inter,system-ui,sans-serif; display:flex; flex-direction:column; align-items:center; justify-content:center; min-height:100vh; }}
  .stage {{ position:relative; width:{'960px' if ori=='16:9' else '405px'}; height:{'540px' if ori=='16:9' else '720px'}; border-radius:18px; overflow:hidden; box-shadow:0 24px 70px rgba(0,0,0,.75); border:1px solid rgba(255,255,255,.15); background:{bg_css}; }}
  .scene-layer {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; padding:32px; opacity:0; transform:scale(1.08) translateY(18px); transition:all .55s cubic-bezier(.16,1,.3,1); }}
  .scene-layer.active {{ opacity:1; transform:scale(1) translateY(0); }}
  .card-glass {{ background:rgba(15,23,42,.72); backdrop-filter:blur(14px); border:1px solid rgba(255,255,255,.22); border-radius:20px; padding:24px 28px; text-align:center; animation:floatCard 3s ease-in-out infinite; }}
  @keyframes floatCard {{ 0%,100%{{transform:translateY(0)}} 50%{{transform:translateY(-8px)}} }}
  .badge {{ display:inline-block; padding:4px 12px; border-radius:999px; font-size:11px; font-weight:800; background:rgba(56,189,248,.22); color:#38bdf8; margin-bottom:10px; }}
  .bar {{ position:absolute; bottom:0; left:0; height:5px; background:linear-gradient(90deg,#38bdf8,#10b981); width:0%; transition:width .1s linear; }}
  button {{ margin-top:14px; background:#1e293b; color:#fff; border:1px solid rgba(255,255,255,.2); padding:8px 16px; border-radius:10px; font-weight:700; cursor:pointer; }}
</style></head>
<body>
  <div class="stage" id="stage"></div>
  <button onclick="playAnim()">▶ Reproducir Clon HyperFrames</button>
<script>
const SCENES = {json.dumps(slides_js)};
const TOTAL = {round(dur_sec, 2)};
const stage = document.getElementById('stage');
SCENES.forEach(s => {{
  const d = document.createElement('div'); d.className = 'scene-layer'; d.id = 'sc_' + s.idx;
  d.style.background = {'"transparent"' if use_alpha else '`radial-gradient(circle at 30% 20%, ${s.color}, #060b16 80%)`'};
  d.innerHTML = `<div class="card-glass"><span class="badge">ESCENA #${{s.idx}} · ${{s.start}}s - ${{s.end}}s</span><h1>HyperFrames Clonado</h1><p style="opacity:.75;font-size:13px;margin-top:6px;">Estilo: {sub_mode}</p></div>`;
  stage.appendChild(d);
}});
const bar = document.createElement('div'); bar.className = 'bar'; stage.appendChild(bar);
let timer = null;
function playAnim() {{
  if (timer) clearInterval(timer);
  const t0 = performance.now();
  timer = setInterval(() => {{
    const elap = (performance.now() - t0) / 1000;
    bar.style.width = Math.min(100, (elap / TOTAL) * 100) + '%';
    SCENES.forEach(s => {{
      const el = document.getElementById('sc_' + s.idx);
      if (elap >= s.start && elap < s.end) el.classList.add('active'); else el.classList.remove('active');
    }});
    if (elap >= TOTAL) clearInterval(timer);
  }}, 50);
}}
playAnim();
</script></body></html>"""
open(os.path.join(hf_dir, "index.html"), "w", encoding="utf-8").write(html_player)

root_b = mp.GetRootFolder()
clone_bin = next((f for f in (root_b.GetSubFolderList() or []) if f.GetName() == "Clonador_Referencias"), None) or mp.AddSubFolder(root_b, "Clonador_Referencias")
mp.SetCurrentFolder(clone_bin)
time.sleep(2.0)
new_tl = None
for attempt in range(1, 20):
    cand = f"RefClone_{base_slug[:20]}" if attempt == 1 else f"RefClone_{base_slug[:18]}_{attempt:02d}"
    new_tl = mp.CreateEmptyTimeline(cand)
    if new_tl: break
    time.sleep(0.5)

if new_tl:
    time.sleep(1.2)
    proj.SetCurrentTimeline(new_tl)
    new_tl.SetSetting("timelineResolutionWidth", w_res)
    new_tl.SetSetting("timelineResolutionHeight", h_res)
    while new_tl.GetTrackCount("video") < 3:
        new_tl.AddTrack("video")

    if found_vid:
        imp = mp.ImportMedia([found_vid])
        if imp:
            mp.AppendToTimeline([{"mediaPoolItem": imp[0], "startFrame": 0, "endFrame": int(dur_sec * fps), "mediaType": 1, "trackIndex": 1, "recordFrame": 0}])

    for i, t_start in enumerate(cuts):
        ini_f = int(t_start * fps)
        r_c, g_c, b_c, hex_c = scene_colors[i % len(scene_colors)]
        new_tl.SetCurrentTimecode(f"{ini_f//(int(fps)*3600):02d}:{(ini_f//(int(fps)*60))%60:02d}:{(ini_f//int(fps))%60:02d}:{ini_f%int(fps):02d}")
        if not use_alpha:
            bg_item = new_tl.InsertFusionGeneratorIntoTimeline("Background")
            if bg_item:
                comp_bg = bg_item.GetFusionCompByIndex(1)
                bg_tool = next((t for t in (comp_bg.GetToolList(False, "Background") or {}).values()), None) if comp_bg else None
                if bg_tool:
                    bg_tool.SetInput("TopLeftRed", r_c)
                    bg_tool.SetInput("TopLeftGreen", g_c)
                    bg_tool.SetInput("TopLeftBlue", b_c)

        txt_item = new_tl.InsertFusionTitleIntoTimeline("Text+")
        if txt_item:
            comp_tx = txt_item.GetFusionCompByIndex(1)
            tp = next((t for t in (comp_tx.GetToolList(False, "TextPlus") or {}).values()), None) if comp_tx else None
            if tp:
                tp.SetInput("StyledText", f"ESCENA #{i+1}\n{base_slug.upper()}")
                tp.SetInput("Font", "Poppins")
                tp.SetInput("Style", "Bold")
                tp.SetInput("Size", 0.065 if ori == "16:9" else 0.055)
                tp.AddModifier("Size", "BezierSpline")
                tp.Size[0] = 0.01
                tp.Size[12] = 0.065 if ori == "16:9" else 0.055

        new_tl.AddMarker(ini_f, "Cyan", f"Escena #{i+1} ({hex_c})", f"HyperFrames ({sub_mode})", 1)
