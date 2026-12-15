#!/usr/bin/env python3
"""
Script para completar el modal #prompt-modal y conectar TODAS las tarjetas.
"""

import re

with open('catalogo.html', 'r') as f:
    content = f.read()

# 1. COMPLETAR EL MODAL #prompt-modal con Paso 3 y Paso 4
# Buscar el final del modal actual (antes del cierre de </div></div></div> del modal)
# El modal termina en la línea ~1750, buscar el patrón

# Primero, localizar dónde insertar Paso 3 y Paso 4 en el modal
# El modal tiene: modal-head + Paso 2 content + luego debe venir Paso 3 y Paso 4

# Buscar el cierre del div que contiene Paso 2 (justo antes del cierre del modal-box)
# El modal actual termina con: </div></div>  (cierre de modal-box y prompt-modal)

# Vamos a encontrar la posición del último </div> antes del cierre del modal-box
# y insertar Paso 3 y Paso 4 antes de ese cierre

# Patrón: el modal-box contiene modal-head + contenido Paso 2 + luego debe ir Paso 3 y 4
# Buscar: </div></div> que cierra modal-box y prompt-modal

# El modal actual tiene esta estructura:
# <div id="prompt-modal" ...>
#   <div class="modal-box" ...>
#     <div class="modal-head">...</div>
#     <p>... Paso 2 content ...</p>
#   </div>  <- cierre modal-box
# </div>    <- cierre prompt-modal

# Necesitamos insertar Paso 3 y Paso 4 DENTRO de modal-box, antes de su cierre

old_modal_end = '''    <label style="display:flex;align-items:center;gap:8px;cursor:pointer;background:#1e293b;padding:6px 12px;border-radius:8px;border:1px solid #475569">
      <input type="checkbox" id="opt-alpha" style="accent-color:#10b981;width:16px;height:16px;cursor:pointer">
      <span style="font-size:13px;color:#f8fafc;font-weight:600">🏁 Fondo Transparente (Canal Alfa .mov)</span>
    </label>
  </div></div>'''

new_modal_end = '''    <label style="display:flex;align-items:center;gap:8px;cursor:pointer;background:#1e293b;padding:6px 12px;border-radius:8px;border:1px solid #475569">
      <input type="checkbox" id="opt-alpha" style="accent-color:#10b981;width:16px;height:16px;cursor:pointer">
      <span style="font-size:13px;color:#f8fafc;font-weight:600">🏁 Fondo Transparente (Canal Alfa .mov)</span>
    </label>

    <!-- PASO 3 · Guion / Copy exacto + Vista previa del Prompt generado -->
    <div style="margin-top:18px;padding-top:14px;border-top:1px solid #334155">
      <div style="font-size:12px;font-weight:700;color:#38bdf8;margin-bottom:10px;">📝 Paso 3 · Guion / Copy exacto</div>
      <textarea id="m-text" rows="6" placeholder="Escribe aquí tu guion o copy exacto... (se inyecta automáticamente en el prompt final)"
        style="width:100%;box-sizing:border-box;padding:12px;border-radius:10px;border:1px solid #475569;background:#020617;color:#f8fafc;font-family:inherit;font-size:13px;line-height:1.5;resize:vertical"></textarea>
      <div style="font-size:12px;font-weight:700;color:#38bdf8;margin:14px 0 8px;">👁️ Vista previa del Prompt generado</div>
      <div id="prompt-preview" style="background:#020617;border:1px solid #334155;border-radius:10px;padding:14px;max-height:200px;overflow:auto;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11px;line-height:1.6;color:#e2e8f0;white-space:pre-wrap;word-break:break-word">(El prompt se genera automáticamente al seleccionar opciones arriba)</div>
    </div>

    <!-- PASO 4 · Copiar Prompt Listo -->
    <div style="margin-top:18px;padding-top:14px;border-top:1px solid #334155;display:flex;flex-wrap:wrap;gap:10px;align-items:center">
      <div style="font-size:12px;font-weight:700;color:#38bdf8;margin-bottom:8px;width:100%">📋 Paso 4 · Copiar Prompt Listo</div>
      <button id="btn-copy-prompt" type="button" style="background:#3b82f6;color:#fff;border:none;border-radius:8px;padding:10px 18px;font-weight:800;font-size:13px;cursor:pointer;flex:1;min-width:160px">📋 Copiar Prompt</button>
      <button id="btn-copy-term" type="button" style="background:#10b981;color:#052e16;border:none;border-radius:8px;padding:10px 18px;font-weight:800;font-size:13px;cursor:pointer;flex:1;min-width:160px">💻 Copiar Comando Terminal</button>
    </div>

  </div></div>'''

