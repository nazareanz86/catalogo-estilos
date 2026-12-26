---
name: subtitulos-bigdeal-estate-davinci
description: Genera subtítulos virales estilo BigDeal Estate en DaVinci Resolve Studio duplicando los 2 moldes Fusion Title (Text+) de Video 3 desde ST1, agrupando casi palabra por palabra (conectores cortos, fechas y números con unidad), con zonas seguras de Meta y castellano de España.
---

# Subtítulos BigDeal Estate para DaVinci Resolve

## Reglas obligatorias
1. Bloquear todas las pistas de vídeo excepto `Video 3` y todas las pistas de audio antes de editar.
2. No usar `InsertFusionTitleIntoTimeline`; insertar solo con `AppendToTimeline` en `trackIndex: 3` usando `recordFrame`.
3. Clonar los 2 moldes `Fusion Title - Text+` de `Video 3` con `comp.Save(...)` e `ImportFusionComp(...)` para conservar `word fade up` y `Poppins Bold`.
4. Agrupar casi palabra por palabra uniendo conectores cortos (`y`, `e`, `o`, `u`, `de`, `del`, `al`, `a`, `en`, `la`, `las`, `el`, `los`, `un`, `una`, `que`, `con`, `por`, `para`, `se`, `te`, `me`, `le`, `nos`, `su`, `tu`, `mi`, `sin`, `no`, `hasta`, `desde`), fechas (`29 de julio`) y cifras con unidad (`50.000 €`, `10 %`).
5. Mantener `Center.Y` dentro de `[0.38, 0.82]` (14 % superior y 35 % inferior libres para Meta), aplicar énfasis amarillo `#FFD400` en cifras/fechas y rojo `#FF2E2E` en palabras clave, y revisar ortografía en castellano de España (`Cómprate`, `BigDeal Estate`, `prelanzamiento`, `WhatsApp`).

## Ejecución
python3 ~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py
Opciones: --mayus (todo en mayúsculas) y --sin-viral (sin pop-in ni cambio de color).

5. **Sin comas ni puntos:** eliminar comas y puntos sueltos en pantalla (conservando únicamente puntos de miles en cifras como `50.000 €`), agrupando 3–4 palabras cuando son cortas y alternando alineaciones aleatorias centradas.

## Ejecución directa
Ejecuta siempre directamente `python3 ~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py` sin sondas previas con `python3 -c`.

- Plantilla fija de `subtitulos-bigdeal-estate-davinci`: usar siempre el clip `BigDeal Subtitulos` ubicado en `Bandejas compartidas -> Principal -> Textos Virales` dentro de DaVinci Resolve Studio.

- Plantilla fija de `subtitulos-bigdeal-estate-davinci`: tomar siempre el clip `BigDeal Subtitulos` desde `Principal -> Master` (o `Bandejas compartidas -> Principal -> Textos Virales`) y ejecutar directamente `python3 ~/.claude/skills/subtitulos-bigdeal-estate-davinci/scripts/subtitulos_bigdeal_estate_davinci.py` sin sondas previas.


## Regla de Trazo Invisible / Knockout (Solo en Textos que se Solapen)
- **Activación condicional**: Aplica este efecto **únicamente** cuando dos palabras o líneas se solapen verticalmente (interlineado compacto `< 0.95` o palabra destacada montada sobre otra). Si las líneas van separadas, **no** se aplica.
- **Implementación HTML/HyperFrames (`davinci-alpha`)**: Usa una máscara SVG `<mask>` con `<rect fill="white"/>` y la palabra frontal duplicada en `<text fill="black" stroke="black" stroke-width="{koWidth}" stroke-linejoin="round"/>` para perforar de forma 100% transparente la línea superior dejando ver el video real de fondo.
- **Implementación DaVinci Resolve (`Text+`)**: Usa `--knockout-width=10` (configurable de `2` a `28` px) para activar el contorno invisible solo en los bloques donde `abs(yg - yp)` indique solape vertical.
Regla permanente de sonidos:
- Sonidos aleatorios para aparición de textos/subtítulos: usar exclusivamente /Volumes/Generadores/Generadores/Sonidos/SFX/Sonidos para textos/ (escanear en vivo cada vez porque se actualiza continuamente, ignorar .* / ._* , elegir aleatoriamente sin repetir dos seguidos, insertar en pista A2/A3 a -12 dB sin tocar A1).
- Efectos de sonido especiales: usar /Volumes/Generadores/Generadores/Sonidos/SFX/ y /Volumes/Generadores/Generadores/Sonidos/Transiciones/.
- Fondos musicales: usar /Volumes/Generadores/Generadores/Sonidos/Soundtrack/.

## Actualización Calibración 16:9 / 9:16, Cursivas y Salidas Dinámicas
- **Detección Automática Horizontal vs Vertical:** En timelines horizontales (`width > height`), escalar `size` (`0.62x` grande / `0.68x` pequeño) con interlineado compacto (`0.044` normal y `0.032` roce sutil en ~30% de bloques); en vertical (`9:16`) conservar proporciones originales.
- **Acento Cursivo Editorial:** Aplicar `Snell Roundhand` (`Regular`, `Title Case`, `1.15x`) en ~20% de palabras clave de una sola palabra (nunca en todo mayúsculas).
- **Continuidad y Salidas Animadas (últimos 6 frames):** Estirar cada bloque hasta `next_ini - 1` (sin pausas negras) y animar salida rotando `dissolve`, `blur` (`Softness1`), `slide_up`, `slide_down`, `slide_left` y `slide_right`.

## Actualización de Carpeta `Subtitulos` y Auto-importación `.drb` (2026-12-26)
- El script `scripts/subtitulos_bigdeal_estate_davinci.py` crea o reutiliza automáticamente la bandeja `Subtitulos` en el Media Pool e importa `presets_fusion/Textos_Virales.drb` mediante `mp.ImportFolderFromFile(...)` si `BigDeal Subtitulos` no existe en `Master`.
- Nunca usar `InsertFusionTitleIntoTimeline("Text+")` en bucle en `V1`; insertar siempre con `mp.AppendToTimeline` y `recordFrame` en pistas superiores libres, filtrando `c.GetClipProperty("Type") != "Timeline"` y re-obteniendo `mp = proj.GetMediaPool()`.
