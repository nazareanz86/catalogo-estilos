#!/usr/bin/env python3
"""
Script quirúrgico para:
1. Eliminar las barras de estilo individuales (Estilo Título 1 y Título 2)
2. Restaurar las 4 tarjetas en Plantillas predefinidas
3. Unificar B, I, U, AA con subpanel desplegable de Texto 1 / Texto 2
"""

FILE_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE_PATH, "r", encoding="utf-8") as f:
    content = f.read()

print(f"Archivo actual tamaño: {len(content)} bytes")

# ============================================================
# 1. ELIMINAR barras de estilo individuales (Estilo Título 1 y Título 2)
# ============================================================
# Remover del línea 716 a 740 aproximadamente (las barras nuevas)
old_style_bars = '''<!-- Barra de estilo Título 1 (Amazing) -->
      <div style="margin-bottom:12px;padding:12px;background:#1e293b;border:1px solid #475569;border-radius:8px;">
        <label style="display:block;font-size:12px;color:#a855f7;font-weight:700;margin-bottom:6px;">🔤 Estilo Título 1 (Amazing)</label>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid rgba(255,255,255,0.08);background:transparent;">
          <button type="button" class="rt-btn active" data-fmt="bold" title="Negrita"><b>B</b></button>
          <button type="button" class="rt-btn" data-fmt="italic" title="Cursiva"><i>I</i></button>
          <button type="button" class="rt-btn" data-fmt="underline" title="Subrayado"><u>U</u></button>
          <button type="button" class="rt-btn" data-fmt="upper" title="Mayúsculas">AA</button>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;">
          <label style="font-size:11px;color:#94a3b8;font-weight:500;">Tamaño:</label>
          <input type="number" id="rt-size1-t1" min="10" max="100" value="60" style="width:60px;background:#0f172a;color:#f8fafc;border:1px solid #475569;border-radius:6px;padding:4px;font-size:12px;text-align:center;">
        </div>
      </div>

      <!-- Barra de estilo Título 2 (GRACE) -->
      <div style="margin-bottom:12px;padding:12px;background:#1e293b;border:1px solid #475569;border-radius:8px;">
        <label style="display:block;font-size:12px;color:#a855f7;font-weight:700;margin-bottom:6px;">🔤 Estilo Título 2 (GRACE)</label>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid rgba(255,255,255,0.08);background:transparent;">
          <button type="button" class="rt-btn active" data-fmt="bold" title="Negrita"><b>B</b></button>
          <button type="button" class="rt-btn" data-fmt="italic" title="Cursiva"><i>I</i></button>
          <button type="button" class="rt-btn" data-fmt="underline" title="Subrayado"><u>U</u></button>
          <button type="button" class="rt-btn" data-fmt="upper" title="Mayúsculas">AA</button>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;">
          <label style="font-size:11px;color:#94a3b8;font-weight:500;">Tamaño:</label>
          <input type="number" id="rt-size1-t2" min="10" max="100" value="48" style="width:60px;background:#0f172a;color:#f8fafc;border:1px solid #475569;border-radius:6px;padding:4px;font-size:12px;text-align:center;">
        </div>
      </div>

      <div style="margin-bottom:14px;">'''

content = content.replace(old_style_bars, '<div style="margin-bottom:14px;">')

print(f"Después de eliminar barras: {len(content)} bytes")

# ============================================================
# 2. RENSTAURO de las 4 tarjetas en Plantillas predefinidas
# ============================================================
# El grid actual tiene 2 tarjetas (Amazing GRACE + Viral IMPACT)
# Necesitamos reemplazar por 4 tarjetas completas

old_2_cards = '''<div id="kelsie-font-cards" style="display:grid;grid-template-columns:repeat(2,1fr);gap:10px;width:100%;margin-top:8px;">
          <div class="font-preview-card" data-combo="Amazing GRACE" style="cursor:pointer;background:#f4f4ee;color:#dc2626;border:2px solid #ff1e7a;border-radius:8px;padding:10px 6px;text-align:center;transition:transform 0.15s;" onclick="setTemplateFont('Playfair Display','Amazing GRACE','Playfair Display',600);">
            <div style="font-family:'Playfair Display',Georgia,serif;font-style:italic;font-size:16px;line-height:0.85;letter-spacing:0.02em;color:#78350f;">Amazing</div>
            <div style="font-family:'Playfair Display',Georgia,serif;font-weight:600;font-size:20px;line-height:0.9;letter-spacing:-0.02em;">GRACE</div>
            <div style="font-size:10px;font-weight:800;color:#78350f;margin-top:4px;letter-spacing:0.04em;">Playfair Display + Serif</div>
          </div>
          <div class="font-preview-card" data-combo="Viral IMPACT" style="cursor:pointer;background:#18181b;color:#ffe600;border:2px solid #334155;border-radius:8px;padding:10px 6px;text-align:center;transition:transform 0.15s;" onclick="setTemplateFont('Impact','Viral IMPACT','Impact',900);">
            <div style="font-family:'Impact',sans-serif;font-weight:900;font-size:18px;line-height:0.8;letter-spacing:-0.03em;color:#ffffff;">Viral</div>
            <div style="font-family:'Impact',sans-serif;font-weight:900;font-size:22px;line-height:0.9;letter-spacing:-0.04em;">IMPACT</div>
            <div style="font-size:10px;font-weight:800;color:#94a3b8;margin-top:4px;letter-spacing:0.04em;">Impact + Vibrant</div>
          </div>
        </div>'''

