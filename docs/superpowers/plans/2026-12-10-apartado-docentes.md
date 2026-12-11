# Apartado «Docentes» con retratos — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Un tipo de apartado `docentes` que presenta a cada docente con su retrato, su nombre y
sus proyectos, nítido en el PDF y legible en el celular.

**Architecture:** Modelos `Docente` y `SeccionDocentes` en `modelo.py`; plantilla
`_docentes.html.j2`; estilos en `estilo.css`; el aviso de fotos pequeñas usa un mínimo menor para
los retratos. Mismo camino que el apartado `sistema`.

**Tech Stack:** Python 3.13, pydantic v2, Jinja2, Playwright (pruebas de navegador), Pillow.

**Spec:** `docs/superpowers/specs/2026-12-10-apartado-docentes-design.md`.

## Global Constraints

- Todo en español. Sin commits hasta que el usuario los pida. El código va al PR 1
  (`feat/web-responsiva`); el contenido del Vol. 8, al PR 2 (`contenido/vol-8`).
- `ANCHO_MINIMO_RETRATO = 400` px; las demás fotos siguen con `ANCHO_MINIMO = 1000`.
- Retrato 4:5; tres columnas en pantalla ancha y al imprimir, dos en el celular (< 700 px).
- El apartado del Vol. 8 cabe en una hoja A4 (`offsetHeight <= pdf._ALTO_UTIL_PX`).
- Ningún texto visible de menos de 12 px en el celular (`_TEXTOS_CHICOS`).
- `test_la_impresion_no_cambia` sigue pasando: la edición de prueba no usa `docentes`.
- Antes de terminar: `ruff format`, `ruff check` y `pytest` con `BOLETIN_CHROMIUM`.

## Review Focus

1. **Docente sin foto:** baldosa con sus iniciales, nunca una imagen rota. → Tarea 2,
   `test_docente_sin_foto_muestra_iniciales`.
2. **Apartado recién creado** (sin docentes): queda pendiente y no dibuja la grilla. → Tareas 1 y 2.
3. **Texto con `<` o `&`** en nombre, proyecto o introducción: sale escapado. → Tarea 2.
4. **Foto nombrada que no está en `fotos/`:** la revisión de fotos faltantes ya la atrapa, siempre
   que `nombres_de_fotos` las devuelva. → Tarea 1, `test_docentes_nombran_sus_fotos`.
5. **Nombre o proyecto largo en el celular:** no desborda la ficha. → Tarea 2, prueba de navegador.

---

### Task 1: Modelo del apartado y aviso de retratos

**Files:**
- Modify: `src/boletin_semestral/modelo.py`, `src/boletin_semestral/fotos.py`,
  `src/boletin_semestral/armado.py`
- Test: `tests/conftest.py`, `tests/test_semestral_modelo.py`, `tests/test_semestral_fotos.py`

**Interfaces:**
- Produces: `TIPOS_DE_SECCION` incluye `"docentes"`;
  `class Docente(_Modelo): nombre: str; foto: str | None = None; proyectos: list[str] = []`;
  `class SeccionDocentes(_Seccion): tipo: Literal["docentes"]; introduccion: str = ""; docentes: list[Docente] = []`
  (`tiene_contenido` = hay docentes; `nombres_de_fotos` = sus fotos), sumada a la unión `Seccion`;
  `fotos_de_retrato(edicion: Edicion) -> list[str]`;
  `pequenas(carpeta_fotos: Path, nombres: list[str], retratos: Collection[str] = ()) -> list[str]`.
- En `conftest.py`: `DOCENTES` (tres docentes, uno sin foto, con fotos `docente-uno.jpg` y
  `docente-dos.jpg` creadas por `edicion_con_docentes`) y
  `edicion_con_docentes(carpeta_edicion, docentes=None) -> Edicion`, que la agrega como 07.

- [ ] **Step 1: Pruebas que fallan**
  - `test_docentes_validos_no_tienen_pendientes`: `pendientes(edicion_con_docentes(...)) == []`.
  - `test_docentes_vacio_queda_pendiente`: sin `docentes`, un pendiente «Sin contenido» en el 07.
  - `test_docentes_nombran_sus_fotos`: `docente-uno.jpg` y `docente-dos.jpg` están en
    `fotos_nombradas(...)` y `fotos_de_retrato(...) == ["docente-uno.jpg", "docente-dos.jpg"]`.
  - `test_pequenas_usa_otro_minimo_para_retratos`: con fotos de 500 y 300 px,
    `pequenas(c, ["r500.jpg", "r300.jpg", "f500.jpg"], retratos={"r500.jpg", "r300.jpg"}) == ["r300.jpg", "f500.jpg"]`.
