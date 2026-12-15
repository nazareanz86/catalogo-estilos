#!/usr/bin/env python3
"""
Reorganiza catalogo.html:
1. Crea grid 2-columnas arriba: #scanner-ref (izq) + #font-combo-panel (der) antes de #sec-subtitulos
2. Limpia #scanner-ref: elimina el bloque duplicado "Paso 4 · Copiar Prompt Listo" de su columna central
3. Mueve #font-combo-panel fuera de #sec-subtitulos al grid superior derecho
4. Verifica divs balanceados y scripts válidos
"""
import re

FILE = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE, "r", encoding="utf-8") as f:
    content = f.read()

# ============================================================
# 1. LIMPIAR #scanner-ref: remover bloque duplicado "Paso 4" interno
# ============================================================
# El bloque a eliminar está entre:
# <div style="margin-top:14px;border-top:1px solid #374151;padding-top:14px;"> ... </div> (líneas ~65-79)
# que contiene Guion/Copy, Vista previa, Paso 4 con btn-copy-chat/btn-copy-term
# Los botones buenos están al final del scanner (líneas ~82-85)

scanner_start = content.find('<section id="scanner-ref"')
scanner_end = content.find('</section>', scanner_start) + len('</section>')
scanner_html = content[scanner_start:scanner_end]

# Buscar y remover el bloque duplicado interno
# Patrón: desde <div style="margin-top:14px;border-top:1px solid #374151;padding-top:14px;">
# hasta el </div> que cierra ese bloque (antes de </label> del opt-alpha)
dup_start = scanner_html.find('<div style="margin-top:14px;border-top:1px solid #374151;padding-top:14px;">')
if dup_start == -1:
    # Intento alternativo
    dup_start = scanner_html.find('margin-top:14px;border-top:1px solid #374151;padding-top:14px')

if dup_start != -1:
    # Encontrar el </div> que cierra ese bloque (buscar hacia adelante)
    # El bloque termina antes de </label> que cierra opt-alpha
    label_end = scanner_html.find('</label>', dup_start)
    if label_end != -1:
        # Buscar el </div> que corresponde al inicio del bloque duplicado
        # Contar divs
        sub = scanner_html[dup_start:label_end]
        div_count = sub.count('<div')
        close_count = sub.count('</div>')
        # El bloque duplicado tiene 4 <div y 4 </div> (el contenedor + 3 internos)
        # Buscar la posición del 4to </div>
        pos = dup_start
        for i in range(4):
            pos = scanner_html.find('</div>', pos) + 6
        dup_end = pos
        # Remover el bloque
        scanner_html = scanner_html[:dup_start] + scanner_html[dup_end:]
        print(f"✓ Bloque duplicado 'Paso 4' removido de #scanner-ref (pos {dup_start}-{dup_end})")
    else:
        print("⚠ No se encontró cierre de label para bloque duplicado")
else:
    print("⚠ No se encontró inicio del bloque duplicado en #scanner-ref")

# ============================================================
# 2. EXTRAER #font-combo-panel de #sec-subtitulos
# ============================================================
# Buscar #font-combo-panel dentro de #sec-subtitulos
subtitulos_start = content.find('<section id="sec-subtitulos"')
subtitulos_end = content.find('</section>', subtitulos_start) + len('</section>')
subtitulos_html = content[subtitulos_start:subtitulos_end]

# Encontrar el panel completo
panel_start = subtitulos_html.find('<div id="font-combo-panel"')
if panel_start == -1:
    # Buscar con comillas simples
    panel_start = subtitulos_html.find("<div id='font-combo-panel'")

if panel_start != -1:
    # Encontrar el </div> que cierra este panel (contar divs)
    pos = panel_start
    depth = 0
    panel_end = -1
    while pos < len(subtitulos_html):
        if subtitulos_html.startswith('<div', pos):
            depth += 1
            pos += 4
        elif subtitulos_html.startswith('</div>', pos):
            depth -= 1
            pos += 6
            if depth == 0:
                panel_end = pos
                break
        else:
            pos += 1

    if panel_end != -1:
        font_combo_panel = subtitulos_html[panel_start:panel_end]
        # Remover del subtitulos_html
        subtitulos_html = subtitulos_html[:panel_start] + subtitulos_html[panel_end:]
        print(f"✓ #font-combo-panel extraído de #sec-subtitulos ({len(font_combo_panel)} chars)")
    else:
        print("⚠ No se encontró cierre de #font-combo-panel")
        font_combo_panel = ""
