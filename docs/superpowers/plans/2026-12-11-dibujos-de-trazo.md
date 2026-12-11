# Dibujos de trazo — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Catálogo de dibujos de trazo y campo `dibujo` en apartados, cifras y proyectos, más el
subrayado de títulos y el paisaje de la contraportada.

**Spec:** `docs/superpowers/specs/2026-12-11-dibujos-de-trazo-design.md`.

## Global Constraints

- Todo en español; sin commits hasta que el usuario los pida.
- Solo azul `#143D68`, rojo `#BD1822` y azul claro `#9DB7D6` (en la web, sobre azul: blanco y el
  rosado de la marca).
- Nada se monta: los dibujos de las cifras no tapan el número ni el texto en ningún ancho.
- El PDF del Vol. 8 sigue en 12 páginas; la referencia de impresión se reescribe al final.

## Review Focus

1. Nombre de dibujo mal escrito → error con la lista. → Tarea 1.
2. Proyecto con foto y con `dibujo` → manda la foto. → Tarea 2.
3. Sin `dibujo` → nada cambia en ese apartado, cifra o proyecto. → Tarea 2.
4. Cifra con dibujo en el celular → sin desborde ni choque. → Tarea 2.
5. Contraportada con foto → sin paisaje, en una sola hoja. → Tarea 2.

### Task 1: Modelo
- [ ] Pruebas: `test_dibujo_desconocido_dice_los_validos` (cifra), `test_dibujo_es_opcional`.
- [ ] `DIBUJOS` y `Dibujo = Literal[DIBUJOS]`; `dibujo: Dibujo | None = None` en `_Seccion`, `Cifra`
  y `Proyecto`.

### Task 2: Plantillas y estilos
- [ ] Pruebas de render: encabezado, cifra y proyecto con su dibujo; sin dibujo no hay SVG;
  proyecto con foto no lleva dibujo; contraportada sin foto lleva `svg.contraportada__paisaje`.
- [ ] Pruebas de navegador: cifras con dibujo en celular sin choque ni desborde; contraportada con y
  sin foto en una hoja.
- [ ] `_dibujos.html.j2` (macro `dibujo(nombre, clase)` y `paisaje()`), cambios en `boletin.html.j2`,
  `_cifras`, `_proyectos`, `_contraportada`; CSS.

### Task 3: Vol. 8 y documentación
- [ ] `dibujo` en apartados, cifras y proyectos del TOML; manual con el campo y la lista.
- [ ] Armar, revisar las 12 hojas y la web; reescribir la referencia de impresión; suite verde.
