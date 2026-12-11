# PDF sin páginas a medio llenar — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Que el PDF no tenga hojas casi vacías: mosaico de fotos, apartados que comparten hoja,
editorial y contraportada compuestas.

**Architecture:** Casi todo es CSS de impresión en `estilo.css`; campo `Editorial.cita` en
`modelo.py`; plantillas de editorial y contraportada; constante `SITIO` en `render.py`.

**Tech Stack:** Python 3.13, pydantic v2, Jinja2, Playwright (PDF y pruebas), segno (QR).

**Spec:** `docs/superpowers/specs/2026-12-10-pdf-sin-huecos-design.md`.

## Global Constraints

- Todo en español. Sin commits hasta que el usuario los pida. Código → PR 1; contenido → PR 2.
- La web no cambia, salvo la cita de la editorial.
- `SITIO = "https://jsua3.github.io/Boletin/"`; la edición vive en `SITIO + "vol-N/"`.
- La referencia de `test_la_impresion_no_cambia` se reescribe con `BOLETIN_LINEA_BASE=1` al final,
  después de mirar el PDF.

## Review Focus

1. **Apartado más largo que una hoja:** se sigue partiendo sin romper nada (no hay hoja en blanco
   antes). → Tarea 1, `test_apartado_que_no_cabe_empieza_hoja_nueva`.
2. **Texto con una sola foto secundaria:** el mosaico no deja un hueco raro. → Tarea 1.
3. **Editorial sin cita o con un solo párrafo:** sale igual que antes. → Tarea 2.
4. **Contraportada con foto:** queda como antes, con su foto arriba. → Tarea 2.
5. **Cita con `<` o `&`:** sale escapada. → Tarea 2.

---

### Task 1: Mosaico y hoja compartida

**Files:** Modify `src/boletin_semestral/estaticos/estilo.css`; Test `tests/test_semestral_web.py`.

- [ ] **Step 1: Pruebas que fallan** (con un ayudante `_paginas(pagina) -> int` que imprime con
  `pdf._MARGENES`, A4, y cuenta `/Type /Page`):
  - `test_mosaico_pone_las_fotos_arriba_y_juntas`: en impresión, la sección de texto con tres
    fotos tiene `.fotos-par` a la derecha de `.foto-principal` y con el mismo borde de arriba (±2 px),
    y el texto debajo de las dos.
  - `test_apartado_corto_comparte_hoja`: agregar al final un apartado de proyectos corto, después
    de otro corto, no suma hoja.
  - `test_apartado_que_no_cabe_empieza_hoja_nueva`: agregar un apartado que no cabe en lo que queda
    sí suma una hoja, y su título no queda partido de su contenido.
- [ ] **Step 2:** Fallan las tres (la tercera puede pasar ya: documenta por qué).
- [ ] **Step 3:** CSS de impresión: `.pagina.seccion { break-before: auto; break-inside: avoid; }`
  con margen arriba que se trunca en el salto; portada, editorial y contraportada con
  `break-before: page`; mosaico con `grid-template-columns: 2fr 1fr`.
- [ ] **Step 4:** Pasan, y la suite sigue verde salvo `test_la_impresion_no_cambia` (se reescribe
  en la Tarea 3).

### Task 2: Editorial y contraportada

**Files:** Modify `modelo.py` (`Editorial.cita: str = ""`), `render.py` (`SITIO`), plantillas de
editorial y contraportada, `estilo.css`; Test `tests/test_semestral_render.py`,
`tests/test_semestral_web.py`.

- [ ] **Step 1: Pruebas que fallan**
  - `test_editorial_lleva_la_cita_despues_del_primer_parrafo`: `blockquote.editorial__cita` es el
    hermano siguiente del primer `p` del cuerpo.
  - `test_editorial_sin_cita_no_dibuja_la_cita`.
  - `test_cita_escapa_el_texto`.
  - `test_contraportada_lleva_enlace_y_qr`: un bloque `.solo-impresion` con
    `https://jsua3.github.io/Boletin/vol-8/` como texto y un `svg`.
  - `test_contraportada_sin_foto_baja_al_pie` (navegador, impresión): el borde de abajo de
    `.contraportada__cuerpo` queda a menos de 40 px del alto útil de la hoja.
- [ ] **Step 2:** Fallan.
- [ ] **Step 3:** Implementar; `SITIO` llega a las plantillas como variable de contexto.
- [ ] **Step 4:** Pasan.

### Task 3: Vol. 8, referencia de impresión y revisión del PDF

- [ ] **Step 1:** TOML: mover «Proyectos para 2027» y «Vinculación de docentes» detrás de
  «Proyectos que transforman»; `cita = "La ingeniería se demuestra en el territorio."`; manual con
  el campo `cita`.
- [ ] **Step 2:** `armar_local`: 13 páginas, sin «Secciones de más de una página» salvo por diseño;
  hojas de contacto revisadas una por una.
- [ ] **Step 3:** `BOLETIN_LINEA_BASE=1` para reescribir la referencia; suite completa verde.
