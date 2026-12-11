# Diseño corto — Apartado «Sistema de proyección social» nativo

**Fecha:** 9 de diciembre de 2026 · **Tamaño:** cambio pequeño · **Estado:** aprobado (maqueta v2)
e implementado

## Intención

La página del Sistema del Vol. 8 usa hoy la infografía del Vol. 7 pegada como imagen. El usuario
quiere que se vea hecha para este boletín, con su diseño, y que «se le note la calidad». El
contenido no cambia: el sistema de la Facultad es el mismo.

**Éxito:** la página se lee como parte del boletín; sale nítida en el PDF y en una sola hoja; en el
celular se lee sin zoom; el lector de pantalla la recorre; el próximo semestre se edita como texto.

**No es objetivo:** ilustraciones complejas, animaciones ni cambiar el contenido del sistema.

**Ajuste del usuario al aprobar:** «algo más de visuales para que sea más agradable a la vista». La
versión 2 de la maqueta suma iconos de línea en cada bloque, el objetivo en una tarjeta azul con
anillos decorativos, iconos dentro de la teoría del cambio y fichas con más color.

## Enfoques

| Enfoque | Qué cambia | Por qué |
|---|---|---|
| **A · Apartado nativo** (elegido) | Tipo de apartado nuevo, `sistema`: el contenido va como texto en `edicion.toml` y el programa lo dibuja | Nítido en el PDF, se adapta al celular, accesible y editable |
| B · Imagen diseñada | Una imagen nueva con el estilo del boletín, en el tipo `imagen` | Más rápido, pero en el celular la letra queda diminuta y cada cambio exige rehacer la imagen |
| C · Copia del Vol. 7 | Nada: es lo que hay hoy | El usuario no la quiere |

## Diseño

**Datos** (`edicion.toml`, tipo `sistema`). Todos los campos son opcionales menos el objetivo y al
menos un eje. Un bloque vacío no se dibuja.

```toml
[[secciones]]
tipo = "sistema"
etiqueta = "Sistema"
titulo = "Sistema de *proyección social*"
objetivo = "Fortalecer la relación universidad–sociedad mediante…"
pdi = [{ nombre = "Línea PDI", texto = "Fortalecimiento académico: Proyección Social" }, …]
sublineas = ["Ingeniería para el Desarrollo Sostenible y el Territorio", …]
metodologia = { nombre = "Investigación–participación", texto = "Enfoque colaborativo…" }
teoria_del_cambio = ["Insumos", "Actividades", "Productos", "Resultados", "Impactos"]
evaluacion = "Evaluación continua para mejorar la calidad y el impacto."

[[secciones.ejes]]
numero = "3"
nombre = "Sostenibilidad ambiental y desarrollo territorial"
lineas = [{ codigo = "3.1", nombre = "Gestión ambiental y educación ecológica" }, …]

[[secciones.productos]]
nombre = "Impacto y calidad"
items = ["Indicadores de calidad", "Cobertura", "Eficacia", "Eficiencia", "Impacto"]
```

**Iconos.** Cada ficha puede llevar `icono = "<nombre>"`, tomado de un catálogo fijo de iconos de
línea dibujados en el programa (SVG en línea, sin nada de internet):

`diana`, `enlace`, `personas`, `grafica`, `hoja`, `chip`, `arbol`, `bombillo`, `libro`, `egresado`,
`lupa`, `lista`, `caja`, `barras`, `medalla`.

- Llevan icono: los pasos del PDI, los ejes, las sublíneas, la metodología, los pasos de la teoría
  del cambio y los grupos de productos.
- Un nombre que no está en el catálogo es un error con su mensaje, como un `tipo` mal escrito.
- Sin `icono`, la ficha se dibuja sin él.
- En la lista de sublíneas y en la teoría del cambio, cada elemento puede ser un texto o
  `{ nombre, icono }`.

**Página**, como en la maqueta v2 (`salida/maqueta-sistema/index.html`), en este orden y con
rótulos fijos:

1. **Objetivo general:** tarjeta azul con su icono y anillos decorativos; texto en blanco.
2. **Articulación con el Plan de Desarrollo Institucional:** tres fichas con icono, unidas por
   flechas rojas; en el celular, una debajo de otra.
3. **Ejes y líneas:** cada eje con un icono en una baldosa azul, «Eje N» en rojo y su nombre; a su
   lado, sus líneas con el código en una etiqueta roja. Así queda claro qué línea pertenece a qué
   eje, cosa que el Vol. 7 no mostraba.
4. **Sublíneas:** cuatro fichas con icono, una franja azul arriba y su número 01–04 en letra
   manuscrita roja.
5. **Metodología y evaluación:** dos tarjetas. El enfoque, con icono; la teoría del cambio, cinco
   círculos con icono unidos por flechas, con el último en rojo; en el celular, vertical.
6. **Productos:** dos tarjetas con icono y sus etiquetas.

- **Colores, fuentes, líneas y franjas:** los del boletín.
- **Impresión:** el apartado cabe en una hoja A4 (974 de 1002 px en la maqueta v2). Al imprimir,
  los iconos de las fichas del PDI y de las sublíneas van al lado del texto.
- **Contenido del Vol. 8:** el del Vol. 7, con el error «proyección socialque» corregido.

## Lo que toca

- **`modelo.py`:** `SeccionSistema` y sus piezas (`Paso`, `Linea`, `Eje`, `Producto`), y el
  catálogo de nombres de icono.
- **`plantillas/_sistema.html.j2`:** la plantilla nueva.
- **`plantillas/_iconos.html.j2`:** una macro `icono(nombre)` con los SVG del catálogo.
- **`estilo.css`:** los estilos de la maqueta, más su versión impresa.
- **`edicion.toml` del Vol. 8:** el apartado pasa de `imagen` a `sistema`, y se borra
  `fotos/sistema-proyeccion-social.png`.
- **Pruebas:** el modelo valida los campos; el render dibuja cada bloque, escapado, y omite los
  vacíos; sin pendiente cuando hay objetivo y un eje. En el navegador: sin desborde a 390 px, y el
  apartado del Vol. 8 cabe en una página al imprimir.
- **Documentos:** la tabla de tipos del spec original y un ejemplo en el manual.
- **Rama:** va en `feat/web-responsiva` (PR 1), junto al diseño web. Así el viernes basta con unir
  un PR de código y uno de contenido.

## Fuera y decisiones del constructor

- **Ediciones siguientes:** `semestral nueva` vacía el contenido de cada apartado, también el del
  sistema, así que para el Vol. 9 habrá que copiarlo del Vol. 8. Conservarlo es otra tarea.
- **Ajustes visuales finos** (espacios, tamaños): a criterio del constructor, siempre que la
  impresión siga en una hoja.
