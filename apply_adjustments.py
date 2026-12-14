#!/usr/bin/env python3
"""Aplica los 5 ajustes exactos a catalogo.html."""
import re
import sys

PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(PATH, "r", encoding="utf-8") as f:
    html = f.read()

original = html

# ============================================================
# AJUSTE 1: z-index 9999 !important en overlays y font-combo-modal
# ============================================================

# #font-combo-modal (línea 123): z-index:10000 inline -> z-index:9999 !important
html = html.replace(
    'transform:translate(-50%,-50%);z-index:10000;background:#18181b;',
    'transform:translate(-50%,-50%);z-index:9999 !important;background:#18181b;',
)

# #font-modal-overlay (línea 171): z-index:9999 -> z-index:9999 !important
html = html.replace(
    'background:rgba(0,0,0,0.7);z-index:9999;"></div>',
    'background:rgba(0,0,0,0.7);z-index:9999 !important;"></div>',
)

# #prompt-modal CSS (línea ~1305): z-index:9999 -> z-index:9999 !important
html = html.replace(
    'backdrop-filter:blur(6px);z-index:9999;align-items:center;justify-content:center;padding:24px}',
    'backdrop-filter:blur(6px);z-index:9999 !important;align-items:center;justify-content:center;padding:24px}',
)

# ============================================================
# AJUSTE 1 (cont.): cierre al hacer clic fuera (overlay) y Escape en #prompt-modal
# ============================================================

# Agregar listener de cierre al overlay del prompt-modal al hacer clic fuera de .modal-box
# Buscamos el cierre del div #prompt-modal (antes de </div> que cierra el modal)
# El modal tiene: <div id="prompt-modal"> ... </div>
# Inyectamos un onclick en el #prompt-modal que cierre si se clickea el overlay (no .modal-box)
html = html.replace(
    '<div id="prompt-modal">\n  <div class="modal-box">',
    '<div id="prompt-modal" onclick="if(e.target===this){this.classList.remove(\'open\')}">\n  <div class="modal-box" onclick="event.stopPropagation()">',
)

# Cierre con Escape para #prompt-modal (inyectar al final del segundo bloque de script, antes de </script>)
# Buscamos el cierre del bloque que tiene copyReadyPrompt (el segundo bloque de script, líneas ~2895-3067)
# Inyectamos un document.addEventListener('keydown', ...) justo antes del cierre del último </script> del bloque de estilos artísticos
escape_listener = """
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    const pm = document.getElementById("prompt-modal");
    if (pm && pm.classList.contains("open")) pm.classList.remove("open");
    const fc = document.getElementById("font-combo-modal");
    if (fc && fc.style.display === "block") closeFontComboModal();
    const ms = document.getElementById("modal-sub");
    if (ms && ms.style.display !== "none") ms.style.display = "none";
  }
});
"""

# Insertar el escape listener antes del último </script> que cierra el bloque de estilos artísticos (línea ~3066)
# Buscamos el patrón del cierre del bloque: el </script> justo antes de </body> o el segundo bloque grande
# Vamos a insertarlo justo antes del último </script> del archivo (antes del script async de hud)
html = html.replace(
    "</script>\n\n\n\n\n\n\n\n\n\n\n<script async src=\"/.netlify/scripts/hud",
    escape_listener + "\n</script>\n\n\n\n\n\n\n\n\n\n\n<script async src=\"/.netlify/scripts/hud",
)

# ============================================================
# AJUSTE 2: Modal Estilos Artísticos - quitar "Elegir Audio", agregar toggle subtítulos animados
# ============================================================

# 2a. Quitar el botón "📂 Elegir Audio" (línea 1444) - dejar solo inputs m-audio y m-file
html = html.replace(
    '''      <button type="button" onclick="document.getElementById('m-file').click()" style="background:#2563eb;color:#fff;border:none;border-radius:10px;padding:0 16px;font-weight:800;font-size:12.5px;cursor:pointer;white-space:nowrap">📂 Elegir Audio</button>
    </div>''',
    '''    </div>''',
)