- [ ] **Step 2:** `uv run pytest -k "docentes or retratos"`: fallan.
- [ ] **Step 3:** Implementar las interfaces; `armado.armar` pasa `fotos_de_retrato(edicion)` a
  `pequenas`.
- [ ] **Step 4:** Las cuatro pasan y `test_semestral_edicion.py` sigue verde.

### Task 2: Plantilla y estilos

**Files:**
- Create: `src/boletin_semestral/plantillas/_docentes.html.j2`
- Modify: `src/boletin_semestral/estaticos/estilo.css`
- Test: `tests/test_semestral_render.py`, `tests/test_semestral_web.py`

**Interfaces:**
- Consumes: `SeccionDocentes`, `edicion_con_docentes`, `DOCENTES` (Tarea 1).
- Marcado: `p.docentes__intro` (si hay introducción); `ul.docentes > li.docente` con
  `img.docente__foto` (`alt=""`: el nombre va al lado) o `span.docente__iniciales`;
  `h3.docente__nombre`; `ul.docente__proyectos > li` por proyecto. Sin docentes, no hay `ul.docentes`.

- [ ] **Step 1: Pruebas que fallan**
  - `test_docentes_dibuja_cada_ficha`: `#seccion-07.seccion--docentes`, 3 `.docente`, nombres en
    orden, proyectos de cada ficha y `src="fotos/docente-uno.jpg"`.
  - `test_docente_sin_foto_muestra_iniciales`: «José Alfredo Ramírez» sin foto → `.docente__iniciales`
    con texto `JR` y ningún `img` en esa ficha.
  - `test_docentes_vacio_no_dibuja_la_grilla`: hay `.pendiente` y no hay `.docentes`.
  - `test_docentes_escapa_el_texto`: `A & B <script>` sale como `A &amp; B &lt;script&gt;`.
  - `test_docentes_en_celular_no_se_desborda` (390 × 844, ancla `#seccion-07`): `_SIN_DESBORDE`,
    `_TEXTOS_CHICOS == []`, sin errores; la grilla tiene 2 columnas.
  - `test_docentes_caben_en_una_hoja_al_imprimir`: seis docentes con dos proyectos largos cada uno;
    `offsetHeight` del 07 `<= pdf._ALTO_UTIL_PX`.
- [ ] **Step 2:** Las seis fallan.
- [ ] **Step 3:** Plantilla y CSS. Retrato `aspect-ratio: 4 / 5; object-fit: cover`, radio 14 px;
  nombre azul, proyectos rojos a 0,8 rem como `.proyecto__meta`; iniciales en Kaushan blanca sobre
  azul.
- [ ] **Step 4:** Toda la suite pasa, incluida `test_la_impresion_no_cambia`.

### Task 3: Contenido del Vol. 8 y documentación

**Files:**
- Create: `datos/semestral/2026-2/fotos/docente-*.jpg` (seis)
- Modify: `datos/semestral/2026-2/edicion.toml`, `docs/manual-boletin-semestral.md`,
  `docs/superpowers/specs/2026-11-11-boletin-semestral-design.md`

- [ ] **Step 1:** Recortar los seis retratos a 4:5, hasta los hombros y con los ojos al 40 % del
  alto; guardarlos sin EXIF. Revisar la hoja de recortes antes de seguir.
- [ ] **Step 2:** Apartado 12 → `tipo = "docentes"` con los seis, en el orden de los Proyectos 2027
  y con los nombres oficiales de los proyectos. En las fichas de 2027, «economía popular» suma a
  Mónica Vásquez y José Alfredo Ramírez, y «avifauna» a Mónica Vásquez.
- [ ] **Step 3:** Manual: ejemplo del tipo `docentes`, «siete» → «ocho» tipos y la fila del error;
  spec original: fila del tipo en su tabla.
- [ ] **Step 4:** `salida/armar_local.py armar 2026-2`: dos pendientes (nucleares y videos), el
  apartado no sale entre los de más de una página y solo la foto de Jhon Gil Morales Díaz se avisa
  como pequeña. Capturas a 1440 y 390 px.
