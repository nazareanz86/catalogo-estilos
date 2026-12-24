#!/usr/bin/env python3
"""
Script quirúrgico para conectar interactividad real:
1. Click en .rt-btn-subpanel → toggle #rt-subpanel-formato
2. Subpanel actualiza estado y aplica formato a Texto 1 y Texto 2
3. Slider de Espaciado actualiza letterSpacing en tiempo real
"""

import re

FILE_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE_PATH, "r", encoding="utf-8") as f:
    content = f.read()

print(f"Archivo actual tamaño: {len(content)} bytes")

# ============================================================
# AÑADIR manejadores de evento para .rt-btn-subpanel
# ============================================================
old_listener_block = '''    const spSlider = bar.querySelector("#rt-space-slider");
    const spVal = bar.querySelector("#rt-space-val");
    if (spSlider) {
      spSlider.addEventListener("input", (e) => {
        e.stopPropagation();
        state.spacing = parseFloat(spSlider.value);
        spVal.textContent = state.spacing + "px";
        applyRichFormat();
      });
    }
    [sz1Slider, sz2Slider, ldSlider, spSlider].forEach(sl => {
      if (sl) sl.addEventListener("change", (e) => { e.stopPropagation(); applyRichFormat(); });
    });'''

new_listener_block = '''    const spSlider = bar.querySelector("#rt-space-slider");
    const spVal = bar.querySelector("#rt-space-val");
    if (spSlider) {
      spSlider.addEventListener("input", (e) => {
        e.stopPropagation();
        state.spacing = parseFloat(spSlider.value);
        spVal.textContent = state.spacing + "px";
        applyRichFormat();
      });
    }
    [sz1Slider, sz2Slider, ldSlider, spSlider].forEach(sl => {
      if (sl) sl.addEventListener("change", (e) => { e.stopPropagation(); applyRichFormat(); });
    });

    // --- NUEVO: Manejadores para los botones rt-btn-subpanel ---
    bar.querySelectorAll(".rt-btn-subpanel").forEach(btn => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        // Cerrar todos los popovers excepto el subpanel (sliders)
        bar.querySelectorAll(".rt-pop-panel:not(#rt-subpanel-formato)").forEach(p => {
          p.style.display = "none";
        });
        bar.querySelectorAll(".rt-pop-btn").forEach(b => {
          b.classList.remove("active");
        });

        const action = btn.dataset.action;
        const isActive = btn.classList.toggle("active");

        // Mostrar u ocultar el subpanel según la acción
        const subpanel = bar.querySelector("#rt-subpanel-formato");
        if (subpanel) {
          // La mantenemos visible mientras haya al menos un botón activo
          subpanel.style.display = "block";
        }

        // Actualizar el indicador del subpanel
        const indicator = bar.querySelector(".rt-subpanel-indicator");
        if (indicator) {
          // Mostrar indicador solo si alguna negrita/cursiva está activa
          const hasBold = bar.querySelector('.rt-btn-subpanel[data-action="bold"]');
          const hasItalic = bar.querySelector('.rt-btn-subpanel[data-action="italic"]');
          if ((hasBold && hasBold.classList.contains("active")) ||
              (hasItalic && hasItalic.classList.contains("active"))) {
            indicator.style.display = "block";
          } else {
            indicator.style.display = "none";
          }
        }

        // Aplicar formato inmediatamente
        applyRichFormat();
      });
    });'''

content = content.replace(old_listener_block, new_listener_block)

print(f"Después de añadir listeners de subpanel: {len(content)} bytes")

# ============================================================
# ACTUALIZAR applyRichFormat para manejar state.subpanel state
# ============================================================
# Buscar la función applyRichFormat y actualizarla para considerar el estado del subpanel

# Leer el contenido y encontrar la función applyRichFormat
# Usaremos un enfoque más seguro con marcadores

# Insertar código al inicio de applyRichFormat para leer el estado del subpanel
subpanel_init_marker = '''    function applyRichFormat() {
      // Leer estado actual del subpanel (negrita/cursiva por texto)'''
subpanel_init_replacement = '''    function applyRichFormat() {
      // Leer estado actual del subpanel (negrita/cursiva por texto)
      const bar = document.querySelector(".rt-toolbar");
      let subActiveT1 = { bold: false, italic: false };
      let subActiveT2 = { bold: false, italic: false };

      if (bar) {
        const t1Bold = bar.querySelector("#rt-sub-t1-bold");
        const t1Italic = bar.querySelector("#rt-sub-t1-italic");
        const t2Bold = bar.querySelector("#rt-sub-t2-bold");
        const t2Italic = bar.querySelector("#rt-sub-t2-italic");
        if (t1Bold) subActiveT1 = { bold: t1Bold.checked, italic: t1Italic.checked };
        if (t2Bold) subActiveT2 = { bold: t2Bold.checked, italic: t2Italic.checked };
      }

      // Resto de la lógica existente:'''

