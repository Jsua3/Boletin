# Diseño corto — Apartado «Docentes» con retratos

**Fecha:** 10 de diciembre de 2026 · **Tamaño:** cambio pequeño · **Estado:** propuesto

## Intención

La Coordinación envió los retratos de los docentes de los proyectos («FOTOS DOCENTES PROYECTOS»).
El usuario quiere un apartado que los presente: la foto, el nombre y el nombre del proyecto. Son los
docentes de los Proyectos 2027.

**Éxito:** se reconoce a cada docente y su proyecto de un vistazo; los seis retratos se ven
parejos aunque llegaron muy distintos; cabe en una hoja del PDF; en el celular se lee sin zoom.

**No es objetivo:** biografías, cargos ni datos de contacto; reemplazar las fichas de proyecto.

## Enfoques

| Enfoque | Qué cambia | Por qué |
|---|---|---|
| **A · Tipo nuevo `docentes`** (elegido) | Fichas de retrato vertical con nombre y proyecto | Presenta a las personas; mismo camino que `sistema` |
| B · Reusar el tipo `proyectos` | Nada de código; el retrato va como foto de la ficha | La foto queda como un cuadrito y el nombre de la persona parece el de un proyecto |
| C · Retrato pequeño junto al nombre en las fichas de proyecto | Las fichas de Comunidades y 2027 | Pone cara a los proyectos, pero no es el apartado que pidió el usuario |

## Diseño

**Datos** (`edicion.toml`). Reemplaza el apartado pendiente «12 · Docentes», que era de `cifras`.

```toml
[[secciones]]
tipo = "docentes"
etiqueta = "Docentes"
titulo = "Vinculación de *docentes*"
introduccion = "Los docentes que lideran los proyectos postulados para 2027."
docentes = [
  { nombre = "Andrea Gómez Escudero", foto = "docente-andrea-gomez-escudero.jpg", proyectos = ["Más allá del grano, Café con Valor"] },
]
```

- `introduccion`, `foto` y `proyectos` son opcionales. Sin docentes, el apartado queda pendiente.
- Un docente sin foto muestra sus iniciales (primera letra del primer y del último nombre) en una
  baldosa azul.

**Cómo se ve.** Retrato 4:5 con esquinas redondeadas; debajo, el nombre en azul y cada proyecto en
rojo, uno por línea. Tres columnas en el computador y en el PDF (una hoja); dos en el celular.

**Fotos.** Se recortan a mano a la altura de los hombros, con los ojos a la misma altura, para
que se vean parejas; se guardan sin metadatos como `docente-<nombre>.jpg`. El retrato se dibuja a
unos 55 mm, así que el aviso de «foto pequeña» pide 400 px de ancho para los retratos (1000 px
para las demás fotos).

**Contenido del Vol. 8** (del usuario, 10 de diciembre): Andrea Gómez Escudero (Café con Valor),
Arle Morales Ortiz (Emplemetrix), Jhon Gil Morales Díaz (economía popular), José Alfredo Ramírez
(economía popular), Mónica María Vásquez Arias (economía popular y avifauna), Juan Sebastián
Bustamante (avifauna). Se usan los nombres oficiales de los proyectos que ya trae el apartado de
Proyectos 2027, y sus fichas suman a los docentes nuevos para que el boletín no se contradiga.

## Decisiones mías (a revisar)

- Va en el lugar del apartado 12, que estaba pendiente; quedan dos pendientes.
- El orden sigue el de los Proyectos 2027.
- «Arle Morales» se escribe «Arle Morales Ortiz», como ya aparece en el boletín.
- La foto de José Alfredo Ramírez conserva su fondo azul; la de Jhon Gil Morales Díaz mide 261 px
  de ancho y se verá algo suave.