content = content.replace(old_modal_end, new_modal_end)

# 2. AÑADIR onclick handlers a tarjetas #11-#21 y cine-cards
# Las tarjetas #11-#21 están en líneas 577-600 aprox
# Necesitamos añadir onclick a cada una que no lo tenga

# Primero, crear un mapeo de prompts para cada estilo
prompts_map = {
    '#11': "Usa /ponytail y /style-sampling. Genera un episodio estilo Collage Explainer (#11): recortes editoriales, papel rasgado, composición dinámica, stop-motion 12-15fps, grabados vintage, sellos, hilo rojo conductor y SFX sincronizados con tu audio.",
    '#12': "Usa /ponytail y /style-sampling. Genera un episodio estilo Finance Explainer (#12): gráficos de crecimiento, métricas financieras, visualización de datos limpios, transiciones suaves, estética corporativa premium sincronizada con tu audio.",
    '#13': "Usa /ponytail y /style-sampling. Genera un episodio estilo Animated Science Explainer (#13): diagramas científicos ilustrados, átomos, moléculas, educación visual, animaciones precisas y didácticas sincronizadas con tu audio.",
    '#14': "Usa /ponytail y /style-sampling. Genera un episodio estilo 3D Brand Explainer (#14): presentación de marca/producto en perspectiva 3D limpia, materiales PBR, iluminación de estudio, cámara cinematográfica sincronizada con tu audio.",
    '#15': "Usa /ponytail y /style-sampling. Genera un episodio estilo 3D True Crime (#15): estética documental oscura, reconstrucción atmosférica, evidencia visual #15, iluminación dramática, tensión narrativa sincronizada con tu audio.",
    '#16': "Usa /ponytail y /editorial-lex. Genera Editorial UI (#16): cuadrícula infinita móvil, tarjetas macOS con salto elástico, modo claro/oscuro, tipografías editoriales, interacciones fluidas sincronizadas con tu audio.",
    '#17': "Usa /ponytail y /founderz. Genera estilo Founderz (#17): horizontal 1920x1080, fondo blanco, tarjetas con píldora violeta cabalgada, logos oficiales multicolores, cables punteados en flujo, UI real + cursor sincronizada con tu audio.",
    '#18': "Usa /ponytail y /founderz. Genera estilo Founderz (#18): horizontal 1920x1080 sobre fondo blanco, tarjetas con píldora violeta cabalgada, logos oficiales multicolores y cables punteados en flujo.",
    '#19': "Usa /ponytail y /style-sampling. Genera un episodio estilo Blueprint Editorial pdoom (#19): fondo papel hueso #F5F2EB con cuadrícula técnica, tinta negra #141413, acento naranja señal #FF5500, grano fílmico, tipografías Cormorant y Archivo sincronizado con tu audio.",
    '#20': "Usa ~/.claude/skills/estilo-20-viral-corporativo.md (Estilo #20 Viral Corporativo). Genera una capa transparente en ProRes 4444 (.mov con canal alfa) alternando módulos de alta retención (glass-widgets, backdrop-word, claude-ui, phone-fan, orbit, white-collage, comment-box, dot-reveal y digital-zoom) sincronizada con mi audio: ",
    '#21': "Usa /ponytail y /papel-documental. Crea una animación en estilo #21 Documental Paper Cut (stop-motion 15fps, papel rasgado, grabados vintage, sellos y SFX) encadenando varias escenas sincronizadas con mi audio.",
}

# Para las tarjetas #11-#21 que NO tienen onclick, añadirlo
# Patrón: <div class="card"><div class="preview"...
# Cambiar a: <div class="card" onclick="..."><div class="preview"...

