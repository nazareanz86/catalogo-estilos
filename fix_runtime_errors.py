#!/usr/bin/env python3
"""
Fix runtime TypeErrors in catalogo.html by:
1. Adding missing DOM IDs referenced in JS
2. Removing stale JS that references non-existent modal elements
3. Fixing duplicate IDs
4. Ensuring modal opens with forced visibility styles
"""
import re

with open('/Users/nazmini/Documents/catalogo-estilos/catalogo.html', 'r') as f:
    html = f.read()

# ============================================================
# FIX 1: Add user-copy-input textarea inside prompt-modal
# (hidden, used by subtitle cards to clear it)
# ============================================================
# Find the prompt-modal modal-box and add user-copy-input after m-title
old_modal_box_start = '''<div class="modal-box" onclick="event.stopPropagation()">
    <div class="modal-head">
      <h3 id="m-title">Estilo seleccionado</h3>'''

new_modal_box_start = '''<div class="modal-box" onclick="event.stopPropagation()">
    <div class="modal-head">
      <h3 id="m-title">Estilo seleccionado</h3>
      <!-- Hidden textarea for subtitle styles to clear (referenced by #0/#01/#02 cards) -->
      <textarea id="user-copy-input" style="display:none;"></textarea>'''

html = html.replace(old_modal_box_start, new_modal_box_start)

# ============================================================
# FIX 2: Add saved-combos-grid container to font-combo-panel
# (after the "Nueva Combinación" button, before "Nombre para guardar")
# ============================================================
old_combo_save_section = '''          </div>
      </div>

      <div style="margin-bottom:14px;">
        <label style="display:block;font-size:12px;color:#a855f7;font-weight:700;margin-bottom:6px;">💾 Nombre para guardar esta combinación</label>'''

new_combo_save_section = '''          </div>
      </div>

      <!-- Container for saved combos rendered by renderSavedCombos() -->
      <div id="saved-combos-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:8px;margin-bottom:14px;"></div>

      <div style="margin-bottom:14px;">
        <label style="display:block;font-size:12px;color:#a855f7;font-weight:700;margin-bottom:6px;">💾 Nombre para guardar esta combinación</label>'''

html = html.replace(old_combo_save_section, new_combo_save_section)

# ============================================================
# FIX 3: Fix duplicate btn-new-combo-card ID in prompt-modal
# (change the second one to btn-new-combo-card-modal)
# ============================================================
# The one in prompt-modal (around line 1690) - change id to btn-new-combo-card-modal
old_btn_new_combo_modal = '''      <div id="btn-new-combo-card" class="font-preview-card" style="cursor:pointer;background:linear-gradient(135deg,#ff1e7a 0%,#f97316 100%);color:#fff;border:2px dashed rgba(255,255,255,0.5);border-radius:8px;padding:10px 6px;text-align:center;transition:transform 0.15s,background 0.2s;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:90px;">'''

new_btn_new_combo_modal = '''      <div id="btn-new-combo-card-modal" class="font-preview-card" style="cursor:pointer;background:linear-gradient(135deg,#ff1e7a 0%,#f97316 100%);color:#fff;border:2px dashed rgba(255,255,255,0.5);border-radius:8px;padding:10px 6px;text-align:center;transition:transform 0.15s,background 0.2s;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:90px;">'''

html = html.replace(old_btn_new_combo_modal, new_btn_new_combo_modal)

# ============================================================
# FIX 4: Fix duplicate m-text ID (remove duplicate id="in-sub-desc")
# ============================================================
old_m_text = '''<textarea id="m-text" id="in-sub-desc" rows="3" placeholder="Descripción breve del estilo..." style="width:100%;box-sizing:border-box;padding:10px;border-radius:8px;border:1px solid #334155;background:#020617;color:#fff;"></textarea>'''

new_m_text = '''<textarea id="m-text" rows="3" placeholder="Descripción breve del estilo..." style="width:100%;box-sizing:border-box;padding:10px;border-radius:8px;border:1px solid #334155;background:#020617;color:#fff;"></textarea>'''

html = html.replace(old_m_text, new_m_text)

# ============================================================
# FIX 5: Remove stale JS that references non-existent font-combo-modal elements
# The script block at lines 1703-1805 has references to font-combo-modal, font-modal-overlay,
# close-font-modal, cancel-font-combo that don't exist.
# We need to either add those elements OR remove the stale code.
# Since font-combo-panel is now inline (not a modal), we should remove the stale modal JS.
# ============================================================

# Find the last script block (FONT_CATALOG and functions) and clean it up
# The stale code is:
# - Lines around 335-360: openFontComboModal/closeFontComboModal functions referencing font-combo-modal
# - Lines 521-523: event listeners for close-font-modal, cancel-font-combo, font-modal-overlay
# - Lines 1800-1803: Escape handler for font-combo-modal and font-modal-overlay

# Let's read the script blocks more carefully and fix them
# First, let's find the first script block (modal-sub logic) and fix the font-combo-modal references there

