<script>
  // FONT_CATALOG already declared in block 1
"Relationship of Mélodrame", "Milker", "Rubik", "Provicali", "Montserrat", "Inter",
  "Impact", "Georgia", "Brush Script MT", "system-ui", "Arial", "Helvetica",
  "Times New Roman", "Courier New", "Verdana", "Trebuchet MS", "Comic Sans MS",
  "Bebas Neue", "Oswald", "Roboto", "Open Sans", "Lato", "Poppins", "Nunito",
  "Merriweather", "Playfair Display", "Anton", "Changa One", "Fjalla One", "Archivo",
  "Cormorant Garamond", "IBM Plex Mono", "Space Mono", "JetBrains Mono", "Fira Code",
  "Shadow Light", "Balboa", "ID Grotesk", "Times", "Archivo ABRIL", "Athelas", "Moara",
  "SANS UBER", "Arial Bold"

function loadSavedCombos() {
  try { return JSON.parse(localStorage.getItem("kelsie-custom-font-combos") || "[]"); } catch { return []; }
}
function saveCombosToStorage(combos) { localStorage.setItem("kelsie-custom-font-combos", JSON.stringify(combos)); }
function populateFontSelects() {
  const selects = document.querySelectorAll(".font-selector");
  const uniqueFonts = [...new Set(FONT_CATALOG)].sort();
  selects.forEach(select => {
    const currentVal = select.value;
    select.innerHTML = '<option value="">— Seleccionar —</option>' +
      uniqueFonts.map(f => `<option value="${f}">${f}</option>`).join("") +
      '<option value="__custom__">✍️ Personalizada...</option>';
    if (currentVal) select.value = currentVal;
  });
}
function updateLivePreview() {
  const selects = document.querySelectorAll(".font-selector");
  const vals = Array.from(selects).map(s => s.value);
  const custom = document.getElementById("custom-fonts-input")?.value.trim();
  const line1 = document.getElementById("preview-line1");
  const line2 = document.getElementById("preview-line2");
  const label = document.getElementById("preview-label");
  if (custom) {
    const parts = custom.split(/\s*\+\s*/).filter(Boolean);
    if (line1) line1.style.fontFamily = (parts[0] || "Georgia") + ", serif";
    if (line2) line2.style.fontFamily = (parts[1] || parts[0] || "Impact") + ", sans-serif";
    if (label) label.textContent = parts.join(" + ");
  } else if (vals[0] || vals[1]) {
    if (line1) line1.style.fontFamily = (vals[0] || "Georgia") + ", serif";
    if (line2) line2.style.fontFamily = (vals[1] || "Impact") + ", sans-serif";
    if (label) label.textContent = (vals[0] || "—") + " + " + (vals[1] || "—");
  }
}
function saveFontCombo() {
  const selects = document.querySelectorAll(".font-selector");
  const vals = Array.from(selects).map(s => s.value).filter(Boolean);
  const name = document.getElementById("combo-name-input")?.value.trim() || "Combo sin nombre";
  const custom = document.getElementById("custom-fonts-input")?.value.trim();
  const combo = { name, fonts: custom ? custom.split(/\s*\+\s*/).filter(Boolean) : vals };
  const saved = loadSavedCombos();
  saved.push(combo);
  saveCombosToStorage(saved);
  renderSavedCombos();
  document.getElementById("combo-name-input").value = "";
}
function deleteFontCombo(index) {
  const saved = loadSavedCombos();
  saved.splice(index, 1);
  saveCombosToStorage(saved);
  renderSavedCombos();
}
function renderSavedCombos() {
  const container = document.getElementById("saved-combos-grid");
  if (!container) return;
  container.innerHTML = "";
  loadSavedCombos().forEach((c, i) => {
    const card = document.createElement("div");
    card.className = "font-preview-card";
    card.style.cssText = "cursor:pointer;background:#1e293b;color:#f8fafc;border:2px solid #334155;border-radius:8px;padding:10px 6px;text-align:center;position:relative;";
    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "×";
    deleteBtn.style.cssText = "position:absolute;top:4px;right:4px;background:none;border:none;color:#ff1e7a;font-size:16px;font-weight:bold;cursor:pointer;line-height:1;z-index:5;opacity:0.8;";
    deleteBtn.onclick = (event) => { event.stopPropagation(); deleteFontCombo(i); };
    card.innerHTML = '<div style="font-size:11px;font-weight:800;color:#fff;margin-bottom:4px;">' + c.name + '</div><div style="font-size:9px;color:#94a3b8;">' + c.fonts.join(" + ") + '</div>';
    card.onclick = () => {
      const selects = document.querySelectorAll(".font-selector");
      c.fonts.forEach((f, idx) => { if (selects[idx]) selects[idx].value = f; });
      updateLivePreview();
    };
    card.appendChild(deleteBtn);
    container.appendChild(card);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  populateFontSelects();
  renderSavedCombos();
  document.querySelectorAll(".font-selector").forEach(s => s.addEventListener("change", updateLivePreview));
  document.getElementById("custom-fonts-input")?.addEventListener("input", updateLivePreview);
  document.getElementById("save-font-combo")?.addEventListener("click", saveFontCombo);
  document.querySelectorAll(".font-preview-card[data-combo]").forEach(card => {
    card.addEventListener("click", () => {
      const combo = card.getAttribute("data-combo");
      const parts = combo.split(" + ");
      const selects = document.querySelectorAll(".font-selector");
      if (selects[0]) selects[0].value = parts[0];
      if (selects[1]) selects[1].value = parts[1];
      updateLivePreview();
    });
  });
});


document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    const pm = document.getElementById("prompt-modal");
    if (pm && pm.classList.contains("open")) { pm.style.setProperty("display","none","important"); pm.classList.remove("open"); }
    // font-combo-panel is inline, no modal to close
    closeFontComboModal();
  }
});

