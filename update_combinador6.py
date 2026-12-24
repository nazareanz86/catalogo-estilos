#!/usr/bin/env python3
"""
Script quirúrgico para añadir listeners de interactividad después del buildToolbar
y corregir el desbalance de corchetes/barras del script anterior.
"""

import re

FILE_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE_PATH, "r", encoding="utf-8") as f:
    content = f.read()

print(f"Archivo actual tamaño: {len(content)} bytes")

# ============================================================
# 1. REEMPLAZAR SCRIPT INCOMPLETO DEL buildToolbar con uno completo
# El script actual termina en la línea 2995 con }); y luego hay contenido HTML después
# Vamos a encontrar el </script> que corresponde al buildToolbar y reemplazarlo
# ============================================================
# El buildToolbar tiene su </script> después de los listeners que ya añadimos
# Pero el script está roto - falta el cierre de function y balances

# Encontrar la posición del primer </script> después de línea 2995
# Que corresponde al script del buildToolbar
script_tag_start = content.find('<script', 2883)
# Encontrar todos los </script> después de ahí
script_ends = []
pos = 0
while True:
    idx = content.find('</script>', pos)
    if idx < 0:
        break
    script_ends.append(idx)
    pos = idx + 1

print(f"Found {len(script_ends)} </script> tags after offset 2883")

# El primer </script> después de 2995 debería ser el del buildToolbar
# Pero el contenido entre 2995 y ese </script> está roto
# Vamos a reemplazar desde la línea 2995 (el }); actual) hasta el </script>

# Encontrar el </script> que está después de la posición actual del contenido roto
# El script roto empieza alrededor de la línea 2956 (el }) y termina en el </script>

# Vamos a cortar desde el primer } después de los listeners y añadir el script completo
# El script actual termina con: });
# Y luego hay más contenido HTML (las casillas Texto 1/Texto 2)

# Buscar el primer </script> después de la línea 2995
first_script_end = None
for se in script_ends:
    # Línea 2995 es aproximadamente el final del script buildToolbar
    # Queremos reemplazar desde después del "});" hasta este </script>
    if se > 3000:  # después de la línea ~2995
        first_script_end = se
        break