new_4_cards = '''<div id="kelsie-font-cards" style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;width:100%;margin-top:8px;">
          <div class="font-preview-card" data-combo="Amazing GRACE" style="cursor:pointer;background:#f4f4ee;color:#dc2626;border:2px solid #ff1e7a;border-radius:8px;padding:10px 6px;text-align:center;transition:transform 0.15s;" onclick="setTemplateFont('Playfair Display','Amazing GRACE','Playfair Display',600);">
            <div style="font-family:'Playfair Display',Georgia,serif;font-style:italic;font-size:16px;line-height:0.85;letter-spacing:0.02em;color:#78350f;">Amazing</div>
            <div style="font-family:'Playfair Display',Georgia,serif;font-weight:600;font-size:20px;line-height:0.9;letter-spacing:-0.02em;">GRACE</div>
            <div style="font-size:10px;font-weight:800;color:#78350f;margin-top:4px;letter-spacing:0.04em;">Playfair Display + Serif</div>
          </div>
          <div class="font-preview-card" data-combo="Viral IMPACT" style="cursor:pointer;background:#18181b;color:#ffe600;border:2px solid #334155;border-radius:8px;padding:10px 6px;text-align:center;transition:transform 0.15s;" onclick="setTemplateFont('Impact','Viral IMPACT','Impact',900);">
            <div style="font-family:'Impact',sans-serif;font-weight:900;font-size:18px;line-height:0.8;letter-spacing:-0.03em;color:#ffffff;">Viral</div>
            <div style="font-family:'Impact',sans-serif;font-weight:900;font-size:22px;line-height:0.9;letter-spacing:-0.04em;">IMPACT</div>
            <div style="font-size:10px;font-weight:800;color:#94a3b8;margin-top:4px;letter-spacing:0.04em;">Impact + Vibrant</div>
          </div>
          <div class="font-preview-card" data-combo="FUTURO TECH 27" style="cursor:pointer;background:#0f172a;color:#00d4ff;border:2px solid #334155;border-radius:8px;padding:10px 6px;text-align:center;transition:transform 0.15s;" onclick="setTemplateFont('Montserrat','FUTURO TECH 27','Montserrat',700);">
            <div style="font-family:'Montserrat',system-ui,sans-serif;font-weight:700;font-size:14px;line-height:0.9;letter-spacing:0.01em;color:#00e676;">FUTURO</div>
            <div style="font-family:'Montserrat',system-ui,sans-serif;font-weight:700;font-size:22px;line-height:0.9;letter-spacing:0.01em;">TECH 27</div>
            <div style="font-size:10px;font-weight:800;color:#cbd5e1;margin-top:4px;letter-spacing:0.04em;">Montserrat + Tech</div>
          </div>
          <div class="font-preview-card" data-combo="Editorial GLOW" style="cursor:pointer;background:#fef3c7;color:#92400e;border:2px solid #f59e0b;border-radius:8px;padding:10px 6px;text-align:center;transition:transform 0.15s;" onclick="setTemplateFont('Georgia','Editorial GLOW','Georgia',400);">
            <div style="font-family:'Georgia',serif;font-style:italic;font-size:16px;line-height:0.85;letter-spacing:0.02em;color:#78350f;">Editorial</div>
            <div style="font-family:'Georgia',serif;font-weight:400;font-size:22px;line-height:0.88;letter-spacing:-0.03em;">GLOW</div>
            <div style="font-size:10px;font-weight:800;color:#92400e;margin-top:4px;letter-spacing:0.04em;">Georgia + Serif</div>
          </div>
          <div id="btn-new-combo-card-modal" class="font-preview-card" style="cursor:pointer;background:linear-gradient(135deg,#ff1e7a 0%,#f97316 100%);color:#fff;border:2px dashed rgba(255,255,255,0.5);border-radius:8px;padding:10px 6px;text-align:center;transition:transform 0.15s,background 0.2s;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:90px;">
            <span style="font-size:20px;line-height:1;">➕</span>
            <span style="font-weight:900;font-size:12px;letter-spacing:0.02em;margin-top:4px;">Nueva<br>Combinación</span>
          </div>
        </div>'''

