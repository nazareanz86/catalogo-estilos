// tabs_davinci.js — Modular tab system for Audiovisual Maestro Catálogo

document.addEventListener('DOMContentLoaded', function() {
  // 1. Encontrar el HEADER principal (línea 449-452)
  const mainHeader = document.querySelector('header');

  // 2. Insertar barra de 3 botones justo después del header (debajo del subtítulo)
  const tabBar = document.createElement('div');
  tabBar.id = 'catalog-tab-bar';
  tabBar.style.cssText = `
    display:flex;gap:12px;justify-content:center;margin:24px 0 42px 0;flex-wrap:wrap;
    background:linear-gradient(135deg,#0e1727,#111827);
    border-radius:14px;padding:12px 24px;
    box-shadow:0 4px 20px rgba(0,0,0,0.4);
  `;

  const tabs = [
    { id: 'tab-hyperframes', label: 'Estilos HyperFrames', active: true },
    { id: 'tab-autocaptions', label: 'AutoCaptions DaVinci' },
    { id: 'tab-sfx-deck', label: 'SFX Deck' }
  ];

  const tabBarInner = document.createElement('div');
  tabBarInner.style.cssText = `display:flex;align-items:center;gap:12px;`;

  tabs.forEach((tab, i) => {
    const btn = document.createElement('button');
    btn.className = 'tab-btn';
    btn.style.cssText = `
      background:#1e293b;color:#f8fafc;border:1px solid #3b82f6;
      border-radius:8px;padding:8px 16px;font-size:13px;font-weight:700;
      cursor:pointer;min-width:140px;
    `;
    btn.setAttribute('data-tab', tab.id);
    btn.textContent = tab.label;
    if (tab.active) btn.classList.add('active');
    
    btn.onclick = function(e) {
      e.stopPropagation();
      switchTab(tab.id);
    };
    tabBarInner.appendChild(btn);
  });

  tabBar.appendChild(tabBarInner);

  // Insertar justo después del header
  if (mainHeader && mainHeader.nextSibling) {
    mainHeader.parentNode.insertBefore(tabBar, mainHeader.nextSibling);
  } else if (mainHeader) {
    mainHeader.parentNode.appendChild(tabBar);
  }

  // 3. Función de cambio de pestaña
  window.switchCatalogTab = function(tabId) {
    // Ocultar todos los paneles principales
    const mainContents = document.querySelectorAll('#tab-hyperframes, #tab-autocaptions, #tab-sfx-deck');
    mainContents.forEach(content => {
      content.style.display = 'none';
    });

    // Remover clase active de todos los botones
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => btn.classList.remove('active'));

    // Mostrar el panel seleccionado
    const selected = document.getElementById(tabId);
    if (selected) {
      selected.style.display = 'block';
    }

    // Agregar clase active al botón correspondiente
    const clickedBtn = document.querySelector(`.tab-btn[data-tab="${tabId}"]`);
    if (clickedBtn) {
      clickedBtn.classList.add('active');
    }
  };

  // 4. Activar pestaña por defecto (HyperFrames visible al cargar)
  // Ya está configurado con .active en el botón y #tab-hyperframes display:block por defecto

  // 5. Envuelva TODO el contenido después del header en la estructura de tabs
  wrapContentInTabs();

  // 5. Cargar contenido dinámico para AutoCaptions
  if (document.getElementById('tab-autocaptions')) {
    loadAutoCaptionsContent();
  }

  // 5. Cargar contenido dinámico para SFX Deck
  if (document.getElementById('tab-sfx-deck')) {
    loadSfxDeckContent();
  }
});