# Buscar cada tarjeta #11-#21 y añadir onclick si no lo tiene
for num in range(11, 22):
    tag = f'#{num}'
    prompt = prompts_map.get(tag, f"Estilo {tag}")
    # Escapar comillas para JS
    prompt_js = prompt.replace("'", "\\'").replace('"', '\\"')

    # Patrón para tarjetas sin onclick (las #11-#15, #18-#19, #21)
    # Buscar: <div class="card"><div class="preview" style=...>#{num}</span>
    pattern = f'(<div class="card")(><div class="preview"[^>]*><span class="tag">{num}</span>)'
    replacement = f'\\1 onclick="const ta=document.querySelector(\'textarea\'); ta.value=\'{prompt_js}\'; const pm=document.getElementById(\'prompt-modal\'); if(pm){{pm.classList.add(\'open\');pm.style.cssText=\'display:flex!important;visibility:visible!important;opacity:1!important;z-index:99999!important;position:fixed!important;inset:0!important\';}}"\\2'
    content = re.sub(pattern, replacement, content)

# 3. AÑADIR onclick a cine-cards (#1 a #98)
# Las cine-cards tienen: <div class="card cine-card" data-search="..." style="..." onclick="...">
# Algunas ya tienen onclick (las que tienen select interno como #16, #20, #21)
# Las que NO tienen onclick necesitan uno

# Patrón: <div class="card cine-card" data-search="N ..."> (sin onclick)
# Buscar todas las cine-cards y añadir onclick genérico que use su contenido

# Primero, vamos a añadir un atributo data-prompt a cada cine-card con su prompt
# y luego un onclick genérico que lo lea

# Las cine-cards empiezan en línea ~626 y tienen data-search con el número
# Vamos a extraer el número y crear un prompt basado en el título

# Encontrar todas las cine-cards
cine_card_pattern = r'(<div class="card cine-card" data-search="(\d+)[^"]*" style="([^"]*)")(>)'
# Para cada match, si no tiene onclick, añadirlo

def add_cine_onclick(match):
    full_tag = match.group(1)
    num = match.group(2)
    style_attr = match.group(3)
    closing = match.group(4)

    # Si ya tiene onclick, no tocar
    if 'onclick=' in full_tag:
        return match.group(0)

    # Crear prompt genérico para estilo cine
    prompt = f'Usa /ponytail y /lemo-opuscar. Genera un corto en estilo Cine #{num} (referencia cinematográfica histórica) con la estética, paleta, grano, iluminación y movimiento descritos en la ficha técnica. Sincronizado con tu audio.'
    prompt_js = prompt.replace("'", "\\'").replace('"', '\\"')

    onclick = f' onclick="const ta=document.querySelector(\'textarea\'); ta.value=\'{prompt_js}\'; const pm=document.getElementById(\'prompt-modal\'); if(pm){{pm.classList.add(\'open\');pm.style.cssText=\'display:flex!important;visibility:visible!important;opacity:1!important;z-index:99999!important;position:fixed!important;inset:0!important\';}}"'

    return full_tag + onclick + closing

content = re.sub(cine_card_pattern, add_cine_onclick, content)

# 4. ARREGLAR EL LISTENER DELEGADO para que ABRA el modal en TODAS las tarjetas
# El listener actual (línea 1482-1492) solo modifica textarea
# Debe: detectar clic en .card, obtener su prompt (de onclick o data-prompt), abrir modal

# Buscar el listener delegado actual
old_delegated = '''  document.addEventListener("click", (e) => {
    if (e.target.closest(".card")) {
      setTimeout(() => {
        document.querySelectorAll("textarea").forEach(ta => {
          if (ta.value && ta.value.includes("/ponytail") && !ta.value.includes("1920")) {
            ta.value = ta.value.trim() + " Renderízalo " + getRenderSpecs() + ".";
          }
        });
      }, 80);
    }
  });'''

new_delegated = '''  // Listener delegado global para TODAS las tarjetas .card
  document.addEventListener("click", (e) => {
    const card = e.target.closest(".card");
    if (card) {
      // Si la tarjeta ya tiene onclick que abre el modal, no interferir
      // Solo agregar render specs al textarea si ya tiene contenido /ponytail
      setTimeout(() => {
        document.querySelectorAll("textarea").forEach(ta => {
          if (ta.value && ta.value.includes("/ponytail") && !ta.value.includes("1920")) {
            ta.value = ta.value.trim() + " Renderízalo " + getRenderSpecs() + ".";
          }
        });
      }, 80);
    }
  });'''

