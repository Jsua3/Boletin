# Apartado «Sistema de proyección social» nativo — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Un tipo de apartado `sistema` que dibuja la infografía del sistema con el diseño del
boletín (iconos, tarjetas, colores), nítido en el PDF y legible en el celular.

**Architecture:** Modelo pydantic `SeccionSistema` + plantilla `_sistema.html.j2` + macro de
iconos SVG en línea `_iconos.html.j2` + estilos en `estilo.css` copiados de la maqueta v2
(`salida/maqueta-sistema/index.html`).

**Spec:** `docs/superpowers/specs/2026-12-09-infografia-sistema-design.md`.

## Global Constraints

- Todo en español. Rama `feat/web-responsiva`. Sin commits hasta que el usuario los pida.
- Catálogo de iconos: `diana`, `enlace`, `personas`, `grafica`, `hoja`, `chip`, `arbol`,
  `bombillo`, `libro`, `egresado`, `lupa`, `lista`, `caja`, `barras`, `medalla`.
- El apartado del Vol. 8 cabe en una hoja A4 al imprimir.
- `test_la_impresion_no_cambia` sigue pasando: la edición de prueba no usa `sistema`.
- Antes de terminar: `ruff format`, `ruff check` y `pytest` con `BOLETIN_CHROMIUM`.

## Review Focus

1. **Nombre de icono mal escrito:** error con la lista de nombres válidos, no un traceback.
   → Tarea 1, `test_icono_desconocido_dice_los_validos`.
2. **Apartado sistema recién creado por `nueva`** (todo vacío): sale como pendiente y no rompe
   la página. → Tarea 2, `test_sistema_vacio_no_dibuja_bloques`.
3. **Texto con `<` o `&`** en cualquier campo: sale escapado. → Tarea 2,
   `test_sistema_escapa_el_texto`.

---

### Task 1: Modelo

**Files:** `src/boletin_semestral/modelo.py`, `src/boletin_semestral/edicion.py`,
`tests/test_semestral_modelo.py`

**Produces:** `ICONOS` (tupla), `Elemento(nombre, icono)`, `Paso(nombre, texto, icono)`,
`Linea(codigo, nombre)`, `Eje(numero, nombre, icono, lineas)`, `Producto(nombre, icono, items)`,
`SeccionSistema` con `objetivo`, `pdi`, `ejes`, `sublineas`, `metodologia`, `teoria_del_cambio`,
`evaluacion` y `productos`. `sublineas` y `teoria_del_cambio` aceptan textos o
`{ nombre, icono }`. `tiene_contenido()`: objetivo y al menos un eje. `"sistema"` entra en
`TIPOS_DE_SECCION`. `_explicar` traduce `literal_error` a «… usa uno de estos: …».

- [ ] Pruebas que fallan: `test_sistema_valido_no_tiene_pendientes`,
  `test_sistema_sin_ejes_queda_pendiente`, `test_sistema_acepta_textos_o_fichas`,
  `test_icono_desconocido_dice_los_validos`.
- [ ] Implementar y ver pasar la suite.

### Task 2: Plantilla, iconos y estilos

**Files:** `plantillas/_sistema.html.j2`, `plantillas/_iconos.html.j2`, `estaticos/estilo.css`,
`tests/test_semestral_render.py`, `tests/test_semestral_web.py`

- [ ] Pruebas que fallan:
  - render: `test_sistema_dibuja_cada_bloque` (3 pasos, 3 ejes con sus códigos, 4 sublíneas,
    5 pasos del cambio, 2 productos, un `svg.icono` por cada icono pedido),
    `test_sistema_vacio_no_dibuja_bloques`, `test_sistema_escapa_el_texto`;
  - navegador: `test_sistema_en_celular_no_se_desborda` (390 px),
    `test_sistema_cabe_en_una_hoja_al_imprimir`.
- [ ] Implementar con el marcado y el CSS de la maqueta v2; ver pasar la suite, incluida
  `test_la_impresion_no_cambia`.

### Task 3: Contenido del Vol. 8 y documentación

- [ ] `datos/semestral/2026-2/edicion.toml`: el apartado Sistema pasa a `tipo = "sistema"` con
  el contenido del Vol. 7; se borra `fotos/sistema-proyeccion-social.png`.
- [ ] Manual: ejemplo del tipo `sistema` y lista de iconos. Spec original: el tipo en su tabla.
- [ ] `semestral armar 2026-2`: 3 pendientes, el Sistema en una página; capturas a 1440 y 390 px.
