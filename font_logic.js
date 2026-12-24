
<script>
// Lista de fuentes disponibles
const FONT_CATALOG = [
  "Relationship of Mélodrame", "Milker", "Rubik", "Provicali", "Montserrat", "Inter",
  "Impact", "Georgia", "Brush Script MT", "system-ui", "Arial", "Helvetica",
  "Times New Roman", "Courier New", "Verdana", "Trebuchet MS", "Comic Sans MS",
  "Bebas Neue", "Oswald", "Roboto", "Open Sans", "Lato", "Poppins", "Nunito",
  "Merriweather", "Playfair Display", "Anton", "Changa One", "Fjalla One",
  "Archivo", "Cormorant Garamond", "IBM Plex Mono", "Space Mono", "JetBrains Mono",
  "Fira Code", "Shadow Light", "Balboa", "ID Grotesk", "Times", "Archivo ABRIL",
  "Athelas", "Moara", "SANS UBER", "Arial Bold"
];

// Cargar combinaciones guardadas de localStorage
function loadSavedCombos() {
  try {
    const saved = localStorage.getItem("kelsie-custom-font-combos");
    return saved ? JSON.parse(saved) : [];
  } catch { return []; }
}

function saveCombosToStorage(combos) {
  localStorage.setItem("kelsie-custom-font-combos", JSON.stringify(combos));
}

// Poblar los selects de fuentes
function populateFontSelects() {
  const selects = document.querySelectorAll(".font-selector");
  const uniqueFonts = [...new Set(FONT_CATALOG)].sort();

  selects.forEach(select => {
    const currentVal = select.value;
    select.innerHTML = '<option value="">— Seleccionar —</option>' +
      uniqueFonts.map(f => `<option value="${f}">${f}</option>`).join("");
    if (currentVal) select.value = currentVal;
  });
}

// Actualizar vista previa en vivo
function updateLivePreview() {
  const selects = document.querySelectorAll(".font-selector");
  const preview1 = document.getElementById("preview-line1");
  const preview2 = document.getElementById("preview-line2");

  let fonts = [];
  selects.forEach(s => {
    if (s.value) fonts.push(s.value);
  });

  if (fonts.length === 0) fonts = ["Georgia", "Impact"];

  preview1.style.fontFamily = fonts[0];
  preview1.textContent = "Amazing";
  preview2.style.fontFamily = fonts[1] || fonts[0];
  preview2.textContent = "GRACE";
}

document.addEventListener("DOMContentLoaded", () => {
  populateFontSelects();
  document.querySelectorAll(".font-selector").forEach(sel => {
    sel.onchange = updateLivePreview;
  });
  updateLivePreview();
});
</script>