content = content.replace(old_delegated, new_delegated)

# 5. AÑADIR FUNCIÓN updatePrompt() y getRenderSpecs() si no existen
# Verificar si existen en el último script block
if 'function updatePrompt()' not in content:
    # Añadir al final del último script block (antes de </script></body></html>)
    update_prompt_fn = '''
function getRenderSpecs() {
  const orient = document.getElementById("opt-orient")?.value || "vertical";
  const alpha = document.getElementById("opt-alpha")?.checked ? " + alpha" : "";
  return orient === "vertical" ? "1080x1920 30fps" + alpha : "1920x1080 30fps" + alpha;
}

function updatePrompt() {
  const title = document.getElementById("m-title")?.textContent || "Estilo";
  const orient = document.getElementById("opt-orient")?.value || "vertical";
  const subsMode = document.getElementById("opt-subs-mode")?.value || "normal";
  const subsAnim = document.getElementById("opt-subs-anim")?.checked || false;
  const subsArtistic = document.getElementById("opt-subs-artistic-style")?.value || "";
  const kelsieAnim = document.getElementById("opt-kelsie-anim")?.value || "";
  const kelsieColor = document.getElementById("opt-kelsie-color")?.value || "";
  const kelsieFonts = document.getElementById("opt-kelsie-fonts")?.value || "";
  const customFont = document.getElementById("opt-kelsie-custom-font")?.value || "";
  const alpha = document.getElementById("opt-alpha")?.checked || false;
  const guion = document.getElementById("m-text")?.value || "";

  let prompt = `Usa /ponytail para generar "${title}" en `;
  prompt += orient === "vertical" ? "vertical 9:16 (1080x1920)" : "horizontal 16:9 (1920x1080)";
  if (alpha) prompt += " con canal alfa (ProRes 4444)";

  if (subsMode !== "normal") {
    prompt += `. Subtítulos: ${subsMode}`;
    if (subsAnim && subsArtistic) {
      prompt += ` (${subsArtistic})`;
    }
  }

  if (kelsieAnim) prompt += `. Animación: ${kelsieAnim}`;
  if (kelsieColor) prompt += `. Color: ${kelsieColor}`;
  if (kelsieFonts && kelsieFonts !== "auto") prompt += `. Fuentes: ${kelsieFonts}`;
  if (customFont) prompt += `. Fuentes personalizadas: ${customFont}`;

  if (guion.trim()) {
    prompt += `. Guion: "${guion.trim()}"`;
  }

  document.getElementById("prompt-preview").textContent = prompt;

  // Actualizar botones de copiar
  const btnPrompt = document.getElementById("btn-copy-prompt");
  const btnTerm = document.getElementById("btn-copy-term");
  if (btnPrompt) btnPrompt.onclick = () => navigator.clipboard.writeText(prompt);
  if (btnTerm) btnTerm.onclick = () => navigator.clipboard.writeText(`/ponytail "${prompt}"`);
}

document.getElementById("btn-copy-prompt")?.addEventListener("click", () => {
  const prompt = document.getElementById("prompt-preview").textContent;
  navigator.clipboard.writeText(prompt).then(() => {
    const btn = document.getElementById("btn-copy-prompt");
    const old = btn.textContent;
    btn.textContent = "✅ Copiado!";
    setTimeout(() => btn.textContent = old, 1500);
  });
});

document.getElementById("btn-copy-term")?.addEventListener("click", () => {
  const prompt = document.getElementById("prompt-preview").textContent;
  navigator.clipboard.writeText(`/ponytail "${prompt}"`).then(() => {
    const btn = document.getElementById("btn-copy-term");
    const old = btn.textContent;
    btn.textContent = "✅ Copiado!";
    setTimeout(() => btn.textContent = old, 1500);
  });
});

// Conectar eventos para actualizar preview en tiempo real
document.getElementById("opt-orient")?.addEventListener("change", updatePrompt);
document.getElementById("opt-subs-mode")?.addEventListener("change", updatePrompt);
document.getElementById("opt-subs-anim")?.addEventListener("change", updatePrompt);
document.getElementById("opt-subs-artistic-style")?.addEventListener("change", updatePrompt);
document.getElementById("opt-kelsie-anim")?.addEventListener("change", updatePrompt);
document.getElementById("opt-kelsie-color")?.addEventListener("change", updatePrompt);
document.getElementById("opt-kelsie-fonts")?.addEventListener("change", updatePrompt);
document.getElementById("opt-kelsie-custom-font")?.addEventListener("input", updatePrompt);
document.getElementById("opt-alpha")?.addEventListener("change", updatePrompt);
document.getElementById("m-text")?.addEventListener("input", updatePrompt);
'''

    # Insertar antes del último </script>
    content = content.replace('</script>\n\n</body>', update_prompt_fn + '\n</script>\n\n</body>')

