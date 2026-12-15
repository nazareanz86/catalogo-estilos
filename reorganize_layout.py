#!/usr/bin/env python3
"""
Script para reorganizar el layout completo de catalogo.html e index.html
Siguiendo las especificaciones del usuario:
1. 2 columnas superiores: Escaner (izq) + Subtítulos con Font Combiner + miniaturas (der)
2. Grid compacto para cards #1-#10 (artísticos) y #11-#21 (explicativos)
"""

from bs4 import BeautifulSoup
import html
import re
import shutil
import os

def read_file(path):
    """Lee archivo y decodifica entidades HTML escapadas"""
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    content = html.unescape(content)
    return content

def write_file(path, content):
    """Escribe contenido a archivo HTML"""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✓ Written: {path}")

def create_modal_prompt():
    """Crea el modal de prompt según especificaciones"""
    return '''
<div id="prompt-modal" style="display:none;position:fixed;inset:0;background:rgba:0 0 0 0.8;justify-content:center;align-items:center;z-index:99999;border-radius:12px;max-width:90vw;max-height:85vh;overflow:auto;">
  <div class="modal-box" style="background:#0f172a;border:1px solid #334155;border-radius:16px;max-width:900px;width:90%;max-height:85vh;overflow:auto;box-shadow:0 25px 80px rgba(0,0,0,0.6);">
    <div class="modal-head" style="display:flex;align-items:center;justify-content:space-between;padding:16px 20px;border-bottom:1px solid #334155;">
      <h3 id="m-title" style="font-size:16px;font-weight:800;color:#f8fafc">Título del Prompt</h3>
      <button class="close-btn" onclick="const pm=document.getElementById('prompt-modal'); if(pm){pm.style.display='none';pm.classList.remove('open');}" style="background:none;border:none;color:#94a3b8;font-size:22px;cursor:pointer;padding:0 8px">&times;</button>
    </div>
    <div id="modal-body" style="padding:20px">
      <div style="font-family:'Brush Script MT',cursive;font-style:italic;font-weight:400;font-size:20px;color:#fff;margin-bottom:6px;text-align:center">Amazing</div>
      <div style="font-family:Impact,sans-serif;font-style:normal;font-weight:900;font-size:26px;color:#ffe600;text-align:center">GRACE</div>
      <div style="font-size:11px;color:#94a3b8;margin-top:6px;text-align:center">GEORGIA + IMPACT</div>
    </div>
  </div>
</div>'''