function wrapContentInTabs() {
  const mainHeader = document.querySelector('header');
  if (!mainHeader) return;
  
  const headerParent = mainHeader.parentNode;
  const allSiblings = Array.from(headerParent.children);
  const headerIndex = allSiblings.indexOf(mainHeader);
  
  // Todo lo que venga después del header (incluye top-grid, combinador, estilos, etc.)
  const contentAfterHeader = allSiblings.slice(headerIndex + 1);
  
  // Buscar o crear los divs de tab
  let tabHyperframes = document.getElementById('tab-hyperframes');
  let tabAutocaptions = document.getElementById('tab-autocaptions');
  let tabSfxDeck = document.getElementById('tab-sfx-deck');
  
  // Si no existen, crearlos
  if (!tabHyperframes) {
    tabHyperframes = document.createElement('div');
    tabHyperframes.id = 'tab-hyperframes';
    tabHyperframes.style.cssText = `display:block;width:100%`;
  }
  if (!tabAutocaptions) {
    tabAutocaptions = document.createElement('div');
    tabAutocaptions.id = 'tab-autocaptions';
    tabAutocaptions.style.cssText = `display:none;width:100%`;
  }
  if (!tabSfxDeck) {
    tabSfxDeck = document.createElement('div');
    tabSfxDeck.id = 'tab-sfx-deck';
    tabSfxDeck.style.cssText = `display:none;width:100%`;
  }
  
  // Limpiar contenido existente en los tabs
  tabHyperframes.innerHTML = '';
  tabAutocaptions.innerHTML = '';
  tabSfxDeck.innerHTML = '';
  
  // Mover TODO el contenido después del header a #tab-hyperframes
  // Por ahora, HyperFrames se lleva el contenido principal, los otros dos se poblarán dinámicamente
  contentAfterHeader.forEach(el => {
    // No mover el catalog-tab-bar que acabamos de insertar
    if (el.id === 'catalog-tab-bar') return;
    // No mover el script tag ni estilos
    if (el.tagName === 'SCRIPT' || el.id === 'perf-and-grid-fix') return;
    tabHyperframes.appendChild(el.cloneNode(true));
  });
  
  // Reemplazar el contenido original después del header con los tabs estructurados
  // Limpiar el contenido original después del header
  contentAfterHeader.forEach(el => el.parentNode.removeChild(el));
  
  // Insertar los tabs después del tab bar
  mainHeader.parentNode.insertBefore(tabHyperframes, mainHeader.nextSibling);
  mainHeader.parentNode.insertBefore(tabAutocaptions, mainHeader.nextSibling);
  mainHeader.parentNode.insertBefore(tabSfxDeck, mainHeader.nextSibling);
  
  // Ajustar márgenes
  const tabBar = document.getElementById('catalog-tab-bar');
  if (tabBar) {
    tabBar.style.margin = '24px 0';
  }
}

