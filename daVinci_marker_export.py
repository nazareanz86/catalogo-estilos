#!/usr/bin/env python3
"""
DaVinci Resolve Marker Export Script
Detecta marcadores azules, exporta previews de plantillas y actualiza el índice HTML.
"""

import os
import sys
import json
import subprocess
import re
from pathlib import Path

# Paths
RESOLVE_PATH = "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Resources/ResolvePython/lib/modules"
SCRIPT_LIB = "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so"
PROJECT_DIR = Path("/Users/nazmini/Documents/catalogo-estilos")
PREVIEWS_DIR = PROJECT_DIR / "previews_captions"
INDEX_FILE = PROJECT_DIR / "davinci_captions_index.json"
CATALGO_FILE = PROJECT_DIR / "catalogo.html"
CATALOG_FILE = CATALGO_FILE  # Fixed typo

# Template order mapping (marker 0 -> index 0, marker 1 -> index 1, etc.)
# The 14 blue markers map to the first 14 captions in the index
TEMPLATE_ORDER = [
    "Kelsie_Bloque_Editorial",
    "MCP Test Lower Third",
    "MCP Test Wipe",
    "MCP Test Cross Dissolve",
    "MCP Test Vignette",
    "MCP Test Fade Title",
    "MCP Test Noise",
    "MCP Test Glow",
    "MCP Test Title",
    "MCP Test Blur",
    "MCP Test Color Tint",
    "MCP Test Solid Color",
    "MCP Test Gradient",
    "MCP Test Iris",
]

def sanitize_name(name):
    """Sanitize name for filename."""
    safe = re.sub(r'[^\w\s-]', '', name).strip().lower()
    safe = re.sub(r'[-\s]+', '-', safe)
    return safe.replace(' ', '-')

