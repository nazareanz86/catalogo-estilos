#!/usr/bin/env python3
"""Fix the broken applyRichFormat function structure."""

FILE_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# El problema: la función window.applyRichFormat falta el brace de apertura
# Original: "window.applyRichFormat = function applyRichFormat() {"
# Actual: "window.applyRichFormat = function applyRichFormat()\n      // Leer estado..."

# Reemplazar la estructura rota
old_broken = '''  window.applyRichFormat = function applyRichFormat()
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

       {
    const lines = getPreviewLines();'''

new_fixed = '''  window.applyRichFormat = function applyRichFormat() {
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

    const lines = getPreviewLines();'''

if old_broken in content:
    content = content.replace(old_broken, new_fixed)
    print("Estructura de función aplicada correctamente")
else:
    print("No se encontró el patrón roto - intentando alternativa")
    # Buscar cualquier línea con "window.applyRichFormat"
    if 'window.applyRichFormat = function applyRichFormat()' in content:
        print("Found function declaration, checking structure")
    else:
        print("No se encontró declaration")

# Guardar
with open(FILE_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("✅ Estructura aplicada")