// Cargar contenido de AutoCaptions desde davinci_captions_index.json
function loadAutoCaptionsContent() {
  fetch('http://127.0.0.1:8765/davinci_captions_index.json')
    .then(response => response.json())
    .then(data => {
      const panel = document.getElementById('tab-autocaptions');
      if (!panel) return;

      panel.innerHTML = `
        <div class="autocaptions-panel" style="max-width:1280px;margin:24px auto;padding:24px">
          <div style="background:linear-gradient(135deg,#0e1727,#111827);border:1px solid #334155;border-radius:14px;padding:24px;margin-bottom:32px">
            <h3 style="color:#f8fafc;margin-bottom:20px;font-size:20px;font-weight:800;letter-spacing:0.5px">AutoCaptions DaVinci</h3>

            <!-- Modos de corte -->
            <div style="margin-bottom:24px;padding-bottom:24px;border-bottom:1px solid #37415f">
              <h4 style="color:#60a5fa;margin-bottom:12px;font-size:14px;font-weight:700;text-transform:uppercase;letter-spacing:0.5px">Modos de Corte</h4>
              <div style="display:flex;gap:12px;flex-wrap:wrap">
                <label style="flex:1;background:#1e293b;padding:10px;border-radius:8px;color:#f8fafc;font-size:13px;cursor:pointer;border:1px solid #374155;text-align:center">
                  <input type="radio" name="cut-mode" value="palabra" class="hidden-radio"> Palabra 1-2 palabras
                </label>
                <label style="flex:1;background:#1e293b;padding:10px;border-radius:8px;color:#f8fafc;font-size:13px;cursor:pointer;border:1px solid #374155;text-align:center">
                  <input type="radio" name="cut-mode" value="frase" class="hidden-radio"> Frase 2-3 palabras
                </label>
                <label style="flex:1;background:#1e293b;padding:10px;border-radius:8px;color:#f8fafc;font-size:13px;cursor:pointer;border:1px solid #374155;text-align:center">
                  <input type="radio" name="cut-mode" value="oracion" class="hidden-radio"> Oración máx. 40 chars
                </label>
              </div>
            </div>

            <!-- Zonas Seguras -->
            <div style="margin-top:24px;padding:20px;border:1px solid #37415f;border-radius:8px;background:#1e293b">
              <h4 style="color:#60a5fa;margin-bottom:12px;font-size:14px;font-weight:700;text-transform:uppercase;letter-spacing:0.5px">Zonas Seguras</h4>
              <div style="display:flex;gap:24px;flex-wrap:wrap">
                <div style="flex:1;min-width:200px;color:#94a3b8;font-size:13px">
                  <input type="radio" name="safe-zone" value="off" class="hidden-radio" checked> Desactivado
                </div>
                <div style="flex:1;min-width:200px;color:#94a3b8;font-size:13px">
                  <input type="radio" name="safe-zone" value="916" class="hidden-radio"> Vertical 9:16 (Reels/TikTok/Shorts)
                </div>
                <div style="flex:1;min-width:200px;color:#94a3b8;font-size:13px">
                  <input type="radio" name="safe-zone" value="169" class="hidden-radio"> Horizontal 16:9 (YouTube/Founderz)
                </div>
              </div>
            </div>

            <!-- Selector Doble -->
            <div style="margin-top:24px;padding:20px;border:1px solid #37415f;border-radius:8px;background:#1e293b">
              <h4 style="color:#60a5fa;margin-bottom:12px;font-size:14px;font-weight:700;text-transform:uppercase;letter-spacing:0.5px">Selector Doble</h4>
              <div style="display:flex;gap:24px;flex-wrap:wrap">
                <div style="flex:1;min-width:200px;color:#94a3b8;font-size:13px">
                  <input type="radio" name="double" value="normal" class="hidden-radio" checked> Palabra Normal
                </div>
                <div style="flex:1;min-width:200px;color:#94a3b8;font-size:13px">
                  <input type="radio" name="double" value="highlight" class="hidden-radio"> Palabra Destacada +15%
                </div>
              </div>
            </div>

            <!-- Galería visual -->
            <div style="margin-top:32px">
              <h4 style="color:#60a5fa;margin-bottom:12px;font-size:14px;font-weight:700;text-transform:uppercase;letter-spacing:0.5px">Galería Visual</h4>
              <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px;margin-top:16px">
                ${data.map(template => `
                  <div style="background:#0f172a;border:1px solid #374155;border-radius:10px;padding:16px;color:#f8fafc;cursor:pointer;transition:transform 0.2s" 
                       onclick="window.open('${template.preview_mp4 || '#'}', '_blank')"
                       onmouseover="this.style.transform='translateY(-4px)'"
                       onmouseout="this.style.transform='translateY(0)'">
                    <div style="font-size:12px;color:#94a3b8;margin-bottom:8px;">${template.template_name || template.template || 'Template'}</div>
                    <div style="height:60px;background:#1e293b;border-radius:6px;overflow:hidden;margin-top:8px">
                      <img src="${template.preview_mp4 || '/static/placeholder.jpg'}" 
                           style="width:100%;height:60px;object-fit:cover;" 
                           alt="${template.template_name || 'Preview'}"
                           onerror="this.onerror=null;this.src='/static/placeholder.jpg'">
                    </div>
                  </div>
                `).join('')}
              </div>
            </div>
          </div>
        </div>
      `;
    })
    .catch(err => {
      console.error('Error cargando AutoCaptions:', err);
      const panel = document.getElementById('tab-autocaptions');
      if (panel) {
        panel.innerHTML = '<p style="color:#64748b;padding:24px">Error cargando contenido AutoCaptions</p>';
      }
    });
}

