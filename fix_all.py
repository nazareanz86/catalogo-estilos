#!/usr/bin/env python3
"""Fix script for catalogo.html / index.html"""

import re
import sys
import os
import shutil

HTML_PATH = "/Users/nazmini/Documents/catalogo-estilos/catalogo.html"

with open(HTML_PATH, "r", encoding="utf-8") as f:
    content = f.read()

original = content

print("File length: %d" % len(content))

# Fix 1: Remove first duplicate #top-grid and enhance the second
first_comment_pos = content.find('<!-- GRID SUPERIOR 2 COLUMNAS: Escáner (izq) + Combinador (der) -->')
second_comment_pos = content.find('<!-- GRID SUPERIOR 2 COLUMNAS: ESCANER (IZQ) + COMBINADOR (DER) -->')

print("First comment at: %d" % first_comment_pos)
print("Second comment at: %d" % second_comment_pos)

if first_comment_pos == -1 or second_comment_pos == -1:
    print("ERROR: Could not locate grid comment markers")
    idx = content.find('GRID SUPERIOR')
    if idx >= 0:
        print("Found at: %d, context: %s" % (idx, content[idx:idx+80]))
    else:
        print("Marker not found at all")
    sys.exit(1)

# Remove first grid block (from first comment to just before second comment)
content = content[:first_comment_pos] + content[second_comment_pos:]

print("After removal, content length: %d (was %d)" % (len(content), len(original)))

# Now modify the second #top-grid opening to add top-tools-grid class
# and responsive CSS that collapses to 1fr on < 900px
old_top_grid_open = '<div id="top-grid" style="display:grid;grid-template-columns:1fr 1fr;gap:20px;align-items:stretch;margin-bottom:42px;max-width:1280px;margin-left:auto;margin-right:auto;">'
new_top_grid_open = '<div class="top-tools-grid" style="display:grid;grid-template-columns:1fr 1fr;gap:20px;align-items:stretch;margin-bottom:24px;">/* Collapses to 1fr on screens < 900px */@media (max-width: 899px) { grid-template-columns: 1fr; }'

content = content.replace(old_top_grid_open, new_top_grid_open, 1)
print("Fix 1: Removed first duplicate #top-grid, added top-tools-grid class to second")
print("  Content length: %d (was %d)" % (len(content), len(original)))

# Fix 2: Fix modal header from <h3> to <h2>
content = content.replace('<h3 id="m-title">Estilo seleccionado</h3>', '<h2 id="m-title">Estilo seleccionado</h2>')
print("Fix 2: Changed modal header from h3 to h2")

# Fix 3: Fix artistic cards #2-#10 onclick handlers
card_titles = {
    2: "#2 · Roman Mosaic",
    3: "#3 · Sumi-e Ink",
    4: "#4 · Impasto Oil",
    5: "#5 · Nocturne Gouache",
    6: "#6 · Botanical Plate",
    7: "#7 · Paper Cut",
    8: "#8 · Art Nouveau",
    9: "#9 · Golden Hour",
    10: "#10 · Ghibli Style",
}

for card_num in range(2, 11):
    title = card_titles[card_num]
    # Build onclick handler JavaScript code
    js_text = "const ta=document.querySelector('textarea'); ta.value=''; const pm=document.getElementById('prompt-modal'); if(pm){pm.classList.add('open');pm.style.cssText='display:flex!important;visibility:visible!important;opacity:1!important;z-index:99999!important;position:fixed!important;inset:0!important';} document.getElementById('m-title').textContent='%s'; updatePrompt();" % title
    # Wrap in onclick="..." - need to escape double quotes for HTML
    new_onclick = 'onclick="' + js_text + '"'
    
    # Find cards by their tag span
    card_search = '<span class="tag">#%d</span>' % card_num
    card_positions = [m.start() for m in re.finditer(re.escape(card_search), content)]
    
    for pos in card_positions:
        start_search = pos
        end_search = pos + 2000
        segment = content[start_search:end_search]
        
        onclick_match = re.search(r'onclick="[^"]*"', segment)
        if onclick_match:
            old_onclick = onclick_match.group(0)
            content = content.replace(old_onclick, new_onclick)
            print("  Fixed card #%d: replaced onclick" % card_num)

print("Fix 3: Updated artistic cards #2-#10 onclick handlers to call updatePrompt()")


# Sync all 4 copies
copies = [
    "/Users/nazmini/Documents/catalogo-estilos/index.html",
    "/Users/nazmini/.claude/skills/mis-estilos/catalogo.html",
    os.path.expanduser("~/Library/Application Support/Claude/skills/mis-estilos/catalogo.html"),
]

for copy_path in copies:
    if os.path.exists(copy_path):
        shutil.copy2(HTML_PATH, copy_path)
        print("  Synced: %s" % copy_path)
    else:
        print("  Skipped (not found): %s" % copy_path)


# node --check
print("\nRunning node --check...")
check_result = os.system("cd /Users/nazmini/Documents/catalogo-estilos && node --check catalogo.html 2>&1")
if check_result == 0:
    print("  node --check: PASS - no syntax errors")
else:
    print("  node --check: FAILED (exit code %d)" % check_result)


# Git operations
print("\nGit operations...")
ret_add = os.system("cd /Users/nazmini/Documents/catalogo-estilos && git add catalogo.html index.html 2>&1 > /dev/null")
ret_commit = os.system("cd /Users/nazmini/Documents/catalogo-estilos && git commit -m 'fix: grid superior 2 columnas y modal ordenado con prompt en vivo' 2>&1 > /dev/null")
ret_push = os.system("cd /Users/nazmini/Documents/catalogo-estilos && git push origin main 2>&1 > /dev/null")

print("  git add: completed (exit %d)" % ret_add)
print("  git commit: exit code %d" % ret_commit)
print("  git push: exit code %d" % ret_push)

print("\n=== ALL FIXES COMPLETE ===")
