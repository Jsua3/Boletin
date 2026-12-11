# Diseño corto — Dibujos de trazo para darle vida al boletín

**Fecha:** 11 de diciembre de 2026 · **Tamaño:** cambio mediano · **Estado:** aprobado («si, construye
asi el boletin»), con el pedido de lucir más el paisaje de palmas

## Intención

El boletín se siente sobrio. El usuario quiere iconos, ilustraciones y adornos de trazo simple, con
máximo tres colores institucionales: azul `#143D68`, rojo `#BD1822` y azul claro `#9DB7D6`.

## Enfoques

| Enfoque | Por qué |
|---|---|
| **Dibujos SVG en el programa** (elegido) | Mismo trazo y colores exactos, nítidos en PDF y web, livianos, se eligen por nombre |
| Imágenes de ChatGPT | Estilo y colores difíciles de mantener iguales; imágenes de píxeles; ida y vuelta |
| Mixto | Agrega esa misma deriva solo para 2 o 3 piezas |

## Diseño

1. **Catálogo `DIBUJOS`** (48 × 48): trazo azul, un detalle rojo y una mancha azul claro detrás.
   `mundo`, `medalla`, `maletin`, `birrete`, `tapa`, `cohete`, `huella`, `reciclaje`, `brote`, `cafe`,
   `grafica`, `tienda`, `ave`, `barras`, `casas`, `pizarra`, `insignia`, `casco`. Los colores van por
   clases CSS (`d-a`, `d-r`, `d-c`, `d-m`), no fijos en el SVG.
2. **Campo opcional `dibujo`** en cada apartado (sale junto al título), en cada cifra (arriba a la
   derecha; en el celular, debajo del número) y en cada proyecto sin foto (baldosa a la izquierda).
   Un nombre mal escrito da un error con la lista de válidos.
3. **Subrayado a mano** en azul claro bajo la palabra manuscrita de cada título (solo CSS).
4. **Paisaje cafetero** en la contraportada sin foto: cordilleras, palmas de cera con anillos,
   foliolos y frutos, casita de techo rojo, camino, surcos de café, sol, nubes y aves. En la web,
   sobre el fondo azul, va en blanco, azul claro y el rosado de la marca.
5. **Vol. 8:** cada apartado, cifra y proyecto con su dibujo, como en la maqueta.

**No es objetivo:** dibujos en las fotos ni en el apartado de docentes; animaciones.
