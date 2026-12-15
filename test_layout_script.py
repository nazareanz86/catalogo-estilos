import bs4

with open('/Users/nazmini/Documents/catalogo-estilos/catalogo.html', 'r', encoding='utf-8') as f:
    soup = bs4.BeautifulSoup(f.read(), 'html.parser')

print("Loaded HTML successfully")