def reorganize_catalogo(filepath):
    """Reorganiza el layout del archivo catalogo.html"""

    content = read_file(filepath)
    soup = BeautifulSoup(content, 'html.parser')

    # ========================================
    # PASO 1: Eliminar estructuras duplicadas y conflictivas
    # ========================================

    # Eliminar la sección combo-col que está mal anidada (del script anterior)
    combo_col = soup.find('div', {'id': 'combo-col'})
    if combo_col:
        combo_col.decompose()
        print("✓ Removed duplicate combo-col section")

    # Eliminar el segundo h2 "Estilos Artísticos" (el duplicado)
    h2_artisticos_elements = soup.find_all('h2', string=lambda t: t and 'Artísticos' in t and 'Viral' not in t)
    for i, h2 in enumerate(h2_artisticos_elements):
        if i > 0:  # Mantener solo el primero
            h2.decompose()
            print("✓ Removed duplicate h2 Estilos Artísticos")

    # Eliminar el segundo grid-artisticos (el que está vacío o con contenido duplicado)
    grid_artisticos_elements = soup.find_all(id='grid-artisticos')
    for i, grid in enumerate(grid_artisticos_elements):
        if i > 0:
            grid.decompose()
            print("✓ Removed duplicate/empty grid-artisticos")

    # ========================================
    # PASO 2: Buscar tarjetas de estilos sueltas
    # ========================================

    # Encontrar cards sueltas (fuera de grids)
    all_cards = soup.find_all('div', class_='card')

    subtitulo_cards = []
    style_cards_artisticos = []
    style_cards_explicativos = []

    for card in all_cards:
        preview = card.find('div', class_='preview')
        if preview:
            tag = preview.find('span', class_='tag')
            if tag:
                tag_text = tag.get_text()
                if tag_text in ['#0', '#01', '#02']:
                    subtitulo_cards.append(card)
                try:
                    num = int(tag_text.replace('#', ''))
                    if 1 <= num <= 10:
                        style_cards_artisticos.append(card)
                    elif 11 <= num <= 21:
                        style_cards_explicativos.append(card)
                except ValueError:
                    pass

    print(f"Found {len(subtitulo_cards)} subtitulo cards, {len(style_cards_artisticos)} artistico cards, {len(style_cards_explicativos)} explicativo cards")

    # ========================================
    # PASO 3: Limpiar estructura de font-combo-panel existente
    # ========================================

    # Eliminar instancias duplicadas del font-combo-panel que están fuera del col-subtitulos
    font_combos_outside = soup.find_all(id='font-combo-panel')
    for combo in font_combos_outside:
        # Verificar si no es hijo de col-subtitulos
        parent = combo.parent
        while parent:
            if parent.get('id') == 'col-subtitulos':
                break
            parent = parent.parent
        else:
            # No es hijo de col-subtitulos, eliminar
            combo.decompose()
            print("✓ Removed duplicate font-combo-panel")

    # ========================================
    # PASO 4: Ajustar CSS existente
    # ========================================

    # Encontrar y ajustar las reglas CSS existentes
    style_tag = soup.find('style')
    if style_tag:
        css = style_tag.string
        # Agregar reglas para tarjetas más compactas
        new_css = css + """
  .card-artistico,.card-explicativo{height:auto;min-height:160px}
  .card-artistico .preview,.card-explicativo .preview{height:120px}
"""
        style_tag.string = new_css

    # ========================================
    # PASO 5: Reorganizar el grid superior
    # ========================================

    # El grid ya existe con la estructura correcta, verificar que esté bien
    top_tools = soup.select_one('.top-tools-grid')

    if top_tools:
        # Verificar estilos del grid
        top_tools['style'] = 'display: grid !important; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) !important; gap: 20px !important; align-items: start !important; margin-bottom: 24px;'

        col_escaner = top_tools.find('div', id='col-escaner')
        col_subtitulos = top_tools.find('div', id='col-subtitulos')

        if col_escaner:
            col_escaner['style'] = 'min-width: 0;'
        if col_subtitulos:
            col_subtitulos['style'] = 'display: flex; flex-direction: column; gap: 16px;'

    # ========================================
    # PASO 6: Ajustar selectores de fuentes a 2x2
    # ========================================

    # Buscar divs con selectores de fuentes y cambiar a 2x2
    for selector_div in soup.select('div[style*="font-selector"]'):
        style = selector_div.get('style', '')
        if 'grid-template-columns' in style and '4,' in style:
            new_style = style.replace('grid-template-columns:repeat(4,1fr)', 'grid-template-columns:repeat(2,1fr)')
            new_style = new_style.replace('grid-template-columns: repeat(4, 1fr)', 'grid-template-columns: repeat(2, 1fr)')
            selector_div['style'] = new_style
            print("✓ Changed font selectors from 4-column to 2x2 grid")

    # ========================================
    # PASO 7: Asegurar que las tarjetas de estilos estén en sus grids correctos
    # ========================================

    # Buscar grid-artisticos y agregar cards #1-#10
    grid_artisticos = soup.find('div', id='grid-artisticos')
    grid_explicativos = soup.find('div', id='grid-explicativos')

    # Si grid-explicativos no existe, crearlo
    if not grid_explicativos:
        # Buscar el heading "Estilos de Video Explicativo"
        h2_explicativo = soup.find('h2', string=lambda t: t and 'Explicativo' in t)
        if h2_explicativo:
            grid_explicativos = soup.new_tag('div', **{
                'id': 'grid-explicativos',
                'style': 'display: grid !important; grid-template-columns: repeat(auto-fill, minmax(195px, 1fr)) !important; gap: 14px !important; width: 100% !important;'
            })
            h2_explicativo.insert_after(grid_explicativos)
            print("✓ Created grid-explicativos container")

    # Reorganizar cards #11-#21 en grid-explicativos
    if grid_explicativos:
        for card in style_cards_explicativos:
            grid_explicativos.append(card)
            tag = card.find('span', class_='tag')
            if tag:
                print(f"  ✓ Moved card {tag.get_text()} to grid-explicativos")

    # Agregar cards #1-#10 al grid-artisticos
    if grid_artisticos:
        for card in style_cards_artisticos:
            grid_artisticos.append(card)
            tag = card.find('span', class_='tag')
            if tag:
                print(f"  ✓ Moved card {tag.get_text()} to grid-artisticos")

    # ========================================
    # PASO 8: Ajustar estilos de tarjetas para ser compactos
    # ========================================

    if grid_artisticos:
        for card in grid_artisticos.find_all('div', class_='card'):
            preview = card.find('div', class_='preview')
            if preview:
                style = preview.get('style', '')
                if 'height: 132px' in style:
                    preview['style'] = style.replace('height: 132px', 'height: 120px')

    if grid_explicativos:
        for card in grid_explicativos.find_all('div', class_='card'):
            preview = card.find('div', class_='preview')
            if preview:
                style = preview.get('style', '')
                if 'height: 132px' in style:
                    preview['style'] = style.replace('height: 132px', 'height: 120px')

    # ========================================
    # PASO 9: Asegurar que grid-artisticos tenga el estilo correcto
    # ========================================

    if grid_artisticos:
        current_style = grid_artisticos.get('style', '')
        if 'minmax(195px, 1fr)' not in current_style:
            grid_artisticos['style'] = 'display: grid !important; grid-template-columns: repeat(auto-fill, minmax(195px, 1fr)) !important; gap: 14px !important; width: 100% !important;'
            print("✓ Fixed grid-artisticos style to minmax(195px, 1fr)")

    # ========================================
    # PASO 10: Asegurar grid-explicativos tenga el estilo correcto
    # ========================================

    if grid_explicativos:
        current_style = grid_explicativos.get('style', '')
        if 'minmax(195px, 1fr)' not in current_style:
            grid_explicativos['style'] = 'display: grid !important; grid-template-columns: repeat(auto-fill, minmax(195px, 1fr)) !important; gap: 14px !important; width: 100% !important;'
            print("✓ Fixed grid-explicativos style to minmax(195px, 1fr)")

    # ========================================
    # PASO 11: Limpiar elementos vacíos
    # ========================================

    # Eliminar divs vacíos
    for div in soup.find_all('div'):
        children = [c for c in div.children if c.name is not None or (hasattr(c, 'name') and c.name != 'br')]
        if not children and not div.get('style'):
            # No tiene contenido ni estilo, podría estar vacío
            pass  # Cuidado con eliminar divs vacíos que tienen estilo

    # ========================================
    # PASO 12: Guardar archivo modificado
    # ========================================

    output = str(soup)
    write_file(filepath, output)

    print(f"\n✓ Layout reorganizado completado para {filepath}")

def main():
    files_to_process = [
        '/Users/nazmini/Documents/catalogo-estilos/catalogo.html',
        '/Users/nazmini/Documents/catalogo-estilos/index.html'
    ]

    for filepath in files_to_process:
        if os.path.exists(filepath):
            print(f"\n{'='*60}")
            print(f"Procesando: {filepath}")
            print('='*60)
            reorganize_catalogo(filepath)
        else:
            print(f"⚠ {filepath} no existe, saltando")

    print("\n" + "="*60)
    print("✓ Reorganización completada")
    print("="*60)

if __name__ == '__main__':
    main()