// Cargar contenido de SFX Deck desde el bridge
function loadSfxDeckContent() {
  fetch('http://127.0.0.1:8765/api/sfx/index')
    .then(response => response.json())
    .then(data => {
      const panel = document.getElementById('tab-sfx-deck');
      if (!panel) return;

      // Agrupar por carpeta
      const folders = { SFX: [], Transiciones: [], Soundtrack: [] };
      data.forEach(item => {
        const folder = item.ruta || 'Otros';
        const parts = folder.split('/');
        if (parts[1] === 'SFX') folders.SFX.push(item);
        else if (parts[1] === 'Transiciones') folders.Transiciones.push(item);
        else if (parts[1] === 'Soundtrack') folders.Soundtrack.push(item);
        else folders.Otros.push(item);
      });

      panel.innerHTML = `
        <div class="sfx-deck-panel" style="max-width:1280px;margin:24px auto;padding:24px">
          <div style="background:linear-gradient(135deg,#0e1727,#111827);border:1px solid #334155;border-radius:14px;padding:24px;margin-bottom:32px">
            <h3 style="color:#f8fafc;margin-bottom:20px;font-size:20px;font-weight:800;letter-spacing:0.5px">SFX Deck</h3>

            <!-- Filtros por carpeta -->
            <div style="margin-bottom:24px;padding-bottom:24px;border-bottom:1px solid #37415f">
              <h4 style="color:#60a5fa;margin-bottom:12px;font-size:14px;font-weight:700;text-transform:uppercase;letter-spacing:0.5px">Filtrar por Carpeta</h4>
              <div style="display:flex;gap:12px;flex-wrap:wrap">
                <button style="background:#1e293b;color:#f8fafc;border:1px solid #3b82f6;border-radius:6px;padding:8px 16px;font-size:13px;cursor:pointer" onclick="filterSfx('all')">Todas</button>
                <button style="background:#1e293b;color:#f8fafc;border:1px solid #3b82f6;border-radius:6px;padding:8px 16px;font-size:13px;cursor:pointer" onclick="filterSfx('SFX')">SFX</button>
                <button style="background:#1e293b;color:#f8fafc;border:1px solid #3b82f6;border-radius:6px;padding:8px 16px;font-size:13px;cursor:pointer" onclick="filterSfx('Transiciones')">Transiciones</button>
                <button style="background:#1e293b;color:#f8fafc;border:1px solid #3b82f6;border-radius:6px;padding:8px 16px;font-size:13px;cursor:pointer" onclick="filterSfx('Soundtrack')">Soundtrack</button>
              </div>
            </div>

            <!-- Búsqueda -->
            <div style="margin-top:24px;padding:16px;border:1px solid #37415f;border-radius:8px;background:#1e293b">
              <input type="text" id="sfx-search" style="width:100%;background:#0f172a;color:#f8fafc;border:1px solid #374155;padding:10px;font-size:13px;margin-bottom:12px" placeholder="Buscar sonido...">
              <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px">
                ${data.map(item => `
                  <div style="background:#0f172a;border:1px solid #374155;border-radius:8px;padding:12px;color:#f8fafc;cursor:pointer;transition:background 0.2s" 
                       onmouseover="this.style.background='#1e293b'" onmouseout="this.style.background='#0f172a'"
                       onclick="playSfxPreview('${item.archivo || item.ruta}')">
                    <div style="font-size:12px;color:#94a3b8;margin-bottom:6px;">${item.nombre || item.archivo}</div>
                    <div style="font-size:11px;color:#647488;text-align:center;">${item.ruta || 'Sin ruta'}</div>
                  </div>
                `).join('')}
              </div>
            </div>

            <!-- Botón Enviar a DaVinci -->
            <div style="margin-top:32px;padding-top:24px;border-top:1px solid #37415f">
              <button style="background:#10b981;color:#000;border:none;padding:12px 24px;font-size:14px;font-weight:700;cursor:pointer" 
                      onclick="sendSfxToTimeline('all')">Enviar a DaVinci Resolve</button>
            </div>
          </div>
        </div>
      `;
    })
    .catch(err => {
      console.error('Error cargando SFX Deck:', err);
    });
}

function filterSfx(folder) {
  const items = document.querySelectorAll('#tab-sfx-deck .sfx-card');
  items.forEach(item => {
    const folderClass = item.dataset.folder;
    if (folder === 'all' || folderClass === folder) {
      item.style.display = 'block';
    } else {
      item.style.display = 'none';
    }
  }
}

function playSfxPreview(archivo) {
  console.log('Playing preview:', archivo);
}

function sendSfxToTimeline(selection) {
  fetch('http://127.0.0.1:8765/api/sfx/send', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ selection, source: 'catalogo-html' })
  }).then(r => r.json()).then(d => console.log('Sent to timeline:', d));
}

// CSS modular para los tabs
const style = document.createElement('style');
style.textContent = `
  .tab-btn.active { background:#3b82f6; color:white; }
  .autocaptions-panel, .sfx-deck-panel { display:none; }
  #tab-hyperframes { display:block; }
  #catalog-tab-bar { justify-content:center; }
  .hidden-radio { display:none; }
`;
document.head.appendChild(style);
