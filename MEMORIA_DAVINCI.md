---
name: catalogo-4-tab-navegacion
description: Implementación completa de navegación por 4 pestañas con Chat Claude integrado

**Por qué:** Navegación fluida entre módulos y acceso remoto a Claude desde el catálogo.
**Cómo aplicar:** Verificar con agent-browser que las 4 pestañas cambien correctamente, el bridge responda en http://127.0.0.1:8765, y los endpoints de chat (POST/GET/CLEAR) funcionen. Además: ejecutar `python3 ~/.claude/skills/founderz-davinci/scripts/colocar_canvas_founderz.py "<Nombre del Maestro>"` para procesar los canvas de cada lección.

## Verificaciones completadas
- ✅ 4 pestañas visibles en UI (Estilos HyperFrames, AutoCaptions DaVinci, SFX Deck, Chat Claude)
- ✅ Bridge escuchando en 0.0.0.0:8765, acepta conexiones desde 127.0.0.1 y Tailscale 100.64.0/10
- ✅ Endpoints API de chat probados:
  - GET /api/claude-chat/history → {"ok": true, "historial": []}
  - POST /api/claude-chat → {"ok": true, "started": true}
  - POST /api/claude-chat/clear → {"ok": true, "cleared": true}
- ✅ SFX Deck indexa 5216 sonidos, clasificados en 3 categorías (textos, transiciones, soundtracks)
- ✅ AutoCaptions DaVinci tab verificada: header "★ Favoritos AutoCaptions (N)", 14 template cards en grid, controles de modo/orientación, star toggle favoritos y botón filtrarFavoritosAC
- ✅ Hook ntfy con delay de 6 segundos y verificación de estado antes de notificar
- ✅ Captura de pantalla con agent-browser confirma diseño compacto en 3 pestañas (Estilos HyperFrames, AutoCaptions DaVinci, SFX Deck) a 390x844px.
- ✅ Script `colocar_canvas_founderz.py` ejecuta OCR en canvas y genera slides válidos (63 slides de 70 canvas para "Alby Ojeda")

CRITICAL RULE / REGLA OBLIGATORIA: Always respond, explain, summarize, and report progress strictly in Spanish (español), never in English, even in new terminal sessions.

[[chat-claude-tab]]
[[catalogo-bridge]]## Regla crítica de CompositeMode en subtítulos BigDeal Estate
- **CompositeMode siempre Normal (0):** Al generar subtítulos estilo BigDeal Estate, el script debe SIEMPRE forzar `SetProperty("CompositeMode", 0)` (modo Normal) en cada clip de Text+, nunca modos 14 (Plus) u otros modos de mezcla de capa. Esto asegura que el texto sea 100 % visible sobre cualquier fondo de línea de tiempo.
- **Sin Alpha2, ni ElementShape2, ni knockout interno:** Los Text+ deben usar los parámetros normales de relleno (Alpha1 = 1.0) y sombra/contorno negro estándar del template BigDeal Subtitulos para que ambas capas (V12 y V13) se vean siempre 100 % nítidas en pantalla (con sus colores #FFD400 / #FF2E2E / #FFFFFF y sus posiciones Y separadas sin solaparse). **No se aplica knockout interno** - se deja el efecto de sombra/contorno del template original.
- **Sin comas ni puntos sueltos:** Eliminar comas y puntos sueltos en pantalla, conservando únicamente puntos de miles en cifras (ej. `50.000 €`), agrupando 3-4 palabras cuando son cortas y alternando alineaciones aleatorias centradas.
