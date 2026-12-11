# Diseño — Apartado «EmprendeLab», «Monitores» renovado e ícono del boletín (Vol. 8 actualizado)

**Fecha:** 11 de diciembre de 2026 · **Tamaño:** proyecto · **Estado:** aprobado («Lo veo bien»), con
los cambios del usuario del 11 de diciembre: caras más pequeñas en «Monitores», Santiago Rojas Zabala
sin proyecto y los retos empresariales sin fichas ni detalle (ver «Cambios del usuario al aprobar»).

Maquetas aprobadas en el camino (visor de brainstorming, carpeta ignorada por git):
`.superpowers/brainstorm/1382-1797007964/content/` — `emprendelab-disposicion.html` (A frente a B),
`emprendelab-carrusel.html` (A con carrusel) y `todo-junto.html` (la propuesta completa: carrusel de 8
pantallas, «Monitores» e ícono).

## Intención y por qué

La directora del área le pidió a Juan José Sua Gómez (monitor) que el boletín muestre **el trabajo con
EmprendeLab**, porque también es proyección social: fortalece a las empresas de la región. Son tres
frentes:

1. **La renovación de emprendelab.co**, hecha por Juan José Sua Gómez, con el acompañamiento del docente
   **Arle Morales Ortiz** y del coordinador de EmprendeLab **Jaime Andrés Echeverri Guerrero**. La
   evidencia está en su presentación `D:\Sua_Files\IdeaProjects\emprendeLab\presentacion\` (guion y
   cifras medidas) y en las capturas de `D:\Sua_Files\IdeaProjects\emprendeLab\`.
2. **Nexo Humboldt** (https://nexohumboldt.ai.studio/), la herramienta de diagnóstico que hizo
   **Sebastián Ordóñez** (con tilde en la o). Es una plataforma consultiva universidad–empresa: la
   empresa cuenta su desafío, la herramienta conversa con ella y la orienta hacia lo que la universidad
   ofrece (modelo dual, servicios de EmprendeLab, formación a la medida, programas).
3. **Retos empresariales** con dos empresas: **Lenus Capital Partners** y **Eje Mágico Travel**.

Además, el usuario pidió **renovar «Monitores»**: fotos reales de los tres monitores, su nombre, su
programa, un enlace al proyecto que hizo cada uno y su Instagram. Y **cambiar el ícono de la pestaña**
por el logo blanco de la universidad.

El usuario quiere que el resultado deslumbre: «lo mejor de lo mejor».

## Metas

- Un apartado nuevo **«EmprendeLab»** (título «Fortalecimiento *empresarial*») justo después de «Ruta de
  emprendimiento» y antes de «Monitores», con tres bloques: sitio web, Nexo Humboldt y retos.
- En la web, el bloque del sitio lleva un **carrusel de antes y después**: flechas, pestañas por
  pantalla, comparador con una línea que se arrastra y la dirección de cada pantalla en la barra.
- «Monitores» pasa a tarjetas con foto, programa, nombre, «Su proyecto» (enlace dentro del boletín) e
  Instagram.
- Todo tiene su versión de PDF: estática, legible y sin huecos.
- Se publica de nuevo el Vol. 8 (web y PDF) con todo esto y el ícono nuevo.

## No metas

- No cambia el contenido de los demás apartados. La única corrección es «Ordóñez» en «Monitores».
- No se tocan las cifras del «Balance 2026»: vienen de la Coordinación.
- No se publican datos de contacto personales; por ejemplo, el Gmail y el WhatsApp de Sebastián que
  aparecen en Nexo Humboldt.

## Antimetas (lo que lo haría un fracaso aunque funcione)

- Contar puntos débiles de un sitio que sigue en línea: el usuario de administración que estuvo
  expuesto, las 27 actualizaciones pendientes o el ePayco en modo de pruebas. **No van.**
- Una captura que muestre el nombre de usuario de administración. El «antes» de *Cursos* lo tiene y se
  tapa con las mismas cajas que usa `presentacion/fuente/images.py` (`TAPAR`).
- Un carrusel que en el PDF salga en blanco o muestre solo una pantalla sin decirlo.
- Movimiento que no respete «reducir movimiento».
- Enlaces o Instagram que en el PDF no se puedan leer.

## Restricciones del proyecto

- Contenido en `datos/semestral/2026-2/edicion.toml`, validado por `modelo.py` (pydantic, sin claves
  desconocidas). Las plantillas son Jinja (`plantillas/_<tipo>.html.j2`). El estilo está en
  `estaticos/estilo.css` y el movimiento en `estaticos/movimiento.js`. El PDF lo imprime Chromium desde
  el mismo HTML con `@media print`.
- Las fotos van en `datos/semestral/2026-2/fotos/` y pasan por `fotos.py`: lado máximo 1800 px, peso
  máximo 1,5 MB, ancho mínimo 1000 px (400 px los retratos que se nombran como tales). **Las capturas de
  celular (375 px de pantalla) no llegan a 1000 px**: hay que tratarlas como retratos o con una regla
  propia.
- Los pendientes (`pendiente = "..."`) salen en recuadros en el borrador e **impiden armar una edición
  aprobada**. Mientras falten datos, la edición vuelve a `estado = "borrador"`; se aprueba otra vez para
  publicar.
- Ya hay QR con `segno` (`render.qr`, como en la contraportada y los videos).
- El PDF no debe volver a tener hojas a medio llenar (diseño `2026-12-10-pdf-sin-huecos-design.md`:
  mosaico, apartados que comparten hoja, ninguno se parte).
- Para armar en este equipo se usa `BOLETIN_CHROMIUM` con `salida/armar_local.py` (ver la memoria del
  proyecto).

## Enfoques

| Enfoque | Qué cambia | Por qué sí o no |
|---|---|---|
| **A. Apartado nuevo hecho para mostrar webs, en zigzag** (elegido) | Marco de navegador, comparador antes/después, cifras, créditos y botones | Es lo que más luce, sirve para otras webs en el futuro y mantiene la historia de EmprendeLab en un solo lugar |
| B. Reusar el apartado de texto | Capturas como fotos y enlaces en el texto | Rápido, pero sin antes y después y con las cifras dentro del texto |
| C. Repartir en apartados existentes | Cifras en «Cifras», Nexo como texto, retos como proyectos | Casi sin programar, pero parte la historia, al contrario de como la planteó la directora |

Dentro de A, el usuario eligió la disposición **en zigzag** (en lugar de «las dos portadas completas lado
a lado») y pidió un **carrusel con flechas** para ver varias pantallas en su antes y después.

## Lo que decidió el usuario

- Apartado nuevo, en zigzag, con carrusel de pantallas y flechas.
- Créditos del sitio: Juan José Sua Gómez, con su Instagram https://www.instagram.com/suaa_35/; Arle
  Morales Ortiz, docente que lo acompañó; Jaime Andrés Echeverri Guerrero, **coordinador de
  EmprendeLab**.
- Nexo Humboldt: https://nexohumboldt.ai.studio/, de **Sebastián Ordóñez**.
- Retos con **Lenus Capital Partners** y **Eje Mágico Travel**.
- «Monitores» renovado, con el nombre de cada monitor, el enlace a su proyecto y su Instagram (los
  enlaces de Instagram los pedirá a la profesora). En las fotos: camisa negra, Juan José Sua Gómez;
  camisa blanca, Santiago Rojas Zabala; buso, Sebastián Ordóñez.
- Ícono de la pestaña: el logo blanco de la universidad (`PAQUETE BRANDING UNIVERSIDAD/LOGOS -12.png`).

## El diseño

### 1. Apartado «EmprendeLab» (tipo nuevo)

**Encabezado:** antetítulo automático («NN · EmprendeLab»), título «Fortalecimiento *empresarial*»,
dibujo de trazo nuevo **«navegador»** (ventana con barra, tres puntos y un cursor rojo; ver la maqueta)
e introducción: «EmprendeLab es el ecosistema empresarial de la universidad: el lugar donde la academia
y el sector productivo se encuentran. Este semestre la Facultad aportó a su trabajo con la región desde
tres frentes.»

**Bloque 1, sitio web (zigzag: carrusel a la izquierda, 7/12; texto a la derecha, 5/12):**

- **Carrusel** dentro de un marco de navegador: barra con tres puntos, candado, la **dirección de la
  pantalla activa** y el contador «n / 8».
  - **Comparador** (pantallas de computador): la foto de después de fondo, la de antes recortada hasta
    la línea; línea blanca con perilla «⇆» que se arrastra con mouse o dedo; chips «Antes» y «Después»
    (rojo). Accesible con un control deslizante (`input type=range`) oculto a la vista, para teclado y
    lector de pantalla.
  - **Pares de celular**: dos teléfonos lado a lado, «Antes» y «Después», sin comparador.
  - **Flechas** a los lados (botones redondos blancos, «Pantalla anterior/siguiente»), **pestañas** con
    el nombre corto de cada pantalla, teclas ← → con el carrusel enfocado y una línea de **«qué
    cambió»** (`aria-live="polite"`).
  - Al cambiar de pantalla: fundido de 0,35 s y la línea vuelve al 50 %. La primera vez que el carrusel
    aparece en pantalla, la línea hace un vaivén corto (34 % → 64 % → 50 %) que enseña que se puede
    arrastrar. Con «reducir movimiento», ni fundido ni vaivén.
- **Las 8 pantallas** (decisión mía; ver abajo), con estos textos de «qué cambió»:
  1. Portada (`emprendelab.co`): «Del lima y el violeta al azul y el rojo de la universidad: los
     títulos se leen y los botones llevan a su página.»
  2. Ruta de Emprendimiento: «Los bloques de hasta 185 palabras se volvieron módulos cortos: hoy
     ninguno pasa de 36.»
  3. Nosotros: «Ahora presenta qué es EmprendeLab y pone primero a la Dirección.»
  4. Cursos: «El listado tiene título y el cierre azul se lee; antes, el botón de WhatsApp era lima
     sobre blanco.»
  5. Tienda Humboldt: «Los cuatro productos en una sola fila, sobre blanco, y los testimonios sin
     repetidos.»
  6. Pie de página: «Antes no decía de quién era el sitio; ahora lleva el logo de la universidad, la
     Cámara de Comercio y la línea del Ministerio, en las 28 páginas.»
  7. En el celular (Ruta, par de teléfonos): «Un solo bloque de texto de la Ruta ocupaba casi tres
     pantallas del celular; ahora cada parte es una tarjeta corta.»
  8. Pago de cursos (par de teléfonos): «En el celular el formulario de pago se salía de la pantalla;
     ahora cabe completo.»
- **Capturas.** Antes: las del 9 de noviembre (`EmprendeLab_evidencia_2026-11-09/shots/`); el pago, de
  `evidencia/ELAB-22/arreglos-diseno/b5_*`. Después: el sitio en vivo, recorrido para que cargue todo
  (la portada, con su carrusel quieto en la primera diapositiva; mientras tanto vale la del 16 de
  noviembre de `evidencia/presentacion/2026-11-16_produccion_despues/`). Recortes **alineados por
  contenido** (la misma parte de la página en los dos), 1440 × 1150 px reducidos a 1080 × 863; los de
  celular, 375 × 812 px de pantalla a 2×. Los botones flotantes del chat y de accesibilidad se dejan
  como están, salvo en el «después» de la Ruta en celular, donde tapaban el título (allí se ocultan; el
  «antes» se recorta donde no aparecen). Los recortes que se usaron en la maqueta están en la carpeta
  del visor (`p-*-antes.jpg`, `p-*-despues.jpg`) y sirven de referencia.
- **Texto:** antetítulo «Sitio web», subtítulo «emprendelab.co, renovado» y el párrafo: «Más de la mitad
  de las páginas estaban vacías, los botones de la portada llevaban a un sitio de pruebas y muchos
  títulos casi no se leían. En cuatro semanas el sitio se rehízo con la identidad de la universidad.»
- **Cifras antes → después** (número de antes tachado y gris, flecha roja y número de después grande):
  8 → 0, «botones de la portada rotos»; 185 → 36, «palabras en el bloque de texto más largo»; «11 de 12»,
  «páginas con contenido reorganizadas»; 28, «páginas revisadas en computador y celular».
- **Créditos:** «Rediseño: **Juan José Sua Gómez**, monitor de proyección social, Ingeniería de
  Software» + píldora de Instagram «@suaa_35». «Con el acompañamiento de: **Arle Morales Ortiz**,
  docente · **Jaime Andrés Echeverri Guerrero**, coordinador de EmprendeLab».
- **Botón** «Visitar emprendelab.co ↗» (pestaña nueva, `rel="noopener"`) y la nota pequeña de las
  fechas de las capturas.

**Bloque 2, Nexo Humboldt (zigzag invertido: texto a la izquierda, marco a la derecha):** antetítulo
«Herramienta de diagnóstico», subtítulo «Nexo Humboldt» y el texto: «Una empresa cuenta su desafío
—optimizar procesos, vender más, cuidar a su gente— y Nexo Humboldt conversa con ella para entenderlo y
mostrarle cómo puede apoyarla la universidad: practicantes del modelo dual, consultoría de EmprendeLab,
formación a la medida o investigación conjunta.» Créditos: «Creada por **Sebastián Ordóñez**, monitor
de proyección social, Ingeniería de Software». Botón «Probar Nexo Humboldt ↗». El marco muestra la
portada de nexohumboldt.ai.studio y encima, flotando abajo a la derecha, la captura de la conversación
del diagnóstico. **No tiene un logo propio** (es un ícono genérico de red), por eso van capturas.

**Bloque 3, retos empresariales:** antetítulo «Retos empresariales», subtítulo «Dos empresas de la
región, dos retos», una línea de introducción y dos fichas con dibujo propio (corazón con pulso para
Lenus; maleta de viaje para Eje Mágico): empresa, quiénes son («Grupo de inversión en salud con
presencia en el Eje Cafetero» / «Operador de turismo receptivo en Armenia, Quindío»), **el reto** y **el
equipo**. Mientras no lleguen esos datos, la ficha lleva un pendiente.

### 2. «Monitores» renovado

- Encabezado actual («Monitores de *proyección social*», dibujo «insignia») y un texto de
  reconocimiento corto que invita a tocar los proyectos.
- **Tres tarjetas** en el orden de la Coordinación (Sebastián Ordóñez, Santiago Rojas Zabala, Juan José
  Sua Gómez). Cada una tiene:
  - foto recortada a 4:5, hasta los hombros, con esquinas redondeadas, una mancha azul claro detrás y
    una estrella de trazo roja;
  - el programa en letra manuscrita roja;
  - el nombre;
  - «Su proyecto»: una píldora azul que lleva al bloque dentro del boletín (Sebastián → Nexo Humboldt;
    Juan José → sitio web) y lo resalta un momento al llegar;
  - Instagram.
- Lo que falte (el proyecto de Santiago, los Instagram de Sebastián y Santiago) sale como pendiente.
- Sale la imagen amarilla `monitores.png`: tenía «Ordoñez» sin tilde dentro de la imagen. Las fotos
  nuevas son las que mandó el usuario.

### 3. Ícono de la pestaña (ya hecho, con pruebas)

`estaticos/icono-32.png` (pestaña) e `icono-180.png` (pantalla de inicio del celular): la «eU» blanca
del logo sobre un cuadrado redondeado del azul del boletín (#143D68). Los enlazan `boletin.html.j2` e
`indice.html.j2`, y los copia `copiar_estaticos`. El logo de dentro de las páginas no cambia.

### 4. PDF

- El carrusel no existe: la **portada** va grande, partida al 50 % (antes a la izquierda, después a la
  derecha, con los chips). Las otras 7 pantallas van en una **cuadrícula de pares** con su nombre; los
  de celular, como teléfonos angostos.
- Flechas, pestañas y la línea «qué cambió» no se imprimen.
- Los botones se vuelven la **dirección escrita** y un **QR** (`render.qr`); el Instagram, «@usuario».
- En «Monitores», «Su proyecto» sale como texto sin flecha.
- Ningún apartado nuevo se parte entre hojas y no quedan hojas a medio llenar. Se estima que el PDF pasa
  de 13 a 16–17 páginas.

### 5. Celular (la web del boletín)

El zigzag pasa a una columna, con el carrusel primero. Las pestañas se desplazan de lado en una fila y
no se parten en dos renglones. Las tarjetas de monitores van una por fila.

## Mis decisiones (para revisar)

1. Título «Fortalecimiento *empresarial*» y etiqueta del riel «EmprendeLab».
2. **8 pantallas**: el usuario pidió más comparativas y no eligió cuáles. Sumé «Pie de página» y «Pago
   de cursos», que se notan más. «Contacto» y «Blog» se quedan fuera.
3. Nada de seguridad en el boletín.
4. Orden de los monitores como la Coordinación, no alfabético ni con el autor primero.
5. «Su proyecto» lleva **dentro del boletín** (para que se lea el bloque), no directo al sitio. El sitio
   ya tiene su botón en el bloque.
6. El ícono va sobre un cuadrado azul y solo con la «eU». El logo blanco solo desaparecería en las
   pestañas claras, y a 16 px el texto del logo no se lee.
7. Las fechas de las capturas van en una nota pequeña, no en los chips.

## Lo que queda al constructor

- Los nombres exactos de los campos del TOML y si el apartado es un tipo nuevo (`vitrina` o
  `emprendelab`) y «Monitores» un tipo nuevo o una ampliación de `docentes`. Debe quedar fácil de llenar
  para la Coordinación y validado como el resto.
- Cómo se marcan las capturas de celular frente al ancho mínimo de `fotos.py`.
- El dibujo «navegador» y los de las fichas de retos, en el estilo de los 20 dibujos de trazo.
- Cómo reparte el PDF las hojas, cumpliendo las reglas de arriba.
- Pruebas: modelo, render (web y PDF), comportamiento del carrusel en el navegador (flechas, pestañas,
  teclado, reducir movimiento) y que la captura de *Cursos* salga tapada.

## Aclaraciones tras la revisión del constructor

- **Imágenes de Nexo Humboldt:** ya existen, en la carpeta del visor: `nexo-portada.jpg` (1440 × 900) y
  `nexo-conversacion.jpg` (1120 × 560). Se tomaron sin iniciar sesión, en la portada pública: se eligió
  el desafío «Optimizar procesos y reducir tiempos» y se pulsó «Encontrar mi ruta». La conversación es
  la respuesta automática de la herramienta. El Gmail y el WhatsApp de Sebastián están al final de la
  página y no salen en ninguna de las dos capturas. Se copian a `datos/semestral/2026-2/fotos/` con
  nombres finales.
- **Recortes del carrusel:** los `p-*-antes.jpg` y `p-*-despues.jpg` de la maqueta **son los
  definitivos** (decisión mía). Ya están alineados, revisados y con *Cursos* tapado. Se copian a
  `datos/semestral/2026-2/fotos/` con nombres finales (por ejemplo, `elab-ruta-antes.jpg`). No se
  recaptura el sitio. La nota dice: «Capturas: antes, 9 de noviembre de 2026; después, noviembre y
  diciembre de 2026».
- **Direcciones de la barra** (comprobadas en el sitio en vivo el 11 de diciembre): `emprendelab.co`,
  `emprendelab.co/ruta-de-emprendimiento`, `emprendelab.co/nosotros`, `emprendelab.co/cursos`,
  `emprendelab.co/tienda-humboldt`, `emprendelab.co` (pie de página), `emprendelab.co/ruta-de-emprendimiento`
  (celular) y `emprendelab.co/finalizar-compra` (pago; con el carrito vacío redirige a `/carrito/`). En
  la barra son solo texto. Los únicos QR del PDF son los de los dos botones: `https://emprendelab.co/` y
  `https://nexohumboldt.ai.studio/`.
