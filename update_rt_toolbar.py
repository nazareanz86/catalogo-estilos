#!/usr/bin/env python3
"""
Script quirúrgico para añadir selector de texto activo (1-4) dentro de rt-toolbar
y separar estado por línea en catalogo.html
"""

import re

FILE_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(FILE_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# ============================================================
# 1. ACTUALIZAR EL OBJETO STATE (línea ~2785)
# ============================================================
old_state = """  const state = { bold: true, italic: false, underline: false, upper: false, knockout: false, koWidth: 10, size1: 22, size2: 32, leading: 1.05, spacing: 0 };"""

new_state = """  const state = {
    activeLine: "1",
    lines: {
      "1": { bold: true, italic: false, underline: false, upper: false, size: 22, leading: 1.05, spacing: 0, stroke: 0 },
      "2": { bold: false, italic: false, underline: false, upper: false, size: 32, leading: 1.05, spacing: 0, stroke: 0 },
      "3": { bold: false, italic: false, underline: false, upper: false, size: 28, leading: 1.05, spacing: 0, stroke: 0 },
      "4": { bold: false, italic: false, underline: false, upper: false, size: 24, leading: 1.05, spacing: 0, stroke: 0 }
    },
    knockout: false,
    koWidth: 10
  };"""

content = content.replace(old_state, new_state)

# ============================================================
# 2. ACTUALIZAR getPreviewLines para devolver hasta 4 líneas
# ============================================================
old_get_preview = """  function getPreviewLines() {
    const rightCol = document.getElementById("top-grid-right");
    if (!rightCol) return [];
    const previewLabel = Array.from(rightCol.querySelectorAll("*")).find(el => el.children.length === 0 && el.textContent.includes("Vista Previa en Vivo"));
    const previewBox = previewLabel ? previewLabel.nextElementSibling : null;
    if (!previewBox) return [];
    return Array.from(previewBox.querySelectorAll("div, span, p")).filter(el => el.children.length === 0 && el.textContent.trim().length > 0);
  }"""

new_get_preview = """  function getPreviewLines() {
    const rightCol = document.getElementById("top-grid-right");
    if (!rightCol) return [];
    const previewLabel = Array.from(rightCol.querySelectorAll("*")).find(el => el.children.length === 0 && el.textContent.includes("Vista Previa en Vivo"));
    const previewBox = previewLabel ? previewLabel.nextElementSibling : null;
    if (!previewBox) return [];
    return Array.from(previewBox.querySelectorAll("div, span, p")).filter(el => el.children.length === 0 && el.textContent.trim().length > 0).slice(0, 4);
  }"""

content = content.replace(old_get_preview, new_get_preview)

# ============================================================
# 3. ACTUALIZAR applyRichFormat COMPLETO
# ============================================================
old_apply = """  window.applyRichFormat = function applyRichFormat() {
    const lines = getPreviewLines();
    if (!lines.length) return;
    [lines[0], lines[1]].forEach((el, idx) => {
      if (!el) return;
      const sz = idx === 0 ? state.size1 : state.size2;
      el.style.setProperty("font-size", sz + "px", "important");
      el.style.setProperty("line-height", String(state.leading), "important");
      el.style.setProperty("font-weight", state.bold ? "800" : "400", "important");
      el.style.setProperty("font-style", state.italic ? "italic" : "normal", "important");
      el.style.setProperty("text-decoration", state.underline ? "underline" : "none", "important");
      el.style.setProperty("text-transform", state.upper ? "uppercase" : "none", "important");
      el.style.setProperty("letter-spacing", state.spacing + "px", "important");
      el.style.setProperty("overflow", "visible", "important");
      el.style.setProperty("position", "relative", "important");
      el.style.setProperty("z-index", idx === 1 ? "2" : "1", "important");
      if (idx === 1) {
        const overlap = state.leading < 0.95 ? Math.round((state.leading - 0.95) * state.size2 * 0.75) : 0;
        el.style.setProperty("margin-top", overlap + "px", "important");
        el.style.setProperty("-webkit-text-stroke", "0px transparent", "important");
        const wrap = lines[0].parentElement;
        if (wrap) {
          const oldSvg = wrap.querySelector("#knockout-svg-preview");
          if (state.knockout) {
            lines[0].style.display = "none";
            lines[1].style.display = "none";
            wrap.style.setProperty("display", "flex", "important");
            wrap.style.setProperty("flex-direction", "column", "important");
            wrap.style.setProperty("justify-content", "center", "important");
            wrap.style.setProperty("align-items", "center", "important");
            const cs0 = window.getComputedStyle(lines[0]);
            const cs1 = window.getComputedStyle(lines[1]);
            const sz0 = parseFloat(cs0.fontSize) || 22;
            const sz1 = parseFloat(cs1.fontSize) || 28;
            const gapY = sz0 + Math.round((state.leading - 0.95) * sz1 * 0.75) + sz1 * 0.72;
            const hSvg = Math.max(64, Math.round(gapY + sz1 * 0.45));
            const strokeW = state.koWidth;
            const svgHtml = `
              <svg id="knockout-svg-preview" viewBox="0 0 520 ${hSvg}" style="width:100%;height:${hSvg}px;display:block;overflow:visible;margin:-6px auto 2px;">
                <defs>
                  <mask id="ko-text-mask">
                    <rect x="-100" y="-50" width="720" height="${hSvg + 100}" fill="white"/>
                    <text x="260" y="${Math.round(sz0 * 0.95) + gapY - sz0}" text-anchor="middle"
                      font-family="${cs1.fontFamily.replace(/\"/g, "'")}"
                      font-size="${sz1}" font-weight="${cs1.fontWeight}" font-style="${cs1.fontStyle}"
                      fill="black" stroke="black" stroke-width="${strokeW}" stroke-linejoin="round">${lines[1].textContent}</text>
                  </mask>
                </defs>
                <text x="260" y="${Math.round(sz0 * 0.95)}" text-anchor="middle" mask="url(#ko-text-mask)"
                  font-family="${cs0.fontFamily.replace(/\"/g, "'")}"
                  font-size="${sz0}" font-weight="${cs0.fontWeight}" font-style="${cs0.fontStyle}"
                  text-decoration="${cs0.textDecoration}"
                  fill="${cs0.color}">${lines[0].textContent}</text>
                <text x="260" y="${Math.round(sz0 * 0.95) + gapY - sz0}" text-anchor="middle"
                  font-family="${cs1.fontFamily.replace(/\"/g, "'")}"
                  font-size="${sz1}" font-weight="${cs1.fontWeight}" font-style="${cs1.fontStyle}"
                  text-decoration="${cs1.textDecoration}"
                  fill="${cs1.color}">${lines[1].textContent}</text>
              </svg>`;
            if (oldSvg) {
              oldSvg.outerHTML = svgHtml;
            } else {
              wrap.insertAdjacentHTML("afterbegin", svgHtml);
            }
          } else {
            if (oldSvg) oldSvg.remove();
            lines[0].style.display = "";
            lines[1].style.display = "";
          }
        }
      }
    });
    const box = lines[0].parentElement;
    if (box) box.style.setProperty("overflow", "visible", "important");
  }"""

new_apply = """  window.applyRichFormat = function applyRichFormat() {
    const lines = getPreviewLines();
    if (!lines.length) return;

    const lineKeys = ["1", "2", "3", "4"];
    lineKeys.forEach((key, idx) => {
      const el = lines[idx];
      if (!el) return;
      const ls = state.lines[key];
      const sz = ls.size;
      el.style.setProperty("font-size", sz + "px", "important");
      el.style.setProperty("line-height", String(ls.leading), "important");
      el.style.setProperty("font-weight", ls.bold ? "800" : "400", "important");
      el.style.setProperty("font-style", ls.italic ? "italic" : "normal", "important");
      el.style.setProperty("text-decoration", ls.underline ? "underline" : "none", "important");
      el.style.setProperty("text-transform", ls.upper ? "uppercase" : "none", "important");
      el.style.setProperty("letter-spacing", ls.spacing + "px", "important");
      el.style.setProperty("-webkit-text-stroke", ls.stroke > 0 ? (ls.stroke + "px rgba(0,0,0,0.5)") : "0px transparent", "important");
      el.style.setProperty("overflow", "visible", "important");
      el.style.setProperty("position", "relative", "important");
      el.style.setProperty("z-index", String(4 - idx), "important");
    });

    // Knockout solo para líneas 1 y 2 (compatibilidad)
    const wrap = lines[0]?.parentElement;
    if (wrap && state.knockout) {
      const oldSvg = wrap.querySelector("#knockout-svg-preview");
      lines[0].style.display = "none";
      lines[1]?.style.display = "none";
      wrap.style.setProperty("display", "flex", "important");
      wrap.style.setProperty("flex-direction", "column", "important");
      wrap.style.setProperty("justify-content", "center", "important");
      wrap.style.setProperty("align-items", "center", "important");
      const cs0 = window.getComputedStyle(lines[0]);
      const cs1 = window.getComputedStyle(lines[1]);
      const sz0 = parseFloat(cs0.fontSize) || 22;
      const sz1 = parseFloat(cs1.fontSize) || 28;
      const gapY = sz0 + Math.round((state.lines["2"].leading - 0.95) * sz1 * 0.75) + sz1 * 0.72;
      const hSvg = Math.max(64, Math.round(gapY + sz1 * 0.45));
      const strokeW = state.koWidth;
      const svgHtml = `
        <svg id="knockout-svg-preview" viewBox="0 0 520 ${hSvg}" style="width:100%;height:${hSvg}px;display:block;overflow:visible;margin:-6px auto 2px;">
          <defs>
            <mask id="ko-text-mask">
              <rect x="-100" y="-50" width="720" height="${hSvg + 100}" fill="white"/>
              <text x="260" y="${Math.round(sz0 * 0.95) + gapY - sz0}" text-anchor="middle"
                font-family="${cs1.fontFamily.replace(/\"/g, "'")}"
                font-size="${sz1}" font-weight="${cs1.fontWeight}" font-style="${cs1.fontStyle}"
                fill="black" stroke="black" stroke-width="${strokeW}" stroke-linejoin="round">${lines[1].textContent}</text>
            </mask>
          </defs>
          <text x="260" y="${Math.round(sz0 * 0.95)}" text-anchor="middle" mask="url(#ko-text-mask)"
            font-family="${cs0.fontFamily.replace(/\"/g, "'")}"
            font-size="${sz0}" font-weight="${cs0.fontWeight}" font-style="${cs0.fontStyle}"
            text-decoration="${cs0.textDecoration}"
            fill="${cs0.color}">${lines[0].textContent}</text>
          <text x="260" y="${Math.round(sz0 * 0.95) + gapY - sz0}" text-anchor="middle"
            font-family="${cs1.fontFamily.replace(/\"/g, "'")}"
            font-size="${sz1}" font-weight="${cs1.fontWeight}" font-style="${cs1.fontStyle}"
            text-decoration="${cs1.textDecoration}"
            fill="${cs1.color}">${lines[1].textContent}</text>
        </svg>`;
      if (oldSvg) {
        oldSvg.outerHTML = svgHtml;
      } else {
        wrap.insertAdjacentHTML("afterbegin", svgHtml);
      }
    } else if (wrap) {
      const oldSvg = wrap.querySelector("#knockout-svg-preview");
      if (oldSvg) oldSvg.remove();
      lines[0].style.display = "";
      if (lines[1]) lines[1].style.display = "";
    }

    const box = lines[0]?.parentElement;
    if (box) box.style.setProperty("overflow", "visible", "important");
  }"""

content = content.replace(old_apply, new_apply)

# ============================================================
# 4. MODIFICAR buildToolbar PARA AÑADIR SELECTOR DE LÍNEAS
#    - Insertar la fila de píldoras justo antes de los botones B I U AA
#    - Actualizar los event listeners de los botones para usar state.lines[state.activeLine]
# ============================================================
# Primero, localizar la parte del innerHTML del toolbar
old_toolbar_html = '''    bar.innerHTML = `
      <button type="button" class="rt-btn active" data-fmt="bold" title="Negrita"><b>B</b></button>
      <button type="button" class="rt-btn" data-fmt="italic" title="Cursiva"><i>I</i></button>
      <button type="button" class="rt-btn" data-fmt="underline" title="Subrayado"><u>U</u></button>
      <button type="button" class="rt-btn" data-fmt="upper" title="Mayúsculas">AA</button>'''

new_toolbar_html = '''    bar.innerHTML = `
      <div class="rt-line-selector" style="display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-bottom: 10px; padding-bottom: 8px; border-bottom: 1px solid rgba(255,255,255,0.08); background: transparent;">
        <span style="font-size: 11px; color: #94a3b8; font-weight: 500;">Texto:</span>
        <button type="button" class="rt-line-pill active" data-line="1" style="background: #2563eb; border-color: #60a5fa; color: #ffffff !important;">1 · Principal</button>
        <button type="button" class="rt-line-pill" data-line="2" style="background: #1e293b; color: #e2e8f0; border: 1px solid #334155; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer;">2 · Secundaria</button>
        <button type="button" class="rt-line-pill" data-line="3" style="background: #1e293b; color: #e2e8f0; border: 1px solid #334155; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer;">3 · Apoyo</button>
        <button type="button" class="rt-line-pill" data-line="4" style="background: #1e293b; color: #e2e8f0; border: 1px solid #334155; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer;">4 · Detalle</button>
        <button type="button" class="rt-line-pill" data-line="all" style="background: #1e293b; color: #e2e8f0; border: 1px solid #334155; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer;">Todas</button>
      </div>
      <button type="button" class="rt-btn active" data-fmt="bold" title="Negrita"><b>B</b></button>
      <button type="button" class="rt-btn" data-fmt="italic" title="Cursiva"><i>I</i></button>
      <button type="button" class="rt-btn" data-fmt="underline" title="Subrayado"><u>U</u></button>
      <button type="button" class="rt-btn" data-fmt="upper" title="Mayúsculas">AA</button>'''

content = content.replace(old_toolbar_html, new_toolbar_html)

# ============================================================
# 5. ACTUALIZAR LOS EVENT LISTENERS DE LOS BOTONES B, I, U, AA, knockout
# ============================================================
old_btn_listeners = '''    bar.querySelectorAll(".rt-btn[data-fmt]").forEach(btn => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.fmt;
        state[key] = !state[key];
        btn.classList.toggle("active", state[key]);
        applyRichFormat();
      });
    });'''

new_btn_listeners = '''    // Función para actualizar el estado visual de B/I/U/AA según la línea activa
    function updateToolbarButtons() {
      const activeLine = state.activeLine;
      if (activeLine === "all") return; // No actualizar botones si está en "Todas"
      const ls = state.lines[activeLine];
      const fmtMap = { bold: "bold", italic: "italic", underline: "underline", upper: "upper" };
      Object.entries(fmtMap).forEach(([key, fmtKey]) => {
        const btn = bar.querySelector('[data-fmt="' + fmtKey + '"]');
        if (btn) btn.classList.toggle("active", ls[key]);
      });
      const koBtn = bar.querySelector('[data-fmt="knockout"]');
      if (koBtn) koBtn.classList.toggle("active", state.knockout);
      // Actualizar sliders
      const sz1Slider = bar.querySelector("#rt-size1-slider");
      const sz1Val = bar.querySelector("#rt-size1-val");
      if (sz1Slider && sz1Val && activeLine === "1") {
        sz1Slider.value = state.lines["1"].size;
        sz1Val.textContent = state.lines["1"].size + "px";
      }
      const sz2Slider = bar.querySelector("#rt-size2-slider");
      const sz2Val = bar.querySelector("#rt-size2-val");
      if (sz2Slider && sz2Val && activeLine === "2") {
        sz2Slider.value = state.lines["2"].size;
        sz2Val.textContent = state.lines["2"].size + "px";
      }
      const ldSlider = bar.querySelector("#rt-lead-slider");
      const ldVal = bar.querySelector("#rt-lead-val");
      if (ldSlider && ldVal) {
        ldSlider.value = state.lines[activeLine].leading;
        ldVal.textContent = state.lines[activeLine].leading.toFixed(2);
      }
      const spSlider = bar.querySelector("#rt-space-slider");
      const spVal = bar.querySelector("#rt-space-val");
      if (spSlider && spVal) {
        spSlider.value = state.lines[activeLine].spacing;
        spVal.textContent = state.lines[activeLine].spacing + "px";
      }
    }

    bar.querySelectorAll(".rt-btn[data-fmt]").forEach(btn => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.fmt;
        if (key === "knockout") {
          state.knockout = !state.knockout;
          btn.classList.toggle("active", state.knockout);
        } else if (state.activeLine === "all") {
          // Aplicar a todas las líneas
          Object.keys(state.lines).forEach(lk => {
            state.lines[lk][key] = !state.lines[lk][key];
          });
          // El botón refleja el estado de la línea 1 como referencia
          btn.classList.toggle("active", state.lines["1"][key]);
        } else {
          const ls = state.lines[state.activeLine];
          ls[key] = !ls[key];
          btn.classList.toggle("active", ls[key]);
        }
        applyRichFormat();
      });
    });

    // Selector de línea activa (píldoras)
    bar.querySelectorAll(".rt-line-pill").forEach(pill => {
      pill.addEventListener("click", () => {
        const line = pill.dataset.line;
        state.activeLine = line;
        bar.querySelectorAll(".rt-line-pill").forEach(p => {
          const isActive = p.dataset.line === line;
          p.style.background = isActive ? "#2563eb" : "#1e293b";
          p.style.borderColor = isActive ? "#60a5fa" : "#334155";
          p.style.color = isActive ? "#ffffff" : "#e2e8f0";
        });
        updateToolbarButtons();
      });
    });

    // Inicializar botones
    updateToolbarButtons();'''

content = content.replace(old_btn_listeners, new_btn_listeners)

# ============================================================
# 6. ACTUALIZAR SLIDERS PARA QUE FUNCIONEN POR LÍNEA ACTIVA
# ============================================================
old_sliders = '''    const sz1Slider = bar.querySelector("#rt-size1-slider");
    const sz1Val = bar.querySelector("#rt-size1-val");
    sz1Slider.addEventListener("input", (e) => { e.stopPropagation();
      state.size1 = parseInt(sz1Slider.value, 10);
      sz1Val.textContent = state.size1 + "px";
      applyRichFormat();
    });
    const sz2Slider = bar.querySelector("#rt-size2-slider");
    const sz2Val = bar.querySelector("#rt-size2-val");
    sz2Slider.addEventListener("input", (e) => { e.stopPropagation();
      state.size2 = parseInt(sz2Slider.value, 10);
      sz2Val.textContent = state.size2 + "px";
      applyRichFormat();
    });

    const ldSlider = bar.querySelector("#rt-lead-slider");
    const ldVal = bar.querySelector("#rt-lead-val");
    ldSlider.addEventListener("input", (e) => { e.stopPropagation();
      state.leading = parseFloat(ldSlider.value);
      ldVal.textContent = state.leading.toFixed(2);
      applyRichFormat();
    });
    const spSlider = bar.querySelector("#rt-space-slider");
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

new_sliders = '''    const sz1Slider = bar.querySelector("#rt-size1-slider");
    const sz1Val = bar.querySelector("#rt-size1-val");
    sz1Slider.addEventListener("input", (e) => { e.stopPropagation();
      if (state.activeLine === "all") {
        Object.keys(state.lines).forEach(lk => { state.lines[lk].size = parseInt(sz1Slider.value, 10); });
      } else if (state.activeLine === "1") {
        state.lines["1"].size = parseInt(sz1Slider.value, 10);
      }
      sz1Val.textContent = (state.activeLine === "1" ? state.lines["1"].size : state.lines[state.activeLine]?.size || state.lines["1"].size) + "px";
      applyRichFormat();
    });
    const sz2Slider = bar.querySelector("#rt-size2-slider");
    const sz2Val = bar.querySelector("#rt-size2-val");
    sz2Slider.addEventListener("input", (e) => { e.stopPropagation();
      if (state.activeLine === "all") {
        Object.keys(state.lines).forEach(lk => { state.lines[lk].size = parseInt(sz2Slider.value, 10); });
      } else if (state.activeLine === "2") {
        state.lines["2"].size = parseInt(sz2Slider.value, 10);
      }
      sz2Val.textContent = (state.activeLine === "2" ? state.lines["2"].size : state.lines[state.activeLine]?.size || state.lines["2"].size) + "px";
      applyRichFormat();
    });

    const ldSlider = bar.querySelector("#rt-lead-slider");
    const ldVal = bar.querySelector("#rt-lead-val");
    ldSlider.addEventListener("input", (e) => { e.stopPropagation();
      if (state.activeLine === "all") {
        Object.keys(state.lines).forEach(lk => { state.lines[lk].leading = parseFloat(ldSlider.value); });
      } else {
        state.lines[state.activeLine].leading = parseFloat(ldSlider.value);
      }
      ldVal.textContent = state.lines[state.activeLine].leading.toFixed(2);
      applyRichFormat();
    });
    const spSlider = bar.querySelector("#rt-space-slider");
    const spVal = bar.querySelector("#rt-space-val");
    if (spSlider) {
      spSlider.addEventListener("input", (e) => {
        e.stopPropagation();
        if (state.activeLine === "all") {
          Object.keys(state.lines).forEach(lk => { state.lines[lk].spacing = parseFloat(spSlider.value); });
        } else {
          state.lines[state.activeLine].spacing = parseFloat(spSlider.value);
        }
        spVal.textContent = state.lines[state.activeLine].spacing + "px";
        applyRichFormat();
      });
    }
    [sz1Slider, sz2Slider, ldSlider, spSlider].forEach(sl => {
      if (sl) sl.addEventListener("change", (e) => { e.stopPropagation(); applyRichFormat(); });
    });'''

content = content.replace(old_sliders, new_sliders)

# ============================================================
# 7. ACTUALIZAR getCombinadorConfig PARA INCLUIR FORMATOS POR LÍNEA
# ============================================================
old_get_config = '''    const formatos = [];
    if (state.bold) formatos.push("Negrita");
    if (state.italic) formatos.push("Cursiva");
    if (state.underline) formatos.push("Subrayado");
    if (state.upper) formatos.push("MAYÚSCULAS");'''

new_get_config = '''    const formatos = [];
    const lineKeys = ["1", "2", "3", "4"];
    lineKeys.forEach(key => {
      const ls = state.lines[key];
      const f = [];
      if (ls.bold) f.push("Negrita");
      if (ls.italic) f.push("Cursiva");
      if (ls.underline) f.push("Subrayado");
      if (ls.upper) f.push("MAYÚSCULAS");
      if (f.length) formatos.push("Texto " + key + ": " + f.join(", "));
    });'''

content = content.replace(old_get_config, new_get_config)

# También actualizar size1/size2/leading/spacing en getCombinadorConfig
old_config_return = '''    return {
      presetName,
      fuentes,
      size1: state.size1, size2: state.size2,
      leading: state.leading, spacing: state.spacing,
      formatos,
      knockout: state.knockout,
      koWidth: state.koWidth
    };'''

new_config_return = '''    return {
      presetName,
      fuentes,
      size1: state.lines["1"].size, size2: state.lines["2"].size, size3: state.lines["3"].size, size4: state.lines["4"].size,
      leading1: state.lines["1"].leading, leading2: state.lines["2"].leading, leading3: state.lines["3"].leading, leading4: state.lines["4"].leading,
      spacing1: state.lines["1"].spacing, spacing2: state.lines["2"].spacing, spacing3: state.lines["3"].spacing, spacing4: state.lines["4"].spacing,
      formatos,
      knockout: state.knockout,
      koWidth: state.koWidth
    };'''

content = content.replace(old_config_return, new_config_return)

# ============================================================
# GUARDAR
# ============================================================
with open(FILE_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("✅ catalogo.html actualizado correctamente")

# Copiar a las otras ubicaciones
import shutil
shutil.copy2(FILE_PATH, "/Users/nazmini/.claude/skills/mis-estilos/catalogo.html")
shutil.copy2(FILE_PATH, "/Users/nazmini/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")
print("✅ Replicado a ~/.claude/skills/mis-estilos/catalogo.html")
print("✅ Replicado a ~/Library/Application Support/Claude/skills/mis-estilos/catalogo.html")