function getRenderSpecs() {
  const orient = document.getElementById("opt-orient")?.value || "vertical";
  const alpha = document.getElementById("opt-alpha")?.checked ? " + alpha" : "";
  return orient === "vertical" ? "1080x1920 30fps" + alpha : "1920x1080 30fps" + alpha;
}


function populateLocalStorageCombos() {
  const select = document.getElementById("opt-subs-mode");
  const saved = JSON.parse(localStorage.getItem("subtitle-combos") || "[]");
  const existingValues = new Set(Array.from(select.options).map(o => o.value));
  saved.forEach((combo, i) => {
    if (!existingValues.has(combo.name)) {
      const opt = document.createElement("option");
      opt.value = combo.name;
      opt.textContent = combo.name;
      select.appendChild(opt);
    }
  });
}

function updatePrompt() {
  const title = document.getElementById("m-title")?.textContent || "Estilo";
  const orient = document.getElementById("opt-orient")?.value || "vertical";
  const subsMode = document.getElementById("opt-subs-mode")?.value || "normal";
  const subsArtistic = document.getElementById("opt-subs-artistic-style")?.value || "";
  const kelsieAnim = document.getElementById("opt-kelsie-anim")?.value || "";
  const kelsieColor = document.getElementById("opt-kelsie-color")?.value || "";
  const kelsieFonts = document.getElementById("opt-kelsie-fonts")?.value || "";
  const customFont = document.getElementById("opt-kelsie-custom-font")?.value || "";
  const alpha = document.getElementById("opt-alpha")?.checked || false;
  const guion = document.getElementById("m-text")?.value || "";

  // Detectar si es un estilo de subtítulos (#0, #01, #02)
  const isSubtitleStyle = title.includes("#0") || title.includes("#01") || title.includes("#02");

  // Mostrar/ocultar fila SUBTÍTULOS según el tipo de estilo
  const subsModeWrap = document.getElementById("subs-mode-wrap");
  if (subsModeWrap) {
    subsModeWrap.style.display = isSubtitleStyle ? "none" : "flex";
  }

  let prompt = "";

  if (isSubtitleStyle) {
    // Estilos de subtítulos (#0, #01, #02): inyectar prompt técnico DaVinci Resolve completo
    // Dejar guion vacío (el usuario lo escribirá si quiere)
    const mText = document.getElementById("m-text");
    if (mText && !mText.dataset.userTyped) {
      mText.value = "";
    }

    if (title.includes("#0 · Kelsie") || title.includes("#0 Virales Kelsie")) {
      prompt = `Usa /ponytail y /subtitulos-virales-kelsie. Genera subtítulos virales Kelsie (Estilo #0) con animación palabra por palabra a 60fps, modo Color Viral o Blanco y Negro, fuentes Relationship of Mélodrame + sans gruesas, logos multicolor reales, sin comas ni puntos, solo ¿? ¡!.`;
      if (orient === "vertical") prompt += ` Renderízalo vertical 9:16 (1080x1920) 30fps.`;
      else prompt += ` Renderízalo horizontal 16:9 (1920x1080) 30fps.`;
      if (alpha) prompt += ` Con canal alfa (ProRes 4444).`;
    } else if (title.includes("#01") || title.includes("#01 Subtítulos Virales Dinámicos")) {
      prompt = `Usa /ponytail y /subtitulos-virales-kelsie. Genera subtítulos virales dinámicos (Estilo #01) con tarjetas editoriales, animaciones de entrada variadas, zona segura Meta, sin comas ni puntos.`;
      if (orient === "vertical") prompt += ` Renderízalo vertical 9:16 (1080x1920) 30fps.`;
      else prompt += ` Renderízalo horizontal 16:9 (1920x1080) 30fps.`;
      if (alpha) prompt += ` Con canal alfa (ProRes 4444).`;
    } else if (title.includes("#02") || title.includes("#02 BigDeal Estate")) {
      prompt = `Usa ~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py. Genera subtítulos BigDeal Estate (Estilo #02) en DaVinci Resolve: duplica timeline, usa plantilla BigDeal Subtitulos de Principal→Master, crea BD_Texto_Grande y BD_Texto_Pequeno en Poppins Bold blanco con sombra, sin comas/puntos, alineaciones aleatorias centradas.`;
      if (orient === "vertical") prompt += ` Renderízalo vertical 9:16 (1080x1920) 30fps.`;
      else prompt += ` Renderízalo horizontal 16:9 (1920x1080) 30fps.`;
      if (alpha) prompt += ` Con canal alfa (ProRes 4444).`;
    }
  } else {
    // Estilos artísticos (#1-#98): prompt normal con subtítulos seleccionados
    prompt = `Usa /ponytail para generar "${title}" en `;
    prompt += orient === "vertical" ? "vertical 9:16 (1080x1920)" : "horizontal 16:9 (1920x1080)";
    if (alpha) prompt += " con canal alfa (ProRes 4444)";

    if (subsMode !== "normal") {
      const subsLabels = {
        "kelsie": "#0 Virales Kelsie (Diseño + SFX)",
        "dinamicos": "#01 Subtítulos Virales Dinámicos",
        "bigdeal": "#02 BigDeal Estate · Editorial Jerárquico"
      };
      prompt += `. Subtítulos: ${subsLabels[subsMode] || subsMode}`;
      if (subsArtistic) {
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
document.getElementById("m-text")?.addEventListener("input", (e) => {
  e.target.dataset.userTyped = "true";
  updatePrompt();
});

