#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenera la galería visual y los desplegables de catalogo.html
desde davinci_captions_index.json (18 plantillas), de forma quirúrgica."""
import json, re, sys

HTML = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"
JSON = "/Users/nazmini/Documents/catalogo-estilos/davinci_captions_index.json"

with open(JSON, encoding="utf-8") as f:
    data = json.load(f)

captions = data["captions"]

def slug(nombre):
    return re.sub(r'[^a-z0-9]+', '-', nombre.strip().lower()).strip('-')

def nombre_archivo(preview_mp4):
    return preview_mp4.rsplit("/", 1)[-1]

# ---------- 1. Tarjetas de galería dinámicas ----------
tarjetas = []
for c in captions:
    s = slug(c["name"])
    archivo = nombre_archivo(c["preview_mp4"])
    tarjetas.append(f'''        <div class="ac-preview-card" data-template="{s}" style="background:#0f172a;border:2px solid #374155;border-radius:10px;padding:12px;cursor:pointer;text-align:center;transition:border .2s">
          <div style="font-size:11px;color:#94a3b8;margin-bottom:8px">{c["name"]}</div>
          <div style="width:100%;height:90px;background:#000;border-radius:6px;overflow:hidden;position:relative">
            <video class="ac-preview-video" src="previews_captions/{archivo}" muted loop playsinline style="width:100%;height:100%;object-fit:cover;display:none" onmouseenter="this.play()" onmouseleave="this.pause();this.currentTime=0"></video>
            <div class="ac-preview-placeholder" style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;color:#64748b;font-size:11px">Preview no disponible</div>
          </div>
        </div>''')

bloque_galeria = "\n".join(tarjetas) + "\n"

# ---------- 2. Opciones de desplegables ----------
opciones = []
for c in captions:
    s = slug(c["name"])
    opciones.append(f'            <option value="{s}">{c["name"]}</option>')
bloque_opciones = "\n".join(opciones) + "\n"

with open(HTML, encoding="utf-8") as f:
    html = f.read()

# ---------- 3. Reemplazar tarjetas estáticas (líneas 558-593) ----------
inicio_grid = html.index('<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:16px" id="autocaptions-gallery">')
cierre_grid = html.index('</div>', inicio_grid)
html = html[:inicio_grid] + (
    '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:16px" id="autocaptions-gallery">\n'
    + bloque_galeria +
    '</div>'
) + html[cierre_grid:]

# ---------- 4. Reemplazar desplegable Palabra Normal ----------
marcador_normal_inicio = '<select id="ac-selector-normal" style="width:100%;background:#0f172a;border:1px solid #374155;border-radius:8px;padding:8px 12px;color:#f8fafc;font-size:13px">'
marcador_normal_cierre = '</select>'
pos_n_i = html.index(marcador_normal_inicio)
pos_n_c = html.index(marcador_normal_cierre, pos_n_i) + len(marcador_normal_cierre)
html = html[:pos_n_i] + marcador_normal_inicio + "\n" + bloque_opciones + '          </select>' + html[pos_n_c:]

# ---------- 5. Reemplazar desplegable Palabra Destacada ----------
marcador_d_i = '<select id="ac-selector-destacada" style="width:100%;background:#0f172a;border:1px solid #374155;border-radius:8px;padding:8px 12px;color:#f8fafc;font-size:13px">'
pos_d_i = html.index(marcador_d_i)
pos_d_c = html.index(marcador_normal_cierre, pos_d_i) + len(marcador_normal_cierre)  # mismo cierre </select>
html = html[:pos_d_i] + marcador_d_i + "\n" + bloque_opciones + '          </select>' + html[pos_d_c:]

with open(HTML, "w", encoding="utf-8") as f:
    f.write(html)

print(f"OK: {len(captions)} plantillas renderizadas en galería y desplegables.")
for c in captions:
    print(" -", c["name"], "->", nombre_archivo(c["preview_mp4"]))
