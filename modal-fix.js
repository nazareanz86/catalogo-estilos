(function() {
  const IDS = ['modal-sub', 'prompt-modal', 'modal-preview', 'modal-preview-modo'];

  function getAbiertos() {
    return IDS.map(id => document.getElementById(id)).filter(m => {
      if (!m) return false;
      const d = (m.style.display || '').trim().toLowerCase();
      return d === 'flex' || d === 'block';
    });
  }

  function syncBodyLock() {
    const hay = getAbiertos().length > 0;
    document.documentElement.style.overflow = hay ? 'hidden' : '';
    document.body.style.overflow = hay ? 'hidden' : '';
  }

  function cerrarModalForzado(m) {
    if (!m) return;
    // Ejecutar onclick original si existe en la X o en el overlay
    const xBtn = Array.from(m.querySelectorAll('button, span')).find(b => /^[✕✖×xX]$/.test((b.textContent || '').trim()) || /^Cerrar$/i.test((b.textContent || '').trim()));
    if (xBtn && typeof xBtn.onclick === 'function') {
      try { xBtn.onclick.call(xBtn); } catch (e) {}
    }
    if (typeof m.onclick === 'function') {
      try { m.onclick.call(m, { target: m }); } catch (e) {}
    }
    m.style.setProperty('display', 'none', 'important');
    document.querySelectorAll("button").forEach(b=>{if(/Guardar Combinaci/i.test(b.textContent||""))b.classList.add("btn-guardar-calido-ambos");});
    syncBodyLock();
  }

  // Bloquear scroll del fondo desenfocado cuando hay un modal abierto
  window.addEventListener('wheel', function(e) {
    const abiertos = getAbiertos();
    if (!abiertos.length) return;
    const modal = abiertos[abiertos.length - 1];
    const card = modal.firstElementChild;

    if (!card || !card.contains(e.target)) {
      e.preventDefault();
      return;
    }

    let scroller = e.target;
    while (scroller && scroller !== modal) {
      const st = window.getComputedStyle(scroller);
      if ((st.overflowY === 'auto' || st.overflowY === 'scroll') && scroller.scrollHeight > scroller.clientHeight) break;
      scroller = scroller.parentElement;
    }

    if (!scroller || scroller === modal) {
      e.preventDefault();
      return;
    }

    const arriba = scroller.scrollTop <= 0 && e.deltaY < 0;
    const abajo = Math.ceil(scroller.scrollTop + scroller.clientHeight) >= scroller.scrollHeight && e.deltaY > 0;
    if (arriba || abajo) e.preventDefault();
  }, { passive: false, capture: true });

  function preparar() {
    IDS.forEach(id => {
      const m = document.getElementById(id);
      if (!m || m.dataset.modalFixOk) return;
      m.dataset.modalFixOk = '1';

      // Cerrar al hacer clic fuera de la tarjeta (en el overlay desenfocado)
      m.addEventListener('mousedown', function(e) {
        if (e.target === m) {
          e.preventDefault();
          e.stopPropagation();
          cerrarModalForzado(m);
        }
      }, true);

      // Cerrar al hacer clic en la X o Cerrar
      m.querySelectorAll('button, span').forEach(b => {
        const t = (b.textContent || '').trim();
        if (/^[✕✖×xX]$/.test(t) || /^Cerrar$/i.test(t)) {
          b.addEventListener('click', function(e) {
            e.stopPropagation();
            cerrarModalForzado(m);
          }, true);
        }
      });

      new MutationObserver(syncBodyLock).observe(m, { attributes: true, attributeFilter: ['style'] });
    });

    // Reset limpio al pulsar el botón de tema para no mezclar estados entre Claro y Oscuro
    const themeBtn = document.getElementById('theme-toggle-btn');
    if (themeBtn && !themeBtn.dataset.resetHook) {
      themeBtn.dataset.resetHook = '1';
      themeBtn.addEventListener('click', function(e) {
        e.preventDefault();
        e.stopImmediatePropagation();
        const actual = localStorage.getItem('catalogo_theme_mode') || 'dark';
        localStorage.setItem('catalogo_theme_mode', actual === 'light' ? 'dark' : 'light');
        window.location.reload();
      }, true);
    }

    syncBodyLock();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', preparar);
  else preparar();
  setTimeout(preparar, 300);
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') getAbiertos().forEach(cerrarModalForzado);
  });

  function pintarGuardarCalido() {
    document.querySelectorAll('button').forEach(b => {
      if (/Guardar Combinaci/i.test(b.textContent || '')) {
        b.classList.add('btn-guardar-calido-ambos');
        b.style.setProperty('background', 'linear-gradient(135deg, #e11d48 0%, #f43f5e 48%, #f97316 100%)', 'important');
        b.style.setProperty('color', '#ffffff', 'important');
        b.style.setProperty('-webkit-text-fill-color', '#ffffff', 'important');
        b.style.setProperty('border', '1px solid rgba(255, 255, 255, 0.35)', 'important');
      }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', pintarGuardarCalido);
  else pintarGuardarCalido();
  setTimeout(pintarGuardarCalido, 300);

})();
