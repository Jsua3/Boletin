# Diseño corto — Movimiento, doodles y riel sin cortes

**Fecha:** 11 de diciembre de 2026 · **Tamaño:** cambio pequeño · **Estado:** aprobado sobre la maqueta
(«B. Ola a mano»), con dos pedidos: que la contraportada se lea y que no haya barra de scroll clásica

## Intención

Darle vida a la web sin tocar el PDF: animaciones al llegar a cada bloque y un tapiz de doodles fijo
al estilo de WhatsApp, sin cortes bruscos entre franjas ni contra el riel.

## Enfoques

| Enfoque | Por qué |
|---|---|
| **CSS + un solo script que observa lo que entra en pantalla** (elegido) | Liviano, sin dependencias; respeta «reducir movimiento»; el PDF queda en su estado final |
| Librería de animación | Peso y dependencia externa para efectos simples |
| `background-attachment: fixed` para el tapiz | No funciona en los iPhone; se usa una capa fija detrás de la página |

## Diseño

1. **Animaciones** (`movimiento.js`, una vez, al entrar en pantalla): las cifras aparecen; los números
   cuentan hacia arriba desde que aparecen (antes muestran su valor final); las barras del balance y
   de prácticas crecen escalonadas; los dibujos se trazan solos; las fichas de proyectos, docentes y
   balance suben escalonadas. Con «reducir movimiento» o sin script, todo quieto.
2. **PDF:** al imprimir todo queda en su estado final (números, barras, fichas, trazos) y sin tapiz.
3. **Tapiz:** capa fija detrás de la página con los dibujos en azul claro tenue. Se ve solo en las
   franjas de datos (`cifras`, `balance`, `proyectos`, `docentes`), que quedan transparentes; las demás
   franjas son blancas.
4. **Transición B · ola a mano:** donde una franja blanca da paso al tapiz (y al revés), un borde en ola
   con trazo azul claro. Entre dos franjas de tapiz seguidas no hay borde. Entre dos franjas blancas
   seguidas, un trazo ondulado con un punto rojo, centrado.
5. **Riel (computador):** transparente y sin línea; las franjas pasan por debajo hasta el borde. La
   contraportada azul no pasa por debajo (sus letras no se leerían) y conserva su azul.
6. **Sin barra de scroll clásica** en el computador: el riel hace de indicador. En el celular no cambia.

## Plan

- Pruebas primero (navegador): los números terminan en su valor; al imprimir todo queda final; con
  «reducir movimiento» no hay `.con-movimiento`; el tapiz es fijo y solo detrás de las franjas de datos,
  y no se imprime; las franjas llegan al borde bajo el riel; la contraportada conserva su azul y su
  texto blanco; no hay barra de scroll en el computador.
- `movimiento.js` y CSS; reescribir la referencia de impresión solo si cambia; armar y revisar.
