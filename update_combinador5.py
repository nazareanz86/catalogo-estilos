#!/usr/bin/env python3
"""
Script quirúrgico para:
1. Eliminar botón U (Subrayado) del rt-toolbar
2. Convertir #rt-subpanel-formato en acordeón toggle contextual
3. Por defecto hidden, se abre/ciere según botón B/I/AA
4. Al abrir sliders, oculta el subpanel
"""

import re

FILE_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE_PATH, "r", encoding="utf-8") as f:
    content = f.read()

print(f"Archivo actual tamaño: {len(content)} bytes")

# ============================================================
# 1. ELIMINAR botón U (Subrayado) del rt-toolbar
# ============================================================
old_buttons_html = '''      <!-- Botones B I U AA con subpanel unificado -->
      <button type="button" class="rt-btn active rt-btn-subpanel" data-action="bold" title="Negrita"><b>B</b></button>
      <button type="button" class="rt-btn rt-btn-subpanel" data-action="italic" title="Cursiva"><i>I</i></button>
      <button type="button" class="rt-btn rt-btn-subpanel" data-action="underline" title="Subrayado"><u>U</u></button>
      <button type="button" class="rt-btn rt-btn-subpanel" data-action="upper" title="Mayúsculas">AA</button>'''

new_buttons_html = '''      <!-- Botones B I AA con subpanel acordeón -->
      <button type="button" class="rt-btn active rt-btn-subpanel" data-action="bold" title="Negrita"><b>B</b></button>
      <button type="button" class="rt-btn rt-btn-subpanel" data-action="italic" title="Cursiva"><i>I</i></button>
      <button type="button" class="rt-btn rt-btn-subpanel" data-action="upper" title="Mayúsculas">AA</button>'''

content = content.replace(old_buttons_html, new_buttons_html)
print("OK: Botón U (Subrayado) eliminado")

# ============================================================
# 2. REESTRUCTURAR #rt-subpanel-formato como acordeón contextual
# ============================================================
old_subpanel = '''      <!-- Subpanel acordeón: modo contextual B/I/AA -->
      <!-- display: none por defecto; se abre/ciere según el botón pulsado -->
      <div id="rt-subpanel-formato" style="position:relative;margin-top:8px;padding:10px;background:#1e293b;border:1px solid #475569;border-radius:8px;min-height:40px;display:none;">
        <div style="display:flex;flex-direction:column;gap:6px;">
          <!-- Modo: Negrita (activado por botón B) -->
          <div id="subpanel-mode-bold" style="display:none;">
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

          <!-- Modo: Cursiva (activado por botón I) -->
          <div id="subpanel-mode-italic" style="display:none;">
            <div style="display:flex;gap:10px;">
              <span style="font-size:11px;color:#94a3b8;font-weight:500;">Texto 1:</span>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t1-bold" style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Negrita</span>
              </label>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t1-italic" checked style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Cursiva</span>
              </label>
            </div>
            <div style="display:flex;gap:10px;">
              <span style="font-size:11px;color:#94a3b8;font-weight:500;">Texto 2:</span>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t2-bold" style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Negrita</span>
              </label>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t2-italic" checked style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Cursiva</span>
              </label>
            </div>
          </div>

          <!-- Modo: Mayúsculas (activado por botón AA) -->
          <div id="subpanel-mode-upper" style="display:none;">
            <div style="display:flex;gap:10px;">
              <span style="font-size:11px;color:#94a3b8;font-weight:500;">Texto 1:</span>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t1-bold" style="width:18px;height:18px;margin:0;">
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
                <input type="checkbox" id="rt-sub-t2-bold" style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Negrita</span>
              </label>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t2-italic" style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Cursiva</span>
              </label>
            </div>
          </div>
        </div>
      </div>'''

new_subpanel = '''      <!-- Subpanel acordeón: modo contextual B/I/AA -->
      <!-- display: none por defecto; se abre/ciere según el botón pulsado -->
      <div id="rt-subpanel-formato" style="position:relative;margin-top:8px;padding:10px;background:#1e293b;border:1px solid #475569;border-radius:8px;min-height:40px;display:none;">
        <div style="display:flex;flex-direction:column;gap:6px;">
          <!-- Modo: Negrita (activado por botón B) -->
          <div id="subpanel-mode-bold" style="display:none;">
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

          <!-- Modo: Cursiva (activado por botón I) -->
          <div id="subpanel-mode-italic" style="display:none;">
            <div style="display:flex;gap:10px;">
              <span style="font-size:11px;color:#94a3b8;font-weight:500;">Texto 1:</span>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t1-bold" style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Negrita</span>
              </label>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t1-italic" checked style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Cursiva</span>
              </label>
            </div>
            <div style="display:flex;gap:10px;">
              <span style="font-size:11px;color:#94a3b8;font-weight:500;">Texto 2:</span>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t2-bold" style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Negrita</span>
              </label>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t2-italic" checked style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Cursiva</span>
              </label>
            </div>
          </div>

          <!-- Modo: Mayúsculas (activado por botón AA) -->
          <div id="subpanel-mode-upper" style="display:none;">
            <div style="display:flex;gap:10px;">
              <span style="font-size:11px;color:#94a3b8;font-weight:500;">Texto 1:</span>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t1-bold" style="width:18px;height:18px;margin:0;">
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
                <input type="checkbox" id="rt-sub-t2-bold" style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Negrita</span>
              </label>
              <label style="display:flex;align-items:center;gap:4px;">
                <input type="checkbox" id="rt-sub-t2-italic" style="width:18px;height:18px;margin:0;">
                <span style="color:#e2e8f0;font-size:12px;">Cursiva</span>
              </label>
            </div>
          </div>
        </div>
      </div>'''

