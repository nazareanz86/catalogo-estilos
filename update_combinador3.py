#!/usr/bin/env python3
"""
Script quirúrgico para reemplazar los botones B I U AA con subpanel unificado.
"""

FILE_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# Reemplazar los botones B I U AA por la versión con subpanel unificado
old_buttons = '''      <button type="button" class="rt-btn active" data-fmt="bold" title="Negrita"><b>B</b></button>
      <button type="button" class="rt-btn" data-fmt="italic" title="Cursiva"><i>I</i></button>
      <button type="button" class="rt-btn" data-fmt="underline" title="Subrayado"><u>U</u></button>
      <button type="button" class="rt-btn" data-fmt="upper" title="Mayúsculas">AA</button>'''

new_buttons = '''      <!-- Botones B I U AA con subpanel unificado -->
      <button type="button" class="rt-btn active rt-btn-subpanel" data-action="bold" title="Negrita"><b>B</b></button>
      <button type="button" class="rt-btn rt-btn-subpanel" data-action="italic" title="Cursiva"><i>I</i></button>
      <button type="button" class="rt-btn rt-btn-subpanel" data-action="underline" title="Subrayado"><u>U</u></button>
      <button type="button" class="rt-btn rt-btn-subpanel" data-action="upper" title="Mayúsculas">AA</button>
      <span class="rt-subpanel-indicator" style="position:absolute;right:8px;top:50%;transform:translateY(-50%);width:12px;height:12px;background:#2563eb;border-radius:50%;display:none;"></span>'''

content = content.replace(old_buttons, new_buttons)

# Añadir el subpanel HTML después del cierre del bar de botones (antes del primer div.pop-panel)
# El subpanel debe ir después del último botón data-fmt y antes del botón Tamaño
old_after_buttons = '''<button type="button" class="rt-btn rt-pop-btn" data-pop="pop-sz" title="Tamaños Texto 1 y 2">🔠 Tamaño</button>'''

new_after_buttons = '''<!-- Subpanel unificado de formato: abre/oculta con los interruptores Texto 1 y Texto 2 -->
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
      </div>

      <button type="button" class="rt-btn rt-pop-btn" data-pop="pop-sz" title="Tamaños Texto 1 y 2">🔠 Tamaño</button>'''

content = content.replace(old_after_buttons, new_after_buttons)

# Guardar
with open(FILE_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("✅ catalogo.html actualizado con subpanel unificado")

# Copiar a las otras ubicaciones
import shutil
shutil.copy2(FILE_PATH, "/Users/nazmini/.claude/skills/mis-estilos/catalogo.html")
shutil.copy2(FILE_PATH, "/Users/nazmini/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")
print("✅ Replicado a ~/.claude/skills/mis-estilos/catalogo.html")
print("✅ Replicado a ~/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")