# Encontrar la posición de la función applyRichFormat
apply_func_start = content.find('function applyRichFormat()')
if apply_func_start >= 0:
    # Encontrar el final de "function applyRichFormat() {"
    brace_count = 0
    pos = apply_func_start
    while pos < len(content):
        ch = content[pos]
        if ch == '{':
            brace_count += 1
        elif ch == '}':
            brace_count -= 1
            if brace_count == 0:
                break
        pos += 1

    # Insertar después de "function applyRichFormat() {"
    insert_pos = apply_func_start + len('function applyRichFormat()')
    content = content[:insert_pos] + '\n      // Leer estado actual del subpanel (negrita/cursiva por texto)\n      const bar = document.querySelector(".rt-toolbar");\n      let subActiveT1 = { bold: false, italic: false };\n      let subActiveT2 = { bold: false, italic: false };\n\n      if (bar) {\n        const t1Bold = bar.querySelector("#rt-sub-t1-bold");\n        const t1Italic = bar.querySelector("#rt-sub-t1-italic");\n        const t2Bold = bar.querySelector("#rt-sub-t2-bold");\n        const t2Italic = bar.querySelector("#rt-sub-t2-italic");\n        if (t1Bold) subActiveT1 = { bold: t1Bold.checked, italic: t1Italic.checked };\n        if (t2Bold) subActiveT2 = { bold: t2Bold.checked, italic: t2Italic.checked };\n      }\n\n      ' + content[insert_pos:]

    print(f"Insertado código de estado del subpanel en línea {insert_pos}")
else:
    print("No se encontró function applyRichFormat()")

# ============================================================
# ACTUALIZAR la lógica de aplicación de formato en applyRichFormat
# ============================================================
# Reemplazar la sección que aplica bold/italic a las líneas

# Buscar la línea "lineKeys = [\"1\", \"2\", \"3\", \"4\"]" y el loop siguiente
old_apply_section = '''    lineKeys = ["1", "2", "3", "4"];
      for (const key of lineKeys) {
        const line = document.querySelector(`.rt-preview-line[data-line="${key}"]`);
        if (!line) continue;
        const ls = state.lines ? state.lines[key] : null;
        if (!ls) continue;

        // Aplicar negrita
        if (ls.bold) {
          line.style.fontWeight = "bold";
        } else {
          line.style.fontWeight = "normal";
        }

        // Aplicar cursiva
        if (ls.italic) {
          line.style.fontStyle = "italic";
        } else {
          line.style.fontStyle = "normal";
        }

        // Resto de propiedades...'''

new_apply_section = '''    lineKeys = ["1", "2", "3", "4"];
      for (const key of lineKeys) {
        const line = document.querySelector(`.rt-preview-line[data-line="${key}"]`);
        if (!line) continue;
        const ls = state.lines ? state.lines[key] : null;
        if (!ls) continue;

        // Determinar el estado final: priorizar subpanel, luego state.lines
        let finalBold = true;
        let finalItalic = true;

        // Si hay estado del subpanel activo, usarlo
        if (subActiveT1.bold || subActiveT1.italic) {
          finalBold = subActiveT1.bold;
          finalItalic = subActiveT1.italic;
        } else if (subActiveT2.bold || subActiveT2.italic) {
          finalBold = subActiveT2.bold;
          finalItalic = subActiveT2.italic;
        } else {
          // Fallback a state.lines
          finalBold = ls.bold !== false;
          finalItalic = ls.italic !== false;
        }

        // Aplicar negrita
        if (finalBold) {
          line.style.fontWeight = "bold";
        } else {
          line.style.fontWeight = "normal";
        }

        // Aplicar cursiva
        if (finalItalic) {
          line.style.fontStyle = "italic";
        } else {
          line.style.fontStyle = "normal";
        }

        // Resto de propiedades...'''

if 'lineKeys = ["1", "2", "3", "4"];' in content:
    content = content.replace(old_apply_section, new_apply_section)
    print("Reemplazada sección de lógica de formato")
else:
    print("No se encontró la sección old_apply_section para reemplazar")

# Guardar
with open(FILE_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("✅ catalogo.html actualizado con interactividad completa")

# Copiar a las otras ubicaciones
import shutil
shutil.copy2(FILE_PATH, "/Users/nazmini/.claude/skills/mis-estilos/catalogo.html")
shutil.copy2(FILE_PATH, "/Users/nazmini/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")
print("✅ Replicado a ~/.claude/skills/mis-estilos/catalogo.html")
print("✅ Replicado a ~/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")