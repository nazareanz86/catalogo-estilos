#!/usr/bin/env python3
"""
Script quirúrgico para:
1. Eliminar Fuente 3 y Fuente 4 del Combinador de Fuentes
2. Añadir barras de estilo individuales para Título 1 y Título 2 justo después del grid kelsie-font-cards
"""

FILE_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE_PATH, "r", encoding="utf-8") as f:
    content = f.read()

print(f"Archivo original tamaño: {len(content)} bytes")

# ============================================================
# 1. ELIMINAR Fuente 3 y Fuente 4 del HTML del Combinador
# ============================================================

# Quitar labels de Fuente 3 y Fuente 4
old_font34_labels = '''<label style="display:flex;flex-direction:column;gap:4px;font-size:12px;color:#a855f7;font-weight:700;">Fuente 3 (Opcional / Apoyo)</label>
        <label style="display:flex;flex-direction:column;gap:4px;font-size:12px;color:#a855f7;font-weight:700;">Fuente 4 (Opcional / Detalle)</label>'''

content = content.replace(old_font34_labels, '')

# Quitar grid de selectores extra (slot 3 y 4)
old_font_selectors_extra = '''<div id="font-selectors-container-extra" style="display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-bottom:14px;">
        <select class="font-selector" data-slot="3" style="background:#1e293b;color:#f8fafc;border:1px solid #475569;border-radius:8px;padding:8px 10px;font-size:13px;cursor:pointer;width:100%;"></select>
        <select class="font-selector" data-slot="4" style="background:#1e293b;color:#f8fafc;border:1px solid #475569;border-radius:8px;padding:8px 10px;font-size:13px;cursor:pointer;width:100%;"></select>
      </div>'''

content = content.replace(old_font_selectors_extra, '')

# Quitar un bloque de inputs que ya no son necesarios (los que estaban duplicados)
# Los de font1 y font2 originales se mantienen, este bloque extra lo quitamos
old_extra_weight_inputs = '''<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-bottom:12px;">
        <label style="display:flex;flex-direction:column;gap:4px;font-size:12px;color:#a855f7;font-weight:700;">Tamaño Fuente (px)</label>
        <input type="number" id="font1-weight-input" min="100" max="900" value="400" style="width:100%;background:#0f172a;color:#f8fafc;border:1px solid #475569;border-radius:6px;padding:6px 10px;font-size:13px;text-align:center;">
        <label style="display:flex;flex-direction:column;gap:4px;font-size:12px;color:#a855f7;font-weight:700;">Interlineado</label>
        <input type="number" id="font2-weight-input" min="100" max="900" value="400" style="width:100%;background:#0f172a;color:#f8fafc;border:1px solid #475569;border-radius:6px;padding:6px 10px;font-size:13px;text-align:center;">
      </div>'''

# Reemplazar con solo los de Font1 (ya estaban arriba, este es un duplicado)
content = content.replace(old_extra_weight_inputs, '<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-bottom:12px;"><label style="display:flex;flex-direction:column;gap:4px;font-size:12px;color:#a855f7;font-weight:700;">Tamaño Fuente (px)</label><input type="number" id="font1-weight-input" min="100" max="900" value="400" style="width:100%;background:#0f172a;color:#f8fafc;border:1px solid #475569;border-radius:6px;padding:6px 10px;font-size:13px;text-align:center;"><label style="display:flex;flex-direction:column;gap:4px;font-size:12px;color:#a855f7;font-weight:700;">Interlineado</label><input type="number" id="font2-weight-input" min="100" max="900" value="400" style="width:100%;background:#0f172a;color:#f8fafc;border:1px solid #475569;border-radius:6px;padding:6px 10px;font-size:13px;text-align:center;"></div>')

# Quitar grid de 4 tarjetas y dejar solo 2 (Amazing GRACE y Viral IMPACT)
old_kelsie_cards_4 = '''<div id="kelsie-font-cards" style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;width:100%;margin-top:8px;">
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

old_kelsie_cards_2 = '''<div id="kelsie-font-cards" style="display:grid;grid-template-columns:repeat(2,1fr);gap:10px;width:100%;margin-top:8px;">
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

content = content.replace(old_kelsie_cards_4, old_kelsie_cards_2)

# ============================================================
# 2. AÑADIR Barras de estilo individuales para Título 1 y Título 2
# ============================================================
# Insertar justo después de cerrar el grid kelsie-font-cards (</div> que lo cierra)
# El pattern: después de </div> que cierra kelsie-font-cards y antes del margen bottom

# Buscar pattern: el último <div> que cierra el panel antes de los labels de guardar
# Pattern específico: el closing div de kelsie-font-cards seguido de espacio/márgenes

old_after_kelsie = '''        </div>
      </div>

      <div style="margin-bottom:14px;">'''

new_after_kelsie = '''        </div>
      </div>

      <!-- Barra de estilo Título 1 (Amazing) -->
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

content = content.replace(old_after_kelsie, new_after_kelsie)

print(f"Archivo modificado tamaño: {len(content)} bytes")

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