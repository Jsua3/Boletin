# Diseño corto — Apartado «Balance 2026»

**Fecha:** 11 de diciembre de 2026 · **Tamaño:** cambio pequeño · **Estado:** aprobado («si, construyelo»,
sobre la maqueta)

## Intención

La profe Mónica pidió incluir los datos de la presentación «Indicadores de Proyección Social 2026»:
personas beneficiadas por línea (eje) de proyección social y por ODS, para conectar los indicadores
con las líneas creadas.

## Enfoques

| Enfoque | Por qué |
|---|---|
| **Tipo nuevo `balance`** (elegido) | Números grandes + gráficas de barras en una hoja, con los dibujos y los 3 colores |
| Reusar `cifras` + `comparativo` | `comparativo` es de porcentajes contra una meta; no sirve para beneficiarios |
| Imagen de la presentación | Colores fuera de la paleta, borrosa al imprimir, ilegible en el celular |

## Diseño

```toml
[[secciones]]
tipo = "balance"
etiqueta = "Balance 2026"
titulo = "Balance *2026*"
introduccion = "…"
cifras = [{ valor = "1.171", texto = "personas beneficiadas", dibujo = "personas" }]  # hasta 6
fuente = "Indicadores de Proyección Social 2026 …"

[[secciones.graficas]]
titulo = "Personas beneficiadas por eje"
nota = ""                    # opcional, recuadro rosado debajo
barras = [{ etiqueta = "Eje 3", nombre = "Sostenibilidad …", valor = 540, detalle = "11 actividades", dibujo = "reciclaje" }]
# en vez de dibujo, `insignia = "13"` (círculo azul con el número); `destacada = true` la pinta de rojo
```

- La barra más larga ocupa todo el ancho; las demás, en proporción. El número va en una columna de
  ancho fijo para que todas las barras terminen parejas.
- Dos gráficas lado a lado en pantalla ancha; una columna en el celular y al imprimir.
- Sin cifras ni gráficas, el apartado queda pendiente.
- Dos dibujos nuevos: `personas` y `ubicacion`.

**Vol. 8:** apartado justo después de «Cifras», con los datos del año 2026 de la presentación.
Pendiente de confirmar con la Coordinación: 25 o 28 egresados, y el posible duplicado del encuentro de
cultura emprendedora del 23 de octubre.