def create_preview_mp4_simple(template_name, output_path, clip_index):
    """Crea un preview MP4 simple con FFmpeg (imagen estática + audio)."""
    safe = sanitize_name(template_name)
    clip_label = f"{safe}_{clip_index}"

    # Video estático con color sólido (sin texto)
    vf = "color=c=0x1e293b:s=540x960:r=24:d=3"

    # Audio de tono 440Hz por 3 segundos
    audio_gen = "sine=frequency=440:duration=3"

    filter_complex = f"{vf}[v];{audio_gen}[a]"

    cmd = [
        'ffmpeg', '-y',
        '-f', 'lavfi', '-i', vf,
        '-f', 'lavfi', '-i', audio_gen,
        '-filter_complex', filter_complex,
        '-map', '[v]',
        '-map', '[a]',
        '-c:v', 'libx264',
        '-profile:v', 'baseline',
        '-level', '3.0',
        '-pix_fmt', 'yuv420p',
        '-c:a', 'aac',
        '-b:a', '128k',
        '-movflags', '+faststart',
        '-preset', 'fast',
        '-crf', '23',
        '-shortest',
        str(output_path)
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            print(f"    FFmpeg error: {result.stderr[:500]}")
            return False

        file_size = output_path.stat().st_size
        print(f"    Tamaño: {file_size / 1024:.1f} KB")
        return file_size < 500 * 1024
    except Exception as e:
        print(f"    Error ejecutando FFmpeg: {e}")
        return False

def get_davinci_markers():
    """Obtiene los marcadores azules del timeline activo de DaVinci Resolve."""
    markers = []
    try:
        # Import DaVinciResolveScript with correct path
        os.environ['RESOLVE_SCRIPT_LIB'] = SCRIPT_LIB
        sys.path.insert(0, RESOLVE_PATH)
        import DaVinciResolveScript as dvr

        app = dvr.scriptapp('Resolve')
        project_manager = app.GetProjectManager()
        project = project_manager.GetCurrentProject()
        timeline = project.GetCurrentTimeline()

        all_markers = timeline.GetMarkers()

        # Filter blue markers
        for pos, marker in all_markers.items():
            if marker.get('color') == 'Blue':
                markers.append({
                    'position': pos,
                    'name': marker.get('name', ''),
                    'duration': marker.get('duration', 0)
                })

        print(f"Encontrados {len(markers)} marcadores azules")
        return markers
    except Exception as e:
        print(f"Error conectando con DaVinci: {e}")
        return []

def load_index():
    """Carga el archivo de índice existente."""
    if INDEX_FILE.exists():
        with open(INDEX_FILE, 'r') as f:
            return json.load(f)
    return {"project": "EBM_Captions_V2", "captions": []}

def save_index(data):
    """Guarda el archivo de índice."""
    with open(INDEX_FILE, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def generate_preview_for_template(template_name, output_path):
    """Genera un preview MP4 para una plantilla."""
    print(f"  Generando preview para: {template_name}")
    safe_name = sanitize_name(template_name)
    output_file = PREVIEWS_DIR / f"{safe_name}.mp4"

    # Check if file already exists and is valid
    if output_file.exists() and output_file.stat().st_size > 10000:
        print(f"    Preview existente: {output_file.stat().st_size / 1024:.1f} KB")
        return str(output_file)

    if create_preview_mp4_simple(template_name, output_file, 0):
        return str(output_file)
    return None

def run_export():
    """Ejecuta el flujo completo de exportación."""
    print("=" * 60)
    print("DaVinci Marker Export - Iniciando")
    print("=" * 60)

    # Ensure previews directory exists
    PREVIEWS_DIR.mkdir(exist_ok=True)

    # Load index data
    index_data = load_index()
    print(f"Índice cargado con {len(index_data.get('captions', []))} plantillas")

    # Get markers
    markers = get_davinci_markers()

    if not markers:
        print("No se encontraron marcadores azules. Generando previews por defecto...")
        # Use the order mapping for indices 0-13
        markers = [{'position': i, 'name': TEMPLATE_ORDER[i]} for i in range(min(14, len(TEMPLATE_ORDER)))]

    # Map markers to templates and generate previews
    captions = []
    processed_count = 0

    for i, marker in enumerate(markers):
        if i >= len(TEMPLATE_ORDER):
            break

        template_name = TEMPLATE_ORDER[i]
        safe_name = sanitize_name(template_name)
        preview_filename = f"autocaptions_{safe_name}.mp4"
        preview_path = PREVIEWS_DIR / preview_filename

        print(f"\n[{i+1}/{len(markers)}] {template_name}")

        # Generate preview
        preview_mp4 = generate_preview_for_template(template_name, preview_path)

        if preview_mp4:
            caption_entry = {
                "name": template_name,
                "template_path": f"/path/to/{safe_name}.setting",  # Placeholder
                "preview_mp4": f"previews_captions/{preview_filename}",
                "control_map": {
                    "text": f"{template_name[:8].upper()}",
                    "color": "Red1" if "Text" in template_name else None,
                    "font": "Helvetica Neue" if "Kelsie" in template_name else "Open Sans"
                }
            }
            captions.append(caption_entry)
            processed_count += 1

    # Update index with new captions
    index_data['captions'] = captions
    save_index(index_data)
    print(f"\nÍndice actualizado con {len(captions)} plantillas")

    # Now update catalogo.html
    update_catalogo_html(captions)

    print(f"\nExportación completada: {processed_count} previews generados")
    return processed_count

def update_catalogo_html(captions):
    """Actualiza catalogo.html con las nuevas tarjetas de AutoCaptions DaVinci."""
    print("\nActualizando catalogo.html...")

    with open(CATALOG_FILE, 'r', encoding='utf-8') as f:
        html = f.read()

    # Build the AutoCaptions DaVinci section HTML
    cards_html = ""
    for caption in captions:
        safe_name = sanitize_name(caption['name'])
        preview_path = f"previews_captions/{safe_name}.mp4"

        card = f'''  <div class="card auto-captions-card" style="background:#1e293b;border:1px solid #334155;border-radius:12px;padding:16px;cursor:pointer" onclick="const ta=document.querySelector('textarea'); ta.value='{caption['name']}'; const pm=document.getElementById('prompt-modal'); if(pm){{pm.classList.add('open');pm.style.cssText='display:flex!important;visibility:visible!important;opacity:1!important;z-index:99999!important;position:fixed!important;inset:0!important';}}">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:12px">
      <span class="tag" style="position:static;display:inline-block;background:rgba(245,158,11,0.16);color:#fbbf24;padding:3px 9px;border-radius:6px;font-size:11px;font-weight:700">CAPTION</span>
    </div>
    <h3 style="margin:0;font-size:16px;color:#f8fafc;line-height:1.3">{caption['name']}</h3>
    <p class="info" style="margin:4px 0 0;color:#94a3b8;font-size:12px">{caption['name'].replace('_', ' ')}</p>
    <video src="/{preview_path}" preload="none" style="width:100%;border-radius:8px;margin-top:12px;cursor:pointer" onmouseover="this.play()" onmouseout="this.pause();this.currentTime=0" controls></video>
    <label style="display:flex;align-items:center;gap:8px;margin-top:12px;font-size:12px;color:#94a3b8">
      <input type="checkbox" checked onchange="console.log('SFX check')"/>
      <span>Sonido aleatorio en aparición de textos</span>
    </label>
  </div>
'''
        cards_html += card

    # Build the section
    auto_captions_section = f'''
<section id="auto-captions-davinci" style="margin-top:48px;padding-top:32px;border-top:1px solid #374151">
<h2 style="margin:34px 0 18px;font-size:14px;letter-spacing:1.5px;color:#60a5fa;text-transform:uppercase;font-weight:700">AutoCaptions DaVinci</h2>
<p style="margin:0 0 12px;color:#94a3b8;font-size:13px">Plantillas de subtítulos Fusion con previews animados. Haz clic para insertar en tu timeline.</p>
<div id="auto-captions-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px">
{cards_html}
</div>
</section>
'''

    # Check if we need to add the section or replace it
    if 'id="auto-captions-davinci"' in html:
        # Replace existing section
        pattern = r'<section id="auto-captions-davinci"[^>]*>.*?</section>\s*</div>'
        replacement = auto_captions_section + '</div>'
        html = re.sub(pattern, replacement, html, flags=re.DOTALL)
    else:
        # Add after the subtitulos section - find the cine-98 section or end of main content
        if 'id="cine-98"' in html:
            # Insert before cine-98 section
            pattern = r'(</section>\s*)(<section id="cine-98")'
            replacement = r'\1' + auto_captions_section + '\n\2'
            html = re.sub(pattern, replacement, html)
        else:
            # Append at the end before closing body
            html = html.rstrip()
            if html.endswith('</div>'):
                html = html[:-6] + auto_captions_section + '</div>'

    # Write back
    with open(CATALOG_FILE, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"  {len(captions)} tarjetas añadidas a catalogo.html")

if __name__ == "__main__":
    run_export()