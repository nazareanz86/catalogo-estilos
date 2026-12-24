import re

# Read the HTML file
with open('/Users/nazmini/Documents/catalogo-estilos/catalogo.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the title element containing 'ESTILOS ARTÍSTICOS'
title_pattern = r'<div class="section-title"[^>]*>ESTILOS ARTÍSTICOS[^<]*</div>'
title_match = re.search(title_pattern, content)
if not title_match:
    # Try variations if exact match fails
    title_pattern = r'<div class="section-title"[^>]*>ESTILOS[^<]*</div>'
    title_match = re.search(title_pattern, content)
    if not title_match:
        print("Error: Could not locate 'ESTILOS ARTÍSTICOS' title element")
        exit(1)

title_start = title_match.start()
title_end = title_match.end()

# Find the grid container (id="grid-artisticos")
grid_pattern = r'<div class="grid"[^>]*id="grid-artisticos"[^>]*>'
grid_match = re.search(grid_pattern, content)
if not grid_match:
    print("Error: Could not locate grid container with id='grid-artisticos'")
    exit(1)

grid_start = grid_match.start()

# Reconstruct the content: remove title, insert before grid
new_content = content[:title_start] + content[title_end:grid_start] + title_match.group(0) + content[grid_start:]

# Write the modified content back
with open('/Users/nazmini/Documents/catalogo-estilos/catalogo.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Successfully moved ESTILOS ARTÍSTICOS title outside grid container")