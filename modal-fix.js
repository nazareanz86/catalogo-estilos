(function() {
  const IDS = ['modal-sub', 'prompt-modal', 'modal-preview', 'modal-preview-modo'];

  function esModoClaro() {
    return document.body.classList.contains('light-mode') || localStorage.getItem('catalogo_theme_mode') === 'light';
  }

  function getAbiertos() {
    return IDS.map(id => document.getElementById(id)).filter(m => {
      if (!m) return false;
      const d = (m.style.display || '').trim().toLowerCase();
      return d === 'flex' || d === 'block';
    });
  }

  function syncBodyLock() {
    const hay = getAbiertos().length > 0;
    if (hay) {
      document.documentElement.style.setProperty('overflow', 'hidden', 'important');
      document.body.style.setProperty('overflow', 'hidden', 'important');
    } else {
      document.documentElement.style.removeProperty('overflow');
      document.body.style.removeProperty('overflow');
    }
  }

  function cerrarModalForzado(m) {
    if (!m) return;
    const xBtn = Array.from(m.querySelectorAll('button, span')).find(b => /^[✕✖×xX]$/.test((b.textContent || '').trim()) || /^Cerrar$/i.test((b.textContent || '').trim()));
    if (xBtn && typeof xBtn.onclick === 'function') {
      try { xBtn.onclick.call(xBtn); } catch (e) {}
    }
    if (typeof m.onclick === 'function') {
      try { m.onclick.call(m, { target: m }); } catch (e) {}
    }
    m.style.setProperty('display', 'none', 'important');
    syncBodyLock();
  }

  function aplicarTemaModalClaro(m) {
    if (!m || !esModoClaro()) return;
    m.style.setProperty('background', 'rgba(15, 23, 42, 0.38)', 'important');
    m.style.setProperty('backdrop-filter', 'blur(8px)', 'important');
    const card = m.firstElementChild;
    if (card) {
      card.style.setProperty('background', 'linear-gradient(155deg, rgba(255,255,255,0.97) 0%, rgba(241,245,252,0.94) 100%)', 'important');
      card.style.setProperty('border', '1px solid #ffffff', 'important');
      card.style.setProperty('color', '#0f172a', 'important');
      card.querySelectorAll('h2, h3, label, span, p, div').forEach(el => {
        if (!el.closest('button')) {
          el.style.setProperty('color', '#0f172a', 'important');
          el.style.setProperty('-webkit-text-fill-color', '#0f172a', 'important');
        }
      });
      card.querySelectorAll('select, textarea, input').forEach(inp => {
        inp.style.setProperty('background', '#ffffff', 'important');
        inp.style.setProperty('color', '#0f172a', 'important');
        inp.style.setProperty('-webkit-text-fill-color', '#0f172a', 'important');
        inp.style.setProperty('border', '1px solid #cbd5e1', 'important');
      });
      card.querySelectorAll('pre, div[style*="background"]').forEach(box => {
        if (box !== card && !box.querySelector('button[style*="linear-gradient"]')) {
          box.style.setProperty('background', '#e9eff8', 'important');
          box.style.setProperty('border', '1px solid #cbd5e1', 'important');
        }
      });
    }
  }

  function preparar() {
    // 1. Asegurar reset limpio al cambiar entre Oscuro y Claro
    const themeBtn = document.getElementById('theme-toggle-btn');
    if (themeBtn && !themeBtn.dataset.resetHook) {
      themeBtn.dataset.resetHook = '1';
      themeBtn.addEventListener('click', function(e) {
        e.preventDefault();
        e.stopImmediatePropagation();
        const nuevo = esModoClaro() ? 'dark' : 'light';
        localStorage.setItem('catalogo_theme_mode', nuevo);
        window.location.reload();
      }, true);
    }

    // 2. Configurar los 4 modales en ambos modos
    IDS.forEach(id => {
      const m = document.getElementById(id);
      if (!m || m.dataset.modalFixOk) return;
      m.dataset.modalFixOk = '1';

      m.style.setProperty('overflow-y', 'auto', 'important');
      m.style.setProperty('overscroll-behavior', 'contain', 'important');
      m.style.setProperty('z-index', '2147483646', 'important');

      const card = m.firstElementChild;
      if (card) {
        card.style.setProperty('max-height', '88vh', 'important');
        card.style.setProperty('overflow-y', 'auto', 'important');
        card.style.setProperty('overscroll-behavior', 'contain', 'important');
      }

      // Cerrar al hacer clic fuera de la tarjeta
      m.addEventListener('mousedown', function(e) {
        if (e.target === m) {
          e.preventDefault();
          e.stopPropagation();
          cerrarModalForzado(m);
        }
      }, true);

      // Cerrar en X o Cerrar
      m.querySelectorAll('button, span').forEach(b => {
        const t = (b.textContent || '').trim();
        if (/^[✕✖×xX]$/.test(t) || /^Cerrar$/i.test(t)) {
          b.addEventListener('click', function(e) {
            e.stopPropagation();
            cerrarModalForzado(m);
          }, true);
        }
      });

      new MutationObserver(() => {
        syncBodyLock();
        if ((m.style.display === 'flex' || m.style.display === 'block')) {
          aplicarTemaModalClaro(m);
        }
      }).observe(m, { attributes: true, attributeFilter: ['style'] });
    });

    // 3. En Modo Claro, asegurar que ninguna capa decorativa bloquee clics sobre tarjetas
    if (esModoClaro()) {
      document.querySelectorAll('.card, .style-card, [onclick]').forEach(el => {
        if (!el.closest('[id*="modal"]')) {
          el.style.setProperty('pointer-events', 'auto', 'important');
          el.style.setProperty('cursor', 'pointer', 'important');
        }
      });
    }

    syncBodyLock();
  }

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

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => { preparar(); pintarGuardarCalido(); });
  } else {
    preparar();
    pintarGuardarCalido();
  }
  setTimeout(() => { preparar(); pintarGuardarCalido(); }, 300);
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') getAbiertos().forEach(cerrarModalForzado);
  });
})();