else:
    print("⚠ No se encontró #font-combo-panel en #sec-subtitulos")
    font_combo_panel = ""

# ============================================================
# 3. CONSTRUIR NUEVO GRID SUPERIOR DE 2 COLUMNAS
# ============================================================
top_grid = f'''<!-- GRID SUPERIOR 2 COLUMNAS: Escáner (izq) + Combinador (der) -->
<div id="top-grid" style="display:grid;grid-template-columns:1fr 1fr;gap:20px;align-items:stretch;margin-bottom:42px;">
  <div id="top-grid-left">{scanner_html}</div>
  <div id="top-grid-right">{font_combo_panel}</div>
</div>

'''

# ============================================================
# 4. REEMPLAZAR EN EL CONTENIDO COMPLETO
# ============================================================
# Reemplazar desde inicio de #scanner-ref hasta fin de #sec-subtitulos
# por: top_grid + nuevo #sec-subtitulos (sin font-combo-panel)

# Encontrar dónde empieza #sec-subtitulos en el contenido original
sec_sub_start = content.find('<section id="sec-subtitulos"')
sec_sub_end = content.find('</section>', sec_sub_start) + len('</section>')

# El contenido original tiene: #scanner-ref ... #sec-subtitulos
# Vamos a reemplazar desde scanner_start hasta sec_sub_end
new_middle = top_grid + subtitulos_html

content = content[:scanner_start] + new_middle + content[sec_sub_end:]

print(f"✓ Grid superior insertado, #sec-subtitulos actualizado sin font-combo-panel")

# ============================================================
# 5. VERIFICAR ESTRUCTURA: #prompt-modal como hijo directo de body
# ============================================================
# Buscar #prompt-modal
modal_pos = content.find('<div id="prompt-modal"')
if modal_pos != -1:
    # Verificar que está fuera de cualquier section/div con z-index/transform
    # Buscar el </body> anterior
    body_end = content.find('</body>')
    if modal_pos < body_end:
        # Verificar que no está dentro de una section
        preceding = content[:modal_pos]
        open_sections = preceding.count('<section')
        close_sections = preceding.count('</section>')
        if open_sections == close_sections:
            print("✓ #prompt-modal es hijo directo de <body> (sections balanceadas)")
        else:
            print(f"⚠ #prompt-modal puede estar dentro de una section (open={open_sections}, close={close_sections})")
    else:
        print("⚠ #prompt-modal después de </body>")

# ============================================================
# 6. VERIFICAR DIVS BALANCEADOS EN TODO EL ARCHIVO
# ============================================================
def count_tags(html, tag):
    # Contar etiquetas de apertura y cierre (simplificado)
    open_count = len(re.findall(f'<{tag}[\\s>]', html))
    close_count = len(re.findall(f'</{tag}>', html))
    return open_count, close_count

for tag in ['div', 'section', 'script']:
    o, c = count_tags(content, tag)
    status = "✓" if o == c else "✗"
    print(f"  {status} <{tag}>: {o} abiertas, {c} cerradas {'BALANCEADO' if o==c else f'DESBALANCEADO ({o-c})'}")

# ============================================================
# 7. EXTRAER Y VALIDAR TODOS LOS BLOQUES <script>
# ============================================================
scripts = re.findall(r'<script>(.*?)</script>', content, re.DOTALL)
print(f"\n📋 Encontrados {len(scripts)} bloques <script>:")

valid_scripts = 0
for i, script in enumerate(scripts, 1):
    # Guardar temporalmente y validar con node --check
    import tempfile, subprocess
    with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False, encoding='utf-8') as tf:
        tf.write(script)
        tf.flush()
        result = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  Script {i}: ✓ VÁLIDO ({len(script)} chars)")
            valid_scripts += 1
        else:
            print(f"  Script {i}: ✗ ERROR - {result.stderr.strip()[:100]}")
        import os
        os.unlink(tf.name)

print(f"\n✅ Scripts válidos: {valid_scripts}/{len(scripts)}")

# ============================================================
# 8. GUARDAR
# ============================================================
with open(FILE, "w", encoding="utf-8") as f:
    f.write(content)

print(f"\n💾 Archivo guardado: {FILE}")
print("🔄 Sincronizando copias...")