# 2b. Agregar checkbox "Incluir subtítulos animados" en Paso 2 (después del select opt-subs-mode)
# Buscamos el cierre del div #subs-mode-wrap y agregamos el checkbox después
html = html.replace(
    '''      </select>
    </div>
    <div id="kelsie-anim-wrap"''',
    '''      </select>
    </div>
    <label style="display:flex;align-items:center;gap:6px;cursor:pointer;background:#1e293b;padding:6px 10px;border-radius:8px;border:1px solid #475569;margin-top:8px;">
      <input type="checkbox" id="opt-subs-anim" style="accent-color:#ff1e7a;width:16px;height:16px;cursor:pointer">
      <span style="font-size:12px;color:#f8fafc;font-weight:600">💬 Incluir subtítulos animados</span>
    </label>
    <div id="subs-artistic-wrap" style="display:none;margin-top:10px;background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px;">
      <div style="font-size:12px;font-weight:700;color:#38bdf8;margin-bottom:8px;">🎨 Estilo de Subtítulos:</div>
      <select id="opt-subs-artistic-style" style="width:100%;background:#1e293b;color:#f8fafc;border:1px solid #475569;border-radius:8px;padding:8px 12px;font-size:13px;cursor:pointer;margin-bottom:10px;">
        <option value="#0">#0 Kelsie · Subtítulos Virales</option>
        <option value="#01">#01 Subtítulos Virales Dinámicos</option>
        <option value="#02">#02 BigDeal Estate · Editorial Jerárquico</option>
      </select>
      <div style="display:flex;gap:8px;align-items:center;">
        <button type="button" id="btn-open-font-combo-from-artistic" style="background:#ff1e7a;color:#fff;border:none;border-radius:8px;padding:8px 14px;font-weight:800;font-size:12px;cursor:pointer;flex:1;">✨ Combinar / personalizar fuentes</button>
        <span style="font-size:11px;color:#94a3b8;font-style:italic;">abre el combinador de fuentes</span>
      </div>
    </div>
    <div id="kelsie-anim-wrap"''',
)

# ============================================================
# AJUSTE 3: Mover font-combo-modal a cabecera de #sec-subtitulos
# ============================================================

# Extraer el bloque HTML del font-combo-modal (desde <div id="font-combo-modal"> hasta </div> de font-modal-overlay)
font_combo_pattern = re.compile(
    r'    <!-- Modal/Panel Nueva Combinación de Fuentes -->\n'
    r'    <div id="font-combo-modal"[^>]*>.*?</div>\n'
    r'    <div id="font-modal-overlay"[^>]*></div>\n',
    re.DOTALL,
)

font_combo_block = font_combo_pattern.search(html)
if not font_combo_block:
    print("ERROR: No se encontró el bloque font-combo-modal para mover", file=sys.stderr)
    sys.exit(1)

font_combo_html = font_combo_block.group(0)

# Remover el bloque de su posición actual (después de las tarjetas #0/#01/#02)
html = font_combo_pattern.sub("", html)

# Insertarlo en la cabecera de #sec-subtitulos, justo después del botón btn-abrir-modal-sub y antes de grid-subtitulos
insert_anchor = '''  <div class="grid" id="grid-subtitulos" style="grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px;">'''
html = html.replace(insert_anchor, font_combo_html + "\n" + insert_anchor)

# ============================================================
# AJUSTE 2 (cont.): JS para abrir font-combo-modal desde el modal artístico
# ============================================================

# Agregar listener al botón btn-open-font-combo-from-artistic en el bloque de estilos artísticos
# Buscamos el cierre del segundo bloque de script (antes del último </script>)
# Inyectamos antes del escape_listener o en el mismo bloque
font_combo_listener = """
document.getElementById("btn-open-font-combo-from-artistic")?.addEventListener("click", () => {
  openFontComboModal();
});

// Toggle mostrar/ocultar wrap de subtítulos artísticos
document.getElementById("opt-subs-anim")?.addEventListener("change", (e) => {
  const wrap = document.getElementById("subs-artistic-wrap");
  if (wrap) wrap.style.display = e.target.checked ? "block" : "none";
  updatePromptText();
});

document.getElementById("opt-subs-artistic-style")?.addEventListener("change", updatePromptText);
"""

