# Apartado «Balance 2026» — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Spec:** `docs/superpowers/specs/2026-12-11-balance-anual-design.md`.

## Global Constraints

- Todo en español; sin commits hasta que el usuario los pida. Solo azul, rojo y azul claro.
- Clases con prefijo `balance__`: `.barra` ya existe en el comparativo.
- Una hoja al imprimir; nada de texto bajo 12 px ni desborde en el celular.

## Review Focus

1. Todas las barras de valor 0 → no se divide entre cero. → Tarea 2.
2. Valor negativo → error. → Tarea 1.
3. Texto con `<` o `&` → escapado. → Tarea 2.
4. Barras con números de distinto largo → terminan parejas. → Tarea 2.
5. Apartado vacío → pendiente, sin gráficas. → Tareas 1 y 2.

### Task 1: Modelo
- [ ] Pruebas: balance válido sin pendientes; vacío queda pendiente; valor negativo da error.
- [ ] `Barra`, `Grafica`, `SeccionBalance`; `"balance"` en `TIPOS_DE_SECCION`; `personas` y
  `ubicacion` en `DIBUJOS`.

### Task 2: Plantilla y estilos
- [ ] Pruebas de render (bloques, proporciones, insignia, destacada, nota, fuente, escape, vacío,
  ceros) y de navegador (celular, una hoja impresa, barras parejas).
- [ ] `_balance.html.j2`, dibujos nuevos en `_dibujos.html.j2`, CSS.

### Task 3: Vol. 8
- [ ] Apartado en el TOML tras «Cifras»; manual; armar, revisar y reescribir la referencia de impresión.