- **Tapado del usuario de administración:** se hace una sola vez, antes de copiar la imagen al
  repositorio (que es público). Solo entra al historial de git el recorte ya tapado; ni la lista `TAPAR`
  ni las capturas originales entran. Una prueba revisa que el recorte de *Cursos* tenga el gris de las
  cajas en esas coordenadas.

## Cambios del usuario al aprobar (mandan sobre lo de arriba)

1. **Caras más pequeñas en «Monitores».** Nada de retratos grandes: cada tarjeta lleva una foto
   **pequeña y redonda** (unos 112 px en pantalla y 26 mm en el PDF), con un anillo fino azul claro
   detrás en lugar de la mancha grande. La estrella de trazo pasa a ser pequeña. Al lado o debajo van
   el programa, el nombre, «Su proyecto» y el Instagram.
2. **Santiago Rojas Zabala no tuvo proyecto.** Su tarjeta no lleva «Su proyecto». No es un pendiente.
3. **Los retos empresariales no van como bloque.** La profesora pidió poco detalle. No hay fichas,
   dibujos de retos ni campos de reto o equipo, y no se espera ningún dato. Con lo que ya hay basta: el
   apartado los menciona en **una sola línea**, al final de la introducción o tras el bloque de Nexo
   Humboldt: «Además, se desarrollaron retos empresariales con **Lenus Capital Partners** y **Eje Mágico
   Travel**, para aportar al fortalecimiento empresarial de la región.» (Esta línea es mi lectura de
   «con la info que ya tenemos es suficiente». Si el usuario la quiere fuera, se quita.)
4. **Qué se publica mientras faltan datos:** el Instagram y «Su proyecto» de cada monitor son
   **opcionales**. Si faltan, la tarjeta no los muestra y no detienen la publicación.

## Datos que faltan (los da el usuario)

1. **Las fotos de los monitores como archivos.** Las del chat no llegan al disco. Van en
   `datos/semestral/2026-2/fotos/`, mejor con nombres como `monitor-juan-jose-sua-gomez.jpg`. Son lo
   único que detiene la publicación.
2. **Los Instagram** de Sebastián Ordóñez y Santiago Rojas Zabala (los pide a la profesora). Son
   opcionales.