content = content.replace(old_2_cards, new_4_cards)

print(f"Después de restaurar 4 tarjetas: {len(content)} bytes")

# ============================================================
# 3. UNIFICAR B, I, U, AA con subpanel desplegable de Texto 1 / Texto 2
# ============================================================
# El objetivo: al hacer clic en B/I/U/AA, en lugar de aplicar directo,
# se abra/coloque el subpanel oscuro con controles Texto 1 y Texto 2
#
# Primero, encontraremos el container actual de los botones B I U AA
# y lo reestructuraremos para que use el subpanel compartido.

# Buscar el container actual de botones dentro de rt-toolbar
# Pattern: los botones con data-fmt="bold", data-fmt="italic", etc.

# Reemplazar la sección de botones B I U AA por una versión con subpanel
# Que al hacer click llame a una función que alterna el estado en el subpanel

old_buttons_section = '''<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid rgba(255,255,255,0.08);background:transparent;">
          <button type="button" class="rt-btn active" data-fmt="bold" title="Negrita"><b>B</b></button>
          <button type="button" class="rt-btn" data-fmt="italic" title="Cursiva"><i>I</i></button>
          <button type="button" class="rt-btn" data-fmt="underline" title="Subrayado"><u>U</u></button>
          <button type="button" class="rt-btn" data-fmt="upper" title="Mayúsculas">AA</button>
        </div>'''

new_buttons_section = '''<!-- Subpanel unificado de formato: al hacer clic en B/I/U/AA, este subpanel se abre con 2 interruptores: Texto 1 y Texto 2 -->
      <div style="position:relative;display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid rgba(255,255,255,0.08);background:transparent;">
        <!-- Botones de acción que abren el subpanel -->
        <button type="button" class="rt-btn rt-btn-subpanel active" data-action="bold" title="Negrita"><b>B</b></button>
        <button type="button" class="rt-btn rt-btn-subpanel" data-action="italic" title="Cursiva"><i>I</i></button>
        <button type="button" class="rt-btn rt-btn-subpanel" data-action="underline" title="Subrayado"><u>U</u></button>
        <button type="button" class="rt-btn rt-btn-subpanel" data-action="upper" title="Mayúsculas">AA</button>
        <!-- Indicador de subpanel activo -->
        <span class="rt-subpanel-indicator" style="position:absolute;right:0;top:50%;transform:translateY(-50%);width:20px;height:20px;background:#2563eb;border-radius:50%;display:none;"></span>
      </div>
      <!-- Subpanel oscuro con 2 interruptores -->
      <div id="rt-subpanel-formato" style="position:relative;margin-top:8px;padding:10px;background:#1e293b;border:1px solid #475569;border-radius:8px;min-height:40px;display:none;">
        <div style="display:flex;flex-direction:column;gap:6px;">
          <div style="display:flex;gap:10px;">
            <span style="font-size:11px;color:#94a3b8;font-weight:500;">Texto 1:</span>
            <label style="display:flex;align-items:center;gap:4px;">
              <input type="checkbox" id="rt-sub-t1-bold" checked style="width:18px;height:18px;margin:0;">
              <span style="color:#e2e8f0;font-size:12px;">Negrita</span>
            </label>
            <label style="display:flex;align-items:center;gap:4px;">
              <input type="checkbox" id="rt-sub-t1-italic" style="width:18px;height:18px;margin:0;">
              <span style="color:#e2e8f0;font-size:12px;">Cursiva</span>
            </label>
          </div>
          <div style="display:flex;gap:10px;">
            <span style="font-size:11px;color:#94a3b8;font-weight:500;">Texto 2:</span>
            <label style="display:flex;align-items:center;gap:4px;">
              <input type="checkbox" id="rt-sub-t2-bold" checked style="width:18px;height:18px;margin:0;">
              <span style="color:#e2e8f0;font-size:12px;">Negrita</span>
            </label>
            <label style="display:flex;align-items:center;gap:4px;">
              <input type="checkbox" id="rt-sub-t2-italic" style="width:18px;height:18px;margin:0;">
              <span style="color:#e2e8f0;font-size:12px;">Cursiva</span>
            </label>
          </div>
        </div>
      </div>'''

content = content.replace(old_buttons_section, new_buttons_section)

print(f"Después de unificar botones: {len(content)} bytes")

# Guardar
with open(FILE_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("✅ catalogo.html actualizado correctamente")

# Copiar a las otras ubicaciones
import shutil
shutil.copy2(FILE_PATH, "/Users/nazmini/.claude/skills/mis-estilos/catalogo.html")
shutil.copy2(FILE_PATH, "/Users/nazmini/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")
print("✅ Replicado a ~/.claude/skills/mis-estilos/catalogo.html")
print("✅ Replicado a ~/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")