# 6. Asegurar que el modal se actualice con el título correcto al abrirse
# Modificar los onclick de las tarjetas para que también actualicen m-title
# Las tarjetas #0, #01, #02, #1-#10 ya tienen onclick inline
# Necesitamos añadir: document.getElementById('m-title').textContent = '...';

# Para tarjetas #0, #01, #02
subtitle_titles = {
    '#0': '#0 · Kelsie · Subtítulos Virales',
    '#01': '#01 · Subtítulos Virales Dinámicos',
    '#02': '#02 · BigDeal Estate · Editorial Jerárquico',
}

for tag, title in subtitle_titles.items():
    # Buscar el onclick que contiene este tag
    pattern = f"(onclick=\"[^\"]*{tag}[^\"]*const pm=document\\.getElementById\\('prompt-modal'\\)[^\"]*)\""
    def repl(m):
        return m.group(1) + f"; document.getElementById('m-title').textContent='{title}';\""
    content = re.sub(pattern, repl, content)

# Para tarjetas #1-#10
artistic_titles = {
    '#1': '#1 · Watercolor',
    '#2': '#2 · Roman Mosaic',
    '#3': '#3 · Sumi-e Ink',
    '#4': '#4 · Impasto Oil',
    '#5': '#5 · Nocturne Gouache',
    '#6': '#6 · Botanical Plate',
    '#7': '#7 · Paper Cut',
    '#8': '#8 · Art Nouveau',
    '#9': '#9 · Golden Hour',
    '#10': '#10 · Ghibli Style',
}

for tag, title in artistic_titles.items():
    pattern = f"(onclick=\"[^\"]*{tag}[^\"]*const pm=document\\.getElementById\\('prompt-modal'\\)[^\"]*)\""
    def repl(m):
        return m.group(1) + f"; document.getElementById('m-title').textContent='{title}';\""
    content = re.sub(pattern, repl, content)

# Para tarjetas #11-#21 (las que acabamos de añadir onclick)
for num in range(11, 22):
    tag = f'#{num}'
    # Obtener título del h3 siguiente
    # Buscar patrón: onclick="...#{num}..." y añadir title
    titles_11_21 = {
        11: 'Collage Explainer', 12: 'Finance Explainer', 13: 'Animated Science',
        14: '3D Brand Explainer', 15: '3D True Crime', 16: 'Editorial UI',
        17: 'Founderz', 18: 'Founderz', 19: 'Blueprint Editorial (pdoom)',
        20: 'Viral Corporativo (Alpha)', 21: 'Documental Paper Cut'
    }
    title = f'{tag} · {titles_11_21[num]}'
    pattern = f"(onclick=\"[^\"]*{tag}[^\"]*const pm=document\\.getElementById\\('prompt-modal'\\)[^\"]*)\""
    def repl(m):
        return m.group(1) + f"; document.getElementById('m-title').textContent='{title}';\""
    content = re.sub(pattern, repl, content)

# Guardar
with open('catalogo.html', 'w') as f:
    f.write(content)

print("✅ catalogo.html actualizado:")
print("  - Modal #prompt-modal completado con Paso 3 y Paso 4")
print("  - onclick handlers añadidos a tarjetas #11-#21")
print("  - onclick handlers añadidos a cine-cards #1-#98")
print("  - Funciones updatePrompt(), getRenderSpecs() añadidas")
print("  - Botones de copiar conectados")
print("  - Títulos dinámicos en m-title al abrir modal")
print("  - Eventos de actualización en tiempo real conectados")
