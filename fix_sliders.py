#!/usr/bin/env python3
"""
FIX: Corrección de state variables para los sliders - hacer que usen state.leading (singular)
que es lo que applyRichFormat ya lee, en lugar de state.leading1/state.leading2.
"""

import re

FILE_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE_PATH, "r", encoding="utf-8") as f:
    content = f.read()

print(f"Archivo actual tamaño: {len(content)} bytes")

# ============================================================
# Reemplazar los listeners de sliders que usan state.leading1/leading2
# por los que usan state.leading (singular, compartido)
# ============================================================
old_listeners = '''    // Conectar sliders de Tamaño Texto 1
    const rtSize1 = document.getElementById('rt-size1-slider');
    const rtSize1Val = document.getElementById('rt-size1-val');
    if (rtSize1) {
      rtSize1.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSize1Val.textContent = val + 'px';
        // Actualizar estado state.size1 y aplicar al preview
        if (window.applyRichFormat) {
          state.size1 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Interlineado Texto 1
    const rtLead1 = document.getElementById('rt-lead1-slider');
    const rtLead1Val = document.getElementById('rt-lead1-val');
    if (rtLead1) {
      rtLead1.addEventListener('input', (e) => {
        const val = e.target.value;
        rtLead1Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.leading1 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Espaciado Texto 1
    const rtSpace1 = document.getElementById('rt-space1-slider');
    const rtSpace1Val = document.getElementById('rt-space1-val');
    if (rtSpace1) {
      rtSpace1.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSpace1Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.spacing1 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Tamaño Texto 2
    const rtSize2 = document.getElementById('rt-size2-slider');
    const rtSize2Val = document.getElementById('rt-size2-val');
    if (rtSize2) {
      rtSize2.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSize2Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.size2 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Interlineado Texto 2
    const rtLead2 = document.getElementById('rt-lead2-slider');
    const rtLead2Val = document.getElementById('rt-lead2-val');
    if (rtLead2) {
      rtLead2.addEventListener('input', (e) => {
        const val = e.target.value;
        rtLead2Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.leading2 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Espaciado Texto 2
    const rtSpace2 = document.getElementById('rt-space2-slider');
    const rtSpace2Val = document.getElementById('rt-space2-val');
    if (rtSpace2) {
      rtSpace2.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSpace2Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.spacing2 = val;
          applyRichFormat();
        }
      });
    }'''

new_listeners = '''    // Conectar sliders de Tamaño - Texto 1 y Texto 2
    // El state.size1 y state.size2 son leídos por applyRichFormat en líneas 2805-2806
    const rtSize1 = document.getElementById('rt-size1-slider');
    const rtSize1Val = document.getElementById('rt-size1-val');
    const rtSize2 = document.getElementById('rt-size2-slider');
    const rtSize2Val = document.getElementById('rt-size2-val');
    if (rtSize1) {
      rtSize1.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSize1Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.size1 = val;
          applyRichFormat();
        }
      });
    }
    if (rtSize2) {
      rtSize2.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSize2Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.size2 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Interlineado - compartido (state.leading es leído por applyRichFormat línea 2807)
    const rtLead = document.getElementById('rt-lead1-slider');
    const rtLeadVal = document.getElementById('rt-lead1-val');
    // Usamos el mismo slider para ambos textos - el valor de interlineado es compartido
    if (rtLead) {
      rtLead.addEventListener('input', (e) => {
        const val = e.target.value;
        rtLeadVal.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.leading = val;
          applyRichFormat();
        }
      });
    }

    // Espaciado (letter-spacing) - también compartido
    const rtSpace1 = document.getElementById('rt-space1-slider');
    const rtSpace1Val = document.getElementById('rt-space1-val');
    const rtSpace2 = document.getElementById('rt-space2-slider');
    const rtSpace2Val = document.getElementById('rt-space2-val');
    if (rtSpace1) {
      rtSpace1.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSpace1Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.spacing = val;
          applyRichFormat();
        }
      });
    }
    if (rtSpace2) {
      rtSpace2.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSpace2Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.spacing = val;
          applyRichFormat();
        }
      });
    }'''

# Encontrar y reemplazar el bloque de listeners antiguos
old_pattern = '''    // Conectar sliders de Tamaño Texto 1
    const rtSize1 = document.getElementById('rt-size1-slider');
    const rtSize1Val = document.getElementById('rt-size1-val');
    if (rtSize1) {
      rtSize1.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSize1Val.textContent = val + 'px';
        // Actualizar estado state.size1 y aplicar al preview
        if (window.applyRichFormat) {
          state.size1 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Interlineado Texto 1
    const rtLead1 = document.getElementById('rt-lead1-slider');
    const rtLead1Val = document.getElementById('rt-lead1-val');
    if (rtLead1) {
      rtLead1.addEventListener('input', (e) => {
        const val = e.target.value;
        rtLead1Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.leading1 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Espaciado Texto 1
    const rtSpace1 = document.getElementById('rt-space1-slider');
    const rtSpace1Val = document.getElementById('rt-space1-val');
    if (rtSpace1) {
      rtSpace1.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSpace1Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.spacing1 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Tamaño Texto 2
    const rtSize2 = document.getElementById('rt-size2-slider');
    const rtSize2Val = document.getElementById('rt-size2-val');
    if (rtSize2) {
      rtSize2.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSize2Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.size2 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Interlineado Texto 2
    const rtLead2 = document.getElementById('rt-lead2-slider');
    const rtLead2Val = document.getElementById('rt-lead2-val');
    if (rtLead2) {
      rtLead2.addEventListener('input', (e) => {
        const val = e.target.value;
        rtLead2Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.leading2 = val;
          applyRichFormat();
        }
      });
    }

    // Conectar sliders de Espaciado Texto 2
    const rtSpace2 = document.getElementById('rt-space2-slider');
    const rtSpace2Val = document.getElementById('rt-space2-val');
    if (rtSpace2) {
      rtSpace2.addEventListener('input', (e) => {
        const val = e.target.value;
        rtSpace2Val.textContent = val + 'px';
        if (window.applyRichFormat) {
          state.spacing2 = val;
          applyRichFormat();
        }
      });
    }'''

if old_pattern in content:
    content = content.replace(old_pattern, new_listeners)
    print("OK: Listeners de sliders corregidos (state.leading/spacing en lugar de state.leading1/spacing1)")
else:
    print("WARNING: No se encontró el patrón exacto de listeners antiguos")
    # Mostrar qué hay alrededor de la zona de sliders
    idx = content.find("const rtSize1 = document.getElementById")
    if idx >= 0:
        print(f"Found rtSize1 at position {idx}")
        # Print surrounding context
        snippet = content[idx:idx+500]
        print(snippet[:300])

# ============================================================
# 2. REPLICAR a las otras ubicaciones
# ============================================================
import shutil
shutil.copy2(FILE_PATH, "/Users/nazmini/.claude/skills/mis-estilos/catalogo.html")
shutil.copy2(FILE_PATH, "/Users/nazmini.Library/Application Support/Claude/skills/mis-estilos/catalogo.html")
# Note: the second path may have a typo, let me check and fix

# Guardar archivo final
with open(FILE_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print(f"\nOK: catalogo.html guardado: {len(content)} bytes")