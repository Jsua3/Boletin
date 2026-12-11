# Diseño corto — PDF sin páginas a medio llenar

**Fecha:** 10 de diciembre de 2026 · **Tamaño:** cambio pequeño · **Estado:** aprobado («Aplica esa
propuesta»)

## Intención

En el PDF del Vol. 8 hay páginas casi vacías: las dos últimas fotos de Planeta, Sostenibilidad y
Emprendimiento saltan solas a otra hoja, y los apartados cortos dejan media hoja en blanco. El
usuario quiere que «se note lo profesional». Solo cambia el PDF; la web queda igual.

**Éxito:** ninguna hoja interior queda con menos de la mitad ocupada salvo por diseño; ningún
apartado se corta; el Vol. 8 baja de 17 a 13 páginas.

## Enfoques

| Enfoque | Por qué |
|---|---|
| **Mosaico + apartados que comparten hoja + editorial y contraportada compuestas** (elegido) | Quita los huecos sin recortar fotos ni perder la página por tema |
| Flujo continuo, sin hoja por apartado | Con las medidas solo cabría un par más junto, y se pierde la hoja por tema |
| Estirar las fotos hasta llenar la hoja | Recorta personas y el texto del afiche de monitores |

## Diseño (todo en `@media print`, salvo lo que se dice)

1. **Mosaico.** Un apartado de texto con fotos secundarias pone la foto principal a la izquierda
   (2/3) y las otras apiladas a la derecha (1/3), arriba del texto.
2. **Hoja compartida.** Un apartado empieza en la hoja del anterior si cabe entero en lo que queda;
   si no, en una hoja nueva. Nunca se parte. Portada, editorial y contraportada siguen en su hoja.
3. **Editorial.** Campo nuevo opcional `editorial.cita`: una cita destacada en manuscrita roja que va
   después del primer párrafo (también en la web). El primer párrafo sale más grande y, al
   imprimir, la firma baja al pie de la hoja.
4. **Contraportada sin foto.** Al imprimir, el bloque de marca baja al pie de la hoja y suma
   «Lee esta edición en línea», la dirección `jsua3.github.io/Boletin/vol-N` y su código QR.
5. **Vol. 8.** «Proyectos para 2027» y «Vinculación de docentes» pasan a ir justo después de
   «Proyectos que transforman»; la editorial lleva la cita «La ingeniería se demuestra en el
   territorio.».

## Decisiones mías (a revisar)

- El QR de la contraportada: el usuario pidió un enlace corto para la web; git.io ya no crea
  enlaces (GitHub lo cerró en 2022), y la dirección de GitHub Pages ya es corta.
- La referencia de la prueba de impresión (`impresion_base.json`) se reescribe: el cambio del PDF es
  querido.
- Monitores y Egresados (62 % de la hoja) quedan como están.