html = html.replace(escape_listener, font_combo_listener + escape_listener)

# ============================================================
# AJUSTE 2 (cont.): buildOptimalPrompt - incluir estilo de subtítulos artístico y quitar "SIN subtítulos hablados"
# ============================================================

# En buildOptimalPrompt, el caso genérico usa esSub para decidir si incluir "SIN subtítulos hablados".
# Cuando opt-subs-anim está checked y hay un estilo artístico, debemos:
# 1. No incluir "SIN subtítulos hablados"
# 2. Incluir instrucción del estilo de subtítulos seleccionado
# Modificamos el caso genérico (return final de buildOptimalPrompt)

old_generic = '''  const esSub = esEstiloSubtitulo(num);
  return `Usa /ponytail y el estilo ${num} (${name}) de mi Catálogo Visual para animar el audio:\\n"${ruta}"\\n\\nREGLAS OBLIGATORIAS (ahorro de tokens y cero errores):\\n1. Transcribe primero con whisper-cli para sincronizar cada escena con la voz real.\\n${esSub ? "" : "2. Genera ÚNICAMENTE gráficos en movimiento y escenas visuales limpias SIN subtítulos hablados (no incluyas texto de transcripción ni subtítulos en pantalla).\\n"}${esSub ? "2. " : "3. "}Construye la animación en HTML + SVG/Canvas determinista controlado exclusivamente por <div id="clock"> y requestAnimationFrame (sin @keyframes en elementos visuales ni Playwright).\\n${esSub ? "3. " : "4. "}Da +1.5s de margen a data-duration respecto al audio y renderiza con ~/Documents/HyperFrames_Proyectos/node_modules/.bin/hyperframes render.`;'''

new_generic = '''  const esSub = esEstiloSubtitulo(num);
  const subsAnim = document.getElementById("opt-subs-anim")?.checked || false;
  const subsStyle = document.getElementById("opt-subs-artistic-style")?.value || "";
  const subsInstr = subsAnim && subsStyle
    ? `\\n2. Aplica subtítulos animados estilo ${subsStyle} (${document.getElementById("opt-subs-artistic-style")?.selectedOptions?.[0]?.text || subsStyle}) sincronizados con el audio, siguiendo las reglas de ese estilo de subtítulos.`
    : "";
  const noSubsRule = (!esSub && !subsAnim)
    ? "2. Genera ÚNICAMENTE gráficos en movimiento y escenas visuales limpias SIN subtítulos hablados (no incluyas texto de transcripción ni subtítulos en pantalla).\\n"
    : "";
  const nextNum = (!esSub && !subsAnim) ? "3. " : "2. ";
  const nextNum2 = (!esSub && !subsAnim) ? "3. " : "3. ";
  return `Usa /ponytail y el estilo ${num} (${name}) de mi Catálogo Visual para animar el audio:\\n"${ruta}"\\n\\nREGLAS OBLIGATORIAS (ahorro de tokens y cero errores):\\n1. Transcribe primero con whisper-cli para sincronizar cada escena con la voz real.${noSubsRule}${subsInstr}${nextNum}Construye la animación en HTML + SVG/Canvas determinista controlado exclusivamente por <div id="clock"> y requestAnimationFrame (sin @keyframes en elementos visuales ni Playwright).\\n${nextNum2}Da +1.5s de margen a data-duration respecto al audio y renderiza con ~/Documents/HyperFrames_Proyectos/node_modules/.bin/hyperframes render.`;'''

if old_generic not in html:
    print("ADVERTENCIA: No se encontró el bloque genérico de buildOptimalPrompt para modificar", file=sys.stderr)
else:
    html = html.replace(old_generic, new_generic)

# ============================================================
# Escribir resultado
# ============================================================

if html == original:
    print("ADVERTENCIA: No se aplicó ningún cambio", file=sys.stderr)
    sys.exit(1)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(html)

print("Cambios aplicados correctamente a catalogo.html")
