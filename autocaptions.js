const GH = 'https://nazzreon286.github.io/catalogo-estilos/previews_captions/';
const FKEY = 'ac_davinci_favs_v3';

if ((localStorage.getItem('catalogo_theme_mode') || 'dark') === 'light') {
  document.body.classList.add('light-mode');
}

const bt = document.getElementById('btn-theme-ac');
bt.textContent = document.body.classList.contains('light-mode') ? '🌙 Modo Oscuro' : '☀️ Cristal Claro';
bt.onclick = () => {
  localStorage.setItem('catalogo_theme_mode', document.body.classList.contains('light-mode') ? 'dark' : 'light');
  location.reload();
};

const getF = () => { try { return JSON.parse(localStorage.getItem(FKEY) || '[]'); } catch (e) { return []; } };
const setF = v => localStorage.setItem(FKEY, JSON.stringify(v));

function renderFavs() {
  const f = getF();
  document.getElementById('fav-count-lbl').textContent = `❤️ FAVORITOS AUTOCAPTIONS (${f.length})`;
  const b = document.getElementById('fav-acc-body');
  if (!f.length) {
    b.innerHTML = '<span class="muted" style="grid-column:1/-1;">Pulsa ♡ en cualquier plantilla para guardarla aquí.</span>';
    return;
  }
  b.innerHTML = f.map(x => `
    <div class="mini-fav" onclick="document.getElementById('tpl-${x.num}')?.scrollIntoView({behavior:'smooth',block:'center'})">
      <button onclick="event.stopPropagation();toggleFav('${x.num}','')">✕</button>
      <video src="${GH}template_${x.num}.mp4" onerror="if(!this.dataset.fb){this.dataset.fb=1;this.src='./previews_captions/template_${x.num}.mp4';}" autoplay muted loop playsinline></video>
      <span>#${x.num}</span>
    </div>
  `).join('');
  b.querySelectorAll('video').forEach(v => { v.muted = true; v.play().catch(() => {}); });
}

function capturarFrameVideo(num) {
  try {
    const v = document.querySelector('#tpl-' + num + ' video');
    if (!v || v.readyState < 2) return '';
    const c = document.createElement('canvas');
    c.width = 240; c.height = 150;
    c.getContext('2d').drawImage(v, 0, 0, c.width, c.height);
    return c.toDataURL('image/jpeg', 0.82);
  } catch (e) { return ''; }
}

function toggleFav(n, t) {
  let f = getF();
  if (f.some(x => x.num === n)) {
    f = f.filter(x => x.num !== n);
  } else {
    const thumb = capturarFrameVideo(n);
    f = [...f, { num: n, title: t, thumb }];
  }
  setF(f);
  renderCards();
  renderFavs();
}

function toggleVid(v) {
  const activarAudio = v.muted;
  document.querySelectorAll('#cards-grid video').forEach(o => { o.muted = true; });
  if (activarAudio) {
    v.muted = false;
    v.volume = 1.0;
    v.play().catch(() => {});
  }
}

function setSlot(s, l) {
  document.getElementById(s === 'normal' ? 'sel-normal' : 'sel-destacada').value = l;
  updatePrompt();
}

function renderCards() {
  const f = getF();
  document.getElementById('tpl-counter').textContent = `${window.TPLS.length} PLANTILLAS NATIVAS DAVINCI CARGADAS`;
  document.getElementById('cards-grid').innerHTML = window.TPLS.map(t => {
    const lk = f.some(x => x.num === t.num), lbl = `#${t.num} · ${t.title}`;
    return `<div class="tpl-card" id="tpl-${t.num}"><div class="vid-wrap" onclick="toggleVid(this.querySelector('video'))"><video src="${GH}${t.file}#t=1.2" onerror="if(!this.dataset.fb){this.dataset.fb=1;this.src='./previews_captions/${t.file}#t=1.2';}" autoplay muted loop playsinline></video><span class="badge-num">#${t.num}</span><button class="btn-heart ${lk ? 'liked' : ''}" onclick="event.stopPropagation();toggleFav('${t.num}','${t.title.replace(/'/g, '')}')">${lk ? '♥' : '♡'}</button></div><div class="tpl-body"><div class="tpl-title">${t.title}</div><div class="muted">${t.desc}</div><div class="tpl-btns"><button class="btn-slot" onclick="setSlot('normal','${lbl.replace(/'/g, '')}')">Palabra Normal</button><button class="btn-slot" onclick="setSlot('destacada','${lbl.replace(/'/g, '')}')">Destacada +15%</button></div></div></div>`;
  }).join('');
}

function updatePrompt() {
  const pctBase = parseInt(document.getElementById('rng-pct-base')?.value || '80', 10);
  const pctDest = 100 - pctBase;
  const lblPct = document.getElementById('lbl-pct-base');
  if (lblPct) lblPct.textContent = `${pctBase} % Base · ${pctDest} % Dest.`;
  const n = document.getElementById('sel-normal').value;
  const d = document.getElementById('sel-destacada').value;
  const m = document.getElementById('sel-modo').value;
  const o = document.getElementById('sel-orient').value;
  const s = document.getElementById('chk-sfx').checked;
  const g = document.getElementById('inp-guion').value.trim();
  const fInput = document.getElementById('inp-audio-file');
  const audioName = (fInput && fInput.files && fInput.files[0]) ? fInput.files[0].name : '';
  document.getElementById('prompt-out').textContent = `Aplica AutoCaptions nativos en mi timeline activo de DaVinci Resolve (~/Documents/catalogo-estilos/davinci_captions_index.json):\n- Base Editable: #02 BigDeal Estate (Text+ nativo)\n- Palabra Normal / Base (${pctBase}% de las frases): ${n}\n- Palabra Destacada (${pctDest}% palabras clave · +15% escala · 3 capas): ${d}\n- Modo: ${m}\n- Orientación: ${o}\n- Fuente de Audio: ${audioName ? 'Archivo adjunto (' + audioName + ') -> transcribir con whisper-cli' : 'Extraer y transcribir automáticamente pista A1 del timeline activo de DaVinci Resolve con whisper-cli'}
- Guion exacto: ${g || 'Generar automáticamente desde la transcripción de whisper-cli'}\n- Audio SFX: ${s ? 'Activado (/Volumes/Generadores/Generadores/Sonidos/SFX/Sonidos para textos/ en A2/A3 a -12 dB sin tocar A1)' : 'Desactivado'}`;
}

function runCmd(md) {
  const txt = document.getElementById('prompt-out').textContent;
  if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {});
  if (md === 'code') fetch('/run-claude-code', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ prompt: txt }) }).catch(() => {});
  alert('✅ Instrucción lista y copiada.');
}

window.TPLS.forEach(t => {
  const l = `#${t.num} · ${t.title}`;
  document.getElementById('sel-normal').add(new Option(l, l));
  document.getElementById('sel-destacada').add(new Option(l, l));
});
renderCards();
renderFavs();
updatePrompt();