if first_script_end:
    # El contenido roto está desde el "});" hasta el first_script_end
    # Vamos a reemplazar todo ese bloque con un script completo y balanceado

    # Primero, encontrar qué hay justo antes del bloque a reemplazar
    # El "});" está en algún lugar antes de first_script_end
    # Vamos a buscar el pattern del final del script roto
    before_block = content.rfind('});', 0, first_script_end - 3000)  # buscar hacia atrás

    if before_block >= 0:
        # Reemplazar desde before_block + 2 hasta first_script_end
        old_block = content[before_block + 2:first_script_end]

        # Script completo y balanceado para reemplazar
        new_script = '''    <script>
    // --- Interactividad rt-toolbar: sliders actualizan preview en tiempo real ---
    // Conectar sliders de Tamaño Texto 1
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
    }

    // Cuando se hace clic en cualquiera de los 4 sliders (Tamaño, Interlineado, Espaciado, Trazo),
    // cerrar automáticamente el subpanel #rt-subpanel-formato
    document.querySelectorAll('.rt-toolbar input[type="range"]').forEach(slider => {
      slider.addEventListener('input', () => {
        const subpanel = document.getElementById('rt-subpanel-formato');
        if (subpanel) {
          subpanel.style.display = 'none';
        }
      });
    });

    // Click en botón B: alterna subpanel a modo bold (si ya está abierto en bold, lo cierra)
    const btnBold = document.querySelector('.rt-btn-subpanel[data-action="bold"]');
    if (btnBold) {
      btnBold.addEventListener('click', (e) => {
        e.stopPropagation();
        const subpanel = document.getElementById('rt-subpanel-formato');
        const modeBold = document.getElementById('subpanel-mode-bold');
        if (subpanel.style.display !== 'none' && modeBold.style.display === 'block') {
          // Ya estaba en modo bold, cerrarlo
          subpanel.style.display = 'none';
        } else {
          // Cerrar todos y abrir modo bold
          document.getElementById('subpanel-mode-bold').style.display = 'block';
          document.getElementById('subpanel-mode-italic').style.display = 'none';
          document.getElementById('subpanel-mode-upper').style.display = 'none';
          subpanel.style.display = 'block';
        }
      });
    }

    // Click en botón I: alterna subpanel a modo italic
    const btnItalic = document.querySelector('.rt-btn-subpanel[data-action="italic"]');
    if (btnItalic) {
      btnItalic.addEventListener('click', (e) => {
        e.stopPropagation();
        const subpanel = document.getElementById('rt-subpanel-formato');
        const modeItalic = document.getElementById('subpanel-mode-italic');
        if (subpanel.style.display !== 'none' && modeItalic.style.display === 'block') {
          subpanel.style.display = 'none';
        } else {
          document.getElementById('subpanel-mode-bold').style.display = 'none';
          document.getElementById('subpanel-mode-italic').style.display = 'block';
          document.getElementById('subpanel-mode-upper').style.display = 'none';
          subpanel.style.display = 'block';
        }
      });
    }

    // Click en botón AA: alterna subpanel a modo upper
    const btnUpper = document.querySelector('.rt-btn-subpanel[data-action="upper"]');
    if (btnUpper) {
      btnUpper.addEventListener('click', (e) => {
        e.stopPropagation();
        const subpanel = document.getElementById('rt-subpanel-formato');
        const modeUpper = document.getElementById('subpanel-mode-upper');
        if (subpanel.style.display !== 'none' && modeUpper.style.display === 'block') {
          subpanel.style.display = 'none';
        } else {
          document.getElementById('subpanel-mode-bold').style.display = 'none';
          document.getElementById('subpanel-mode-italic').style.display = 'none';
          document.getElementById('subpanel-mode-upper').style.display = 'block';
          subpanel.style.display = 'block';
        }
      });
    }
  </script>'''

        content = content[:before_block + 2] + new_script + content[first_script_end:]
        print("OK: Script roto reemplazado con script balanceado completo")
    else:
        print("WARNING: No se encontró el bloque anterior para reemplazar")
else:
    print("WARNING: No se encontró </script> para reemplazar")

# ============================================================
# 2. VERIFICAR que los scripts ahora sean válidos
# ============================================================
print("\n--- Verificando sintaxis de scripts ---")

# Extraer todo el contenido <script> y verificar
scripts = re.findall(r'<script[^>]*>(.*?)</script>', content, re.DOTALL)
valid = True
for i, s in enumerate(scripts):
    # Quitar comentarios para el check
    s_clean = re.sub(r'//.*\n|\/\*.*?\*\/', '', s, flags=re.DOTALL)
    # Buscar function declarations sin llave de apertura
    func_decls = re.findall(r'function\s+(\w+)\s*\(([^)]*)\)', s_clean)
    for fname, fparams in func_decls:
        if not re.search(r'function\s+' + fname+r'\s*\{', s_clean):
            print(f"WARNING: Script {i} function {fname} declaration sin llave apertura")
            valid = False

    # Contar braces (solo los de la función principal, no strings ni comments)
    # Remover strings first
    s_no_strings = re.sub(r'["\']([^"\']*)["\']', '', s_clean)
    open_braces = s_no_strings.count('{')
    close_braces = s_no_strings.count('}')
    if open_braces != close_braces:
        print(f"WARNING: Script {i} tiene desbalance de llaves: open={open_braces}, close={close_braces}")
        valid = False

if valid:
    print("OK: Todos los scripts tienen sintaxis balanceada (function declarations y braces)")
else:
    print("WARNING: Algunos scripts tienen problemas de sintaxis - revisar arriba")

# ============================================================
# 3. REPLICAR a las otras ubicaciones
# ============================================================
import shutil
shutil.copy2(FILE_PATH, "/Users/nazmini/.claude/skills/mis-estilos/catalogo.html")
shutil.copy2(FILE_PATH, "/Users/nazmini/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")
print("OK: Replicado a ~/.claude/skills/mis-estilos/catalogo.html")
print("OK: Replicado a ~/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")

# Guardar archivo final
with open(FILE_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print(f"\nOK: catalogo.html guardado final: {len(content)} bytes")