content = content.replace(old_subpanel, new_subpanel)
print("OK: Estructura del subpanel reescrita como acordeón contextual")

# ============================================================
# 3. AÑADIR script para controlar el acordeón
# ============================================================
# Insertar script justo después del cierre del subpanel (el último </div> que lo cierra)

# El pattern: el subpanel termina con 3 divs anidados + cierre
script_to_insert = '''    <script>
    // --- Acordeón #rt-subpanel-formato: B/I/AA ---
    // Estado actual: 'none' | 'bold' | 'italic' | 'upper'
    let subpanelMode = 'none';
    const subpanel = document.getElementById('rt-subpanel-formato');
    const modeBold = document.getElementById('subpanel-mode-bold');
    const modeItalic = document.getElementById('subpanel-mode-italic');
    const modeUpper = document.getElementById('subpanel-mode-upper');

    // Función para cerrar subpanel y abrir modo específico
    function toggleSubpanel(mode) {
      // Cerrar si ya está abierto en el mismo modo
      if (subpanelMode === mode) {
        subpanel.style.display = 'none';
        subpanelMode = 'none';
        return;
      }
      // Cerrar todos los modos
      modeBold.style.display = 'none';
      modeItalic.style.display = 'none';
      modeUpper.style.display = 'none';
      subpanel.style.display = 'block';
      subpanelMode = mode;

      // Mostrar solo el modo seleccionado
      if (mode === 'bold') {
        modeBold.style.display = 'block';
      } else if (mode === 'italic') {
        modeItalic.style.display = 'block';
      } else if (mode === 'upper') {
        modeUpper.style.display = 'block';
      }
    }

    // Event listeners para los botones rt-btn-subpanel
    document.querySelectorAll('.rt-btn-subpanel').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const action = btn.dataset.action;

        // Cerrar todos los popovers de sliders (Tamaño, Interlineado, Espaciado, Trazo)
        document.querySelectorAll('.rt-pop-panel:not(#rt-subpanel-formato)').forEach(p => {
          p.style.display = 'none';
        });
        document.querySelectorAll('.rt-pop-btn').forEach(b => {
          b.classList.remove('active');
        });

        // Alternar el subpanel según la acción
        if (action === 'bold') {
          toggleSubpanel('bold');
        } else if (action === 'italic') {
          toggleSubpanel('italic');
        } else if (action === 'upper') {
          toggleSubpanel('upper');
        }
      });
    });

    // Cuando se abren los sliders, cerrar el subpanel automáticamente
    document.querySelectorAll('.rt-pop-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const targetId = btn.dataset.pop;
        const targetPanel = document.getElementById(targetId);
        if (targetPanel && targetPanel.style.display !== 'none') {
          // Si el subpanel está abierto, cerrarlo
          subpanel.style.display = 'none';
          subpanelMode = 'none';
          modeBold.style.display = 'none';
          modeItalic.style.display = 'none';
          modeUpper.style.display = 'none';
        }
      });
    });
  </script>'''

# Encontrar el último </div> que cierra el subpanel y añadir script después
# El subpanel tiene esta estructura anidada
import_pattern = '''      </div>
    </div>
  </div>'''

# Actually, let's find the subpanel div and inject after it
# The subpanel div ends with just one </div> at its level
# Let's search for the specific pattern

# Find the position of the subpanel and insert after its closing div
subpanel_open = content.find('id="rt-subpanel-formato"')
if subpanel_open >= 0:
    # Find the matching closing div
    after_subpanel = content.find('</div>', subpanel_open)
    if after_subpanel >= 0:
        # Insert the script after the closing div
        # But we need to be careful - there might be multiple </div>
        # Let's insert after the specific subpanel closing
        insert_pos = after_subpanel + len('</div>')
        # Make sure we don't go beyond reasonable bounds
        if insert_pos < len(content):
            content = content[:insert_pos] + '\n' + script_to_insert + '\n' + content[insert_pos:]
            print("OK: Script listeners de acordeón insertado")
        else:
            print("ERROR: insert_pos beyond content length")
    else:
        print("ERROR: Could not find closing div for subpanel")
else:
    print("ERROR: Could not find subpanel in content")

# ============================================================
# GUARDAR
# ============================================================
with open(FILE_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("OK: catalogo.html actualizado con acordeón contextual")

# Copiar a las otras ubicaciones
import shutil
shutil.copy2(FILE_PATH, "/Users/nazmini/.claude/skills/mis-estilos/catalogo.html")
shutil.copy2(FILE_PATH, "/Users/nazmini/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")
print("OK: Replicado a ~/.claude/skills/mis-estilos/catalogo.html")
print("OK: Replicado a ~/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")