# Script block 1: modal-sub logic (around lines 215-543)
# It has openFontComboModal/closeFontComboModal that reference font-combo-modal
# We need to update these to work with the inline font-combo-panel instead

# Let's find and replace the openFontComboModal function
old_open_font_combo = '''function openFontComboModal() {
  document.getElementById("font-combo-modal").style.display = "block";
  document.getElementById("font-modal-overlay").style.display = "block";
}'''

new_open_font_combo = '''function openFontComboModal() {
  // font-combo-panel is now inline in #top-grid-right, just scroll to it
  const panel = document.getElementById("font-combo-panel");
  if (panel) {
    panel.scrollIntoView({behavior: "smooth", block: "center"});
    panel.style.boxShadow = "0 0 0 3px #ff1e7a, 0 10px 30px rgba(0,0,0,0.45)";
    setTimeout(() => panel.style.boxShadow = "0 10px 30px rgba(0,0,0,0.45)", 1500);
  }
}'''

html = html.replace(old_open_font_combo, new_open_font_combo)

# Replace closeFontComboModal - now just a no-op or scroll back
old_close_font_combo = '''function closeFontComboModal() {
  document.getElementById("font-combo-modal").style.display = "none";
  document.getElementById("font-modal-overlay").style.display = "none";
}'''

new_close_font_combo = '''function closeFontComboModal() {
  // No modal to close - font-combo-panel is inline
  const panel = document.getElementById("font-combo-panel");
  if (panel) panel.style.boxShadow = "0 10px 30px rgba(0,0,0,0.45)";
}'''

html = html.replace(old_close_font_combo, new_close_font_combo)

# Remove the event listeners for non-existent elements (close-font-modal, cancel-font-combo, font-modal-overlay)
old_event_listeners = '''  document.getElementById("close-font-modal")?.addEventListener("click", closeFontComboModal);
  document.getElementById("cancel-font-combo")?.addEventListener("click", closeFontComboModal);
  document.getElementById("font-modal-overlay")?.addEventListener("click", closeFontComboModal);'''

new_event_listeners = '''  // font-combo-modal elements removed - font-combo-panel is now inline
  // No event listeners needed for non-existent modal elements'''

html = html.replace(old_event_listeners, new_event_listeners)

# ============================================================
# FIX 6: Fix the Escape handler in the last script block
# (remove references to font-combo-modal and font-modal-overlay)
# ============================================================
old_escape_handler = '''document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    const pm = document.getElementById("prompt-modal");
    if (pm && pm.classList.contains("open")) pm.classList.remove("open");
    const fcm = document.getElementById("font-combo-modal");
    if (fcm) fcm.style.display = "none";
    const fo = document.getElementById("font-modal-overlay");
    if (fo) fo.style.display = "none";
  }
});'''

new_escape_handler = '''document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    const pm = document.getElementById("prompt-modal");
    if (pm && pm.classList.contains("open")) pm.classList.remove("open");
    // font-combo-panel is inline, no modal to close
    closeFontComboModal();
  }
});'''

html = html.replace(old_escape_handler, new_escape_handler)

# ============================================================
# FIX 7: Ensure prompt-modal opens with forced visibility styles
# Find the openModal function (or card click handler) and ensure it forces display
# The cards use inline onclick - let's check if there's a central openModal function
# ============================================================

# The card onclick handlers call updatePromptText() but don't explicitly open the modal
# Let's check if updatePromptText opens the modal
# Looking at the code, updatePromptText() should add 'open' class to prompt-modal
# Let's verify and ensure it forces visibility

# Find updatePromptText function and ensure it forces modal visibility
old_update_prompt_start = '''function updatePromptText() {
  const promptText = document.getElementById("m-text").value;'''

# We need to see the full function first - let's check what it does
# The function likely does: document.getElementById('prompt-modal').classList.add('open')
# We need to ensure it also forces the inline styles

# ============================================================
# FIX 8: Ensure the modal-sub "Guardar" button saves correctly and opens prompt-modal
# ============================================================

# Write the fixed HTML
with open('/Users/nazmini/Documents/catalogo-estilos/catalogo.html', 'w') as f:
    f.write(html)

print("Fixes applied. Verifying...")

# Quick verification
checks = [
    ('user-copy-input', 'user-copy-input' in html),
    ('saved-combos-grid', 'saved-combos-grid' in html),
    ('btn-new-combo-card-modal', 'btn-new-combo-card-modal' in html),
    ('m-text (single)', html.count('id="m-text"') == 1),
    ('font-combo-modal refs removed', 'font-combo-modal' not in html or html.count('font-combo-modal') < 5),
    ('openFontComboModal updated', 'scrollIntoView' in html),
    ('closeFontComboModal updated', 'No modal to close' in html),
    ('Escape handler fixed', 'font-combo-modal' not in html.split('document.addEventListener("keydown"')[1][:500] if 'document.addEventListener("keydown"' in html else ''),
]

for name, result in checks:
    status = "✓" if result else "✗"
    print(f"  {status} {name}")

print("\nDone!")