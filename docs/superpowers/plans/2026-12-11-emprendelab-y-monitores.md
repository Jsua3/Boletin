# Apartado «EmprendeLab», «Monitores» renovado — plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Sumar al Vol. 8 un apartado nuevo «EmprendeLab» con un carrusel antes/después de emprendelab.co y el bloque de Nexo Humboldt, y renovar «Monitores» con tarjetas de foto pequeña, proyecto e Instagram. Todo con su versión de PDF.

**Architecture:** Dos tipos de sección nuevos en `modelo.py` (`vitrina` y `monitores`), cada uno con su plantilla Jinja, su bloque de CSS (pantalla e impresión) y un script nuevo, `vitrina.js`, para el carrusel y para los enlaces que resaltan. El PDF usa el mismo HTML: con `@media print`, el carrusel se vuelve una portada partida al 50 % y una cuadrícula de pares.

**Tech Stack:** Python 3.13, pydantic, Jinja2, segno (QR), Pillow, pytest + Playwright (con `BOLETIN_CHROMIUM`), CSS y JavaScript sin dependencias.

**Spec:** `docs/superpowers/specs/2026-12-11-emprendelab-y-monitores-design.md`. Leer también «Cambios del usuario al aprobar»: mandan sobre lo de arriba. Maquetas de referencia en `.superpowers/brainstorm/1382-1797007964/content/todo-junto.html`.

## Global Constraints

- Textos tal como los fija el diseño. Título «Fortalecimiento *empresarial*», etiqueta «EmprendeLab». Nombres: «Juan José Sua Gómez», «Sebastián Ordóñez», «Santiago Rojas Zabala», «Arle Morales Ortiz», «Jaime Andrés Echeverri Guerrero» (coordinador de EmprendeLab).
- Nada de seguridad en el boletín: ni usuario de administración, ni actualizaciones, ni ePayco en pruebas.
- No se publican el Gmail ni el WhatsApp de Sebastián.
- Enlaces externos solo `https://`, con `target="_blank" rel="noopener"`.
- Instagram: se guarda solo el usuario y se enlaza a `https://www.instagram.com/<usuario>/`.
- «Reducir movimiento» apaga el fundido y el vaivén. Sin script, se ve la primera pantalla con la línea al 50 % y no hay controles rotos.
- PDF: ningún bloque se parte entre hojas y no quedan hojas a medio llenar (diseño `2026-12-10-pdf-sin-huecos-design.md`).
- Colores y letras solo de las variables de `estilo.css` (`--azul`, `--rojo`, `--azul-claro`, `--display`, `--manuscrita`, `--texto-base`).
- Rama de trabajo `feat/emprendelab-monitores`, creada desde `main`. Un commit por tarea, en español y con el estilo del historial (`feat(semestral): …`).
- Pruebas de navegador con `BOLETIN_CHROMIUM=C:/Users/Predator/AppData/Local/ms-playwright/chromium_headless_shell-1234/chrome-headless-shell-win64/chrome-headless-shell.exe`; armar con `uv run python salida/armar_local.py armar 2026-2` y `PYTHONUTF8=1`.

## Review Focus

1. **Instagram pegado como enlace o con «@»** (`https://www.instagram.com/suaa_35/`, `@suaa_35`): se guarda `suaa_35` y el enlace sale bien. Prueba en la Tarea 1.
2. **Un monitor que lleva a un ancla que no existe** (error de dedo): la edición no carga y el error nombra al monitor y el ancla, en lugar de dejar un enlace muerto. Prueba en la Tarea 1.
3. **Un carrusel de una sola pantalla:** no hay flechas, pestañas ni contador. Prueba en la Tarea 2.
4. **Sin JavaScript:** se ve la primera pantalla, con la línea al 50 % y sin flechas. Prueba en la Tarea 3.
5. **Al imprimir:** se ven todas las pantallas como pares y ningún control. Prueba en la Tarea 3.

---

### Task 1: Modelo de los tipos `vitrina` y `monitores`

**Files:**
- Modify: `src/boletin_semestral/modelo.py` (tipos, `DIBUJOS`, `Seccion`, `Edicion`, `fotos_de_retrato`)
- Test: `tests/test_semestral_modelo.py`
- Modify: `tests/conftest.py` (datos de ejemplo `VITRINA`, `MONITORES` y ayudantes `edicion_con_vitrina(carpeta, cambio=None)`, `edicion_con_monitores(carpeta, cambio=None)`, como los de `edicion_con_docentes`)

**Interfaces:**
- Produces:
  - `TIPOS_DE_SECCION` suma `"vitrina"` y `"monitores"`; `DIBUJOS` suma `"navegador"`.
  - `class CifraCambio(_Modelo)`: `texto: str`, `despues: str`, `antes: str = ""`.
  - `class PersonaCredito(_Modelo)`: `nombre: str`, `detalle: str = ""`, `instagram: str = ""`.
  - `class Credito(_Modelo)`: `rol: str`, `personas: list[PersonaCredito]`.
  - `class Pantalla(_Modelo)`: `nombre: str`, `pestana: str = ""`, `direccion: str`, `antes: str`, `despues: str`, `cambio: str = ""`, `celular: bool = False`; propiedad `etiqueta_corta -> str` (la `pestana` o, si falta, el `nombre`).
  - `class Sitio(_Modelo)`: `ancla: str` (patrón `^[a-z0-9-]+$`), `antetitulo: str = ""`, `nombre: str`, `texto: str = ""`, `enlace: str | None = None` (solo https), `boton: str = ""`, `cifras: list[CifraCambio] = []`, `creditos: list[Credito] = []`, `pantallas: list[Pantalla] = []`, `captura: str | None = None`, `captura_flotante: str | None = None`, `nota: str = ""`.
  - `class SeccionVitrina(_Seccion)`: `tipo: Literal["vitrina"]`, `introduccion: str = ""`, `sitios: list[Sitio] = []`, `cierre: str = ""`. `tiene_contenido()` es `bool(sitios)`. `nombres_de_fotos()` da `antes` y `despues` de cada pantalla, y `captura` y `captura_flotante`, en orden.
  - `class Monitor(_Modelo)`: `nombre: str`, `programa: str = ""`, `foto: str | None = None`, `proyecto: str = ""`, `ancla: str = ""`, `instagram: str = ""`.
  - `class SeccionMonitores(_Seccion)`: `tipo: Literal["monitores"]`, `introduccion: str = ""`, `monitores: list[Monitor] = []`. `tiene_contenido()` es `bool(monitores)`. `nombres_de_fotos()` da las fotos.
  - `fotos_de_retrato(edicion)` suma las fotos de los monitores y las de las pantallas `celular=True`.
  - Validador del campo `instagram` (en `PersonaCredito` y `Monitor`): quita la dirección `https://(www.)instagram.com/`, la `@` y la barra final. El resultado debe cumplir `^[A-Za-z0-9._]{1,30}$`; si no, el error es «el Instagram debe ser un usuario, como suaa_35».
  - `Edicion` valida que cada `Monitor.ancla` no vacía exista entre los `Sitio.ancla` de sus vitrinas. Error: «El monitor «<nombre>» lleva a «#<ancla>», que no es ningún bloque de una vitrina».

- [ ] **Step 1: Write the failing tests**

```python
def test_vitrina_se_carga_y_nombra_sus_fotos(carpeta_edicion):
    edicion = edicion_con_vitrina(carpeta_edicion)
    vitrina = next(s for s in edicion.secciones if s.tipo == "vitrina")
    assert [p.etiqueta_corta for p in vitrina.sitios[0].pantallas] == ["Portada", "Celular"]
    assert vitrina.nombres_de_fotos() == ["a1.jpg", "d1.jpg", "a2.jpg", "d2.jpg", "cap.jpg", "flo.jpg"]

@pytest.mark.parametrize("escrito", ["suaa_35", "@suaa_35", "https://www.instagram.com/suaa_35/", "instagram.com/suaa_35"])
def test_instagram_se_guarda_como_usuario(escrito):
    assert Monitor(nombre="X", instagram=escrito).instagram == "suaa_35"

def test_instagram_invalido_dice_como_es():
    with pytest.raises(ValidationError, match="usuario, como suaa_35"):
        Monitor(nombre="X", instagram="no vale con espacios")

def test_enlace_de_sitio_solo_https():
    with pytest.raises(ValidationError):
        Sitio(ancla="a", nombre="A", enlace="http://emprendelab.co")

def test_monitor_con_ancla_inexistente_no_carga(carpeta_edicion):
    def mal(datos): datos["secciones"][-1]["monitores"][0]["ancla"] = "nexo-humbolt"
    with pytest.raises(ValidationError, match="nexo-humbolt"):
        edicion_con_monitores(carpeta_edicion, mal)

def test_retratos_incluyen_monitores_y_celulares(carpeta_edicion):
    edicion = edicion_con_monitores(carpeta_edicion)
    assert {"a2.jpg", "d2.jpg", "monitor-a.jpg"} <= set(fotos_de_retrato(edicion))
```

`VITRINA` en `conftest.py` tiene un sitio `ancla="sitio-web"` con dos pantallas (la segunda `celular=true`, `pestana="Celular"`; fotos `a1/d1/a2/d2.jpg`), y otro sitio `ancla="nexo-humboldt"` con `captura="cap.jpg"` y `captura_flotante="flo.jpg"`. `MONITORES` tiene dos monitores: uno con `foto="monitor-a.jpg"` y `ancla="nexo-humboldt"`, y otro sin proyecto. `edicion_con_monitores` agrega `VITRINA` y `MONITORES` al final de las secciones.

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_semestral_modelo.py -q`
Expected: FAIL (`ImportError` de `Monitor` y `Sitio`)

- [ ] **Step 3: Implement the classes, the validators and `fotos_de_retrato` in `modelo.py`**

Los validadores van con `field_validator("instagram")` y `field_validator("enlace")`, como `Video._solo_https`. La validación de anclas va en un `model_validator(mode="after")` de `Edicion`. Agregar `SeccionVitrina | SeccionMonitores` a la unión `Seccion`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_semestral_modelo.py -q`
Expected: PASS

- [ ] **Step 5: Commit** — `feat(semestral): tipos vitrina y monitores en el modelo`

### Task 2: Plantilla del apartado `vitrina`

**Files:**
- Create: `src/boletin_semestral/plantillas/_vitrina.html.j2`
- Modify: `src/boletin_semestral/plantillas/_dibujos.html.j2` (trazos de `"navegador"`, como en la maqueta: ventana, barra, dos puntos, cursor rojo)
- Modify: `src/boletin_semestral/render.py` (filtro `instagram_url`)
- Test: `tests/test_semestral_render.py`

**Interfaces:**
- Consumes: `SeccionVitrina`, `Sitio`, `Pantalla`, `Credito` (Tarea 1); el filtro `qr` que ya existe.
- Produces (clases que usan el CSS y el script de la Tarea 3):
  - `article.sitio#<ancla>` (`.sitio--invertido` en los sitios pares) con `.sitio__medios` y `.sitio__texto`.
  - `.carrusel[data-carrusel]` con:
    - `.marco > .marco__barra` (`.marco__url [data-url]` y `.marco__cuenta [data-cuenta]`);
    - `.carrusel__escena`;
    - una `.pantalla` por cada pantalla, con `data-direccion`, `data-nombre` y `data-cambio`; la primera lleva `.activa`;
    - comparador: `.comparador[data-comparador]` con `img.comparador__despues`, `img.comparador__antes`, chips `.chip--antes` y `.chip--despues`, `.comparador__linea`, `.comparador__perilla` e `input.comparador__control[type=range]` (de 0 a 100, valor 50, `aria-label="Comparar antes y después: <nombre>"`);
    - celular: `.celulares` con dos `figure.celular` y su `figcaption`;
    - `.pantalla__pie` con el nombre de la pantalla, que solo se imprime;
    - `button.carrusel__flecha[data-ir="-1"|"1"]`, `.carrusel__pestanas` (botones) y `p.carrusel__cambio[aria-live=polite]`. Si hay una sola pantalla, no salen flechas, pestañas ni contador.
  - `.cifras-cambio > .cifra-cambio`, con `s` (antes), `em` («→») y el valor de después.
  - `.creditos > .credito`: `small` para el rol y los nombres en `strong`; el Instagram es `a.instagram[href]`.
  - `a.boton.sitio__boton` (con `target=_blank rel=noopener`) y su gemelo de papel `.sitio__direccion.solo-papel`, con el texto de la dirección y el QR (`enlace | qr(ajustable=True)`).
  - Sitio sin pantallas: `.marco` con `img.sitio__captura` y `img.sitio__flotante`.
  - `p.vitrina__cierre` con `cierre | parrafos`.
  - `instagram_url(usuario: str) -> str` devuelve `"https://www.instagram.com/" + usuario + "/"`.

- [ ] **Step 1: Write the failing tests**

```python
def test_vitrina_dibuja_el_carrusel(carpeta_edicion):
    html = HTMLParser(renderizar(edicion_con_vitrina(carpeta_edicion), Modo.FINAL))
    pantallas = html.css(".carrusel .pantalla")
    assert len(pantallas) == 2 and "activa" in pantallas[0].attributes["class"]
    assert html.css_first(".marco__url [data-url]").text() == "emprendelab.co"
    assert html.css_first(".comparador__control").attributes["value"] == "50"
    assert len(html.css(".carrusel__pestanas button")) == 2
    assert html.css_first(".pantalla .celulares") is not None

def test_carrusel_de_una_pantalla_sin_controles(carpeta_edicion):
    def una(datos): datos["secciones"][-1]["sitios"][0]["pantallas"] = datos["secciones"][-1]["sitios"][0]["pantallas"][:1]
    html = HTMLParser(renderizar(edicion_con_vitrina(carpeta_edicion, una), Modo.FINAL))
    assert html.css(".carrusel__flecha") == [] and html.css_first(".carrusel__pestanas") is None
    assert html.css_first("[data-cuenta]") is None

def test_creditos_boton_y_qr(carpeta_edicion):
    html = HTMLParser(renderizar(edicion_con_vitrina(carpeta_edicion), Modo.FINAL))
    assert html.css_first("a.instagram").attributes["href"] == "https://www.instagram.com/suaa_35/"
    boton = html.css_first("a.sitio__boton")
    assert boton.attributes["rel"] == "noopener" and boton.attributes["target"] == "_blank"
    assert html.css_first(".sitio__direccion.solo-papel svg") is not None

def test_vitrina_escapa_y_pone_negrita_en_el_cierre(carpeta_edicion):
    def cierre(datos): datos["secciones"][-1]["cierre"] = "Retos con **Lenus** <b>x</b>"
    crudo = renderizar(edicion_con_vitrina(carpeta_edicion, cierre), Modo.FINAL)
    assert "<strong>Lenus</strong>" in crudo and "&lt;b&gt;" in crudo
```

(`VITRINA` lleva `creditos` con `instagram="suaa_35"` y `enlace="https://emprendelab.co/"` en el primer sitio.)

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_semestral_render.py -q -k "vitrina or carrusel or creditos"`
Expected: FAIL (`TemplateNotFound: _vitrina.html.j2`)

- [ ] **Step 3: Write `_vitrina.html.j2`, the «navegador» strokes and `instagram_url`; register the filter in `_ENTORNO`**

Las flechas usan los mismos SVG de la maqueta. La barra del marco lleva tres puntos, un candado y la dirección.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_semestral_render.py -q`
Expected: PASS (las pruebas viejas también; la que recorre todos los dibujos cubre «navegador»)

- [ ] **Step 5: Commit** — `feat(semestral): plantilla del apartado vitrina`

### Task 3: Estilo del apartado `vitrina` y script del carrusel

**Files:**
- Modify: `src/boletin_semestral/estaticos/estilo.css` (bloque nuevo «Apartado vitrina», con `@media screen` y `@media print`)
- Create: `src/boletin_semestral/estaticos/vitrina.js`
- Modify: `src/boletin_semestral/plantillas/boletin.html.j2` (`<script src="vitrina.js" defer>`), `src/boletin_semestral/render.py` (`copiar_estaticos` copia `vitrina.js`)
- Test: `tests/test_semestral_web.py`, `tests/test_semestral_render.py::test_copiar_estaticos`

**Interfaces:**
- Consumes: las clases de la Tarea 2.
- Produces:
  - `vitrina.js` pone `html.con-vitrina`; sin esa clase, el CSS oculta flechas, pestañas y la línea «qué cambió».
  - `ir(carrusel, i)` cambia `.activa`, el texto de `[data-url]` y `[data-cuenta]` («n / N»), la pestaña activa y `.carrusel__cambio` («<strong>Nombre.</strong> cambio»), y devuelve la línea al 50 %.
  - El control `range` mueve `--p` en su `.comparador`; arrastrar con el puntero sobre la imagen también (con `touch-action: pan-y`).
  - Con el carrusel enfocado, ← y → cambian de pantalla.
  - La primera vez que el carrusel entra en pantalla, `.comparador` recibe `.pista` (vaivén 50 → 34 → 64 → 50 % en 1,1 s); con «reducir movimiento», nunca.
  - Los enlaces `a[href^="#"].resalta` llevan con desplazamiento suave a su destino, que recibe `.resaltado` durante 1,4 s. Lo usa la Tarea 4.

Medidas de pantalla, de la maqueta:
- zigzag con columnas `7fr 5fr` (`5fr 7fr` si es invertido);
- escena con `aspect-ratio: 1080 / 863`;
- flechas de 42 px;
- teléfono de 7 px de borde y 26 px de radio;
- fundido de 0,35 s.

En el celular (máximo 699 px): una columna; las pestañas en una fila que se desplaza de lado (`overflow-x: auto; flex-wrap: nowrap`); la dirección con `text-overflow: ellipsis`.

En impresión:
- solo `.solo-papel`;
- la primera pantalla, a lo ancho y partida al 50 % (`--p: 50%` fijo);
- las demás, en una cuadrícula de dos columnas: cada comparador muestra sus dos imágenes lado a lado y sin recorte, con el `.pantalla__pie` debajo;
- `.sitio` y cada `.pantalla` con `break-inside: avoid`;
- `.pagina.seccion--vitrina` con `break-inside: auto`, para que pueda ocupar varias hojas sin partir ningún bloque.

- [ ] **Step 1: Write the failing browser tests** (con el ayudante de `test_semestral_web.py` que arma la página en `tmp_path` y la abre con Chromium)

```python
def test_flechas_y_pestanas_cambian_de_pantalla(pagina_vitrina):
    pagina_vitrina.click(".carrusel__flecha[data-ir='1']")
    assert pagina_vitrina.text_content("[data-cuenta]") == "2 / 2"
    assert pagina_vitrina.text_content("[data-url]") == "emprendelab.co/ruta-de-emprendimiento"
    pagina_vitrina.click(".carrusel__pestanas button >> nth=0")
    assert pagina_vitrina.text_content("[data-cuenta]") == "1 / 2"

def test_teclado_y_control_del_comparador(pagina_vitrina):
    pagina_vitrina.focus(".carrusel"); pagina_vitrina.keyboard.press("ArrowRight")
    assert pagina_vitrina.text_content("[data-cuenta]") == "2 / 2"
    pagina_vitrina.keyboard.press("ArrowLeft")
    pagina_vitrina.fill(".pantalla.activa .comparador__control", "20")
    assert pagina_vitrina.eval_on_selector(".pantalla.activa .comparador", "c => c.style.getPropertyValue('--p')") == "20%"

def test_sin_script_primera_pantalla_y_sin_flechas(pagina_vitrina_sin_js):
    assert pagina_vitrina_sin_js.is_visible(".pantalla.activa")
    assert not pagina_vitrina_sin_js.is_visible(".carrusel__flecha")

def test_al_imprimir_se_ven_todas_las_pantallas(pagina_vitrina):
    pagina_vitrina.emulate_media(media="print")
    assert all(p.is_visible() for p in pagina_vitrina.query_selector_all(".carrusel .pantalla"))
    assert not pagina_vitrina.is_visible(".carrusel__flecha")

def test_reducir_movimiento_sin_pista(pagina_vitrina_quieta):
    assert pagina_vitrina_quieta.query_selector(".comparador.pista") is None
```

(Fixtures: `pagina_vitrina`, `pagina_vitrina_sin_js` (`java_script_enabled=False`) y `pagina_vitrina_quieta` (`reduced_motion="reduce"`). La segunda pantalla de `VITRINA` lleva `direccion="emprendelab.co/ruta-de-emprendimiento"`.)

- [ ] **Step 2: Run tests to verify they fail**

Run: `BOLETIN_CHROMIUM=… uv run pytest tests/test_semestral_web.py -q -k "pantalla or teclado or script or imprimir or movimiento"`
Expected: FAIL

- [ ] **Step 3: Write the CSS block, `vitrina.js`, the `<script>` and the copy in `copiar_estaticos`**

`vitrina.js`, con la estructura de `movimiento.js`: una IIFE, sale si no hay `querySelector` y usa `IntersectionObserver` para la pista.

- [ ] **Step 4: Run all tests**

Run: `BOLETIN_CHROMIUM=… uv run pytest -q`
Expected: PASS

- [ ] **Step 5: Commit** — `feat(semestral): carrusel antes y después con su versión de papel`

### Task 4: Apartado `monitores` con fotos pequeñas

**Files:**
- Create: `src/boletin_semestral/plantillas/_monitores.html.j2`
- Modify: `src/boletin_semestral/estaticos/estilo.css` (bloque «Monitores»; suma `.seccion--monitores` a la lista de franjas con tapiz, junto a `.seccion--docentes`), `src/boletin_semestral/estaticos/movimiento.js` (`.monitor` en «fichas que suben»)
- Test: `tests/test_semestral_render.py`, `tests/test_semestral_web.py`

**Interfaces:**
- Consumes: `SeccionMonitores`, `Monitor` (Tarea 1), `instagram_url` (Tarea 2) y `.resalta` (Tarea 3).
- Produces: `ul.monitores > li.monitor`, con:
  - `img.monitor__foto` (redonda, 112 px en pantalla y 26 mm en papel; sin foto, `.monitor__iniciales`);
  - un anillo fino `--azul-claro` y una estrella de trazo roja pequeña;
  - `.monitor__programa` (letra manuscrita roja) y `h3.monitor__nombre`;
  - si hay `proyecto`: `small` «Su proyecto» y `a.monitor__proyecto.resalta[href="#<ancla>"]` (o un `span` si no hay ancla);
  - si hay `instagram`: `a.instagram`.

Tres por fila en pantalla ancha y una por fila hasta 699 px; en papel, tres por fila.

- [ ] **Step 1: Write the failing tests**

```python
def test_monitores_tarjetas(carpeta_edicion):
    html = HTMLParser(renderizar(edicion_con_monitores(carpeta_edicion), Modo.FINAL))
    tarjetas = html.css("li.monitor")
    assert [t.css_first(".monitor__nombre").text() for t in tarjetas] == ["Sebastián Ordóñez", "Santiago Rojas Zabala"]
    assert tarjetas[0].css_first("a.monitor__proyecto").attributes["href"] == "#nexo-humboldt"
    assert tarjetas[1].css_first(".monitor__proyecto") is None
    assert tarjetas[1].css_first("a.instagram") is None
```

```python
def test_proyecto_del_monitor_lleva_y_resalta(pagina_monitores):
    pagina_monitores.click("a.monitor__proyecto")
    pagina_monitores.wait_for_selector("#nexo-humboldt.resaltado")
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_semestral_render.py -q -k monitores`
Expected: FAIL (`TemplateNotFound`)

- [ ] **Step 3: Write `_monitores.html.j2`, the CSS block and the line in `movimiento.js`**

- [ ] **Step 4: Run all tests**

Run: `BOLETIN_CHROMIUM=… uv run pytest -q`
Expected: PASS

- [ ] **Step 5: Commit** — `feat(semestral): apartado de monitores con foto, proyecto e Instagram`

### Task 5: Contenido del Vol. 8, imágenes y manual

**Files:**
- Create in `datos/semestral/2026-2/fotos/`, copiadas de `.superpowers/brainstorm/1382-1797007964/content/`:
  - `elab-<p>-antes.jpg` y `elab-<p>-despues.jpg`, que salen de `p-<p>-antes.jpg` y `p-<p>-despues.jpg`, para `<p>` = portada, ruta, nosotros, cursos, tienda, pie, celular y pago;
  - `nexo-portada.jpg` y `nexo-conversacion.jpg`.
- Modify: `datos/semestral/2026-2/edicion.toml`, `docs/manual-boletin-semestral.md` (cómo llenar `vitrina` y `monitores`)
- Test: `tests/test_semestral_fotos.py`

**Interfaces:**
- Consumes: todo lo anterior.

- [ ] **Step 1: Write the failing test** — la captura de *Cursos* está tapada

```python
def test_captura_de_cursos_tapada():
    imagen = Image.open(RAIZ / "datos/semestral/2026-2/fotos/elab-cursos-antes.jpg").convert("RGB")
    r, g, b = imagen.getpixel((230, 445))
    assert abs(r - 208) < 14 and abs(g - 213) < 14 and abs(b - 221) < 14
```

- [ ] **Step 2: Run it to verify it fails** — `uv run pytest tests/test_semestral_fotos.py -q -k cursos`. Expected: FAIL (`FileNotFoundError`)

- [ ] **Step 3: Copy the images and edit `edicion.toml`**

- `estado = "borrador"` hasta que lleguen las fotos de los monitores.
- La sección `vitrina`, entre «Ruta de emprendimiento» y «Monitores», con el sitio `ancla = "emprendelab-co"`, que lleva los textos, las 8 pantallas (nombres, `pestana`, direcciones y «qué cambió» del diseño, incluidas las direcciones comprobadas), las cifras, los créditos, la nota de las capturas, el sitio `nexo-humboldt` y `cierre` = «Además, se desarrollaron retos empresariales con **Lenus Capital Partners** y **Eje Mágico Travel**, para aportar al fortalecimiento empresarial de la región.».
- La sección `texto` de «Monitores» pasa a `tipo = "monitores"`, en el orden Sebastián Ordóñez (Ingeniería de Software, proyecto «Nexo Humboldt», ancla `nexo-humboldt`), Santiago Rojas Zabala (Ingeniería Industrial, sin proyecto) y Juan José Sua Gómez (Ingeniería de Software, proyecto «Rediseño de emprendelab.co», ancla `emprendelab-co`, instagram `suaa_35`). Fotos: `monitor-sebastian-ordonez.jpg`, `monitor-santiago-rojas-zabala.jpg`, `monitor-juan-jose-sua-gomez.jpg`.
- Mientras no estén las tres fotos: `pendiente = "Faltan las fotos de los monitores (monitor-*.jpg en fotos/)."`.
- Actualizar el comentario de fuentes del comienzo del archivo.

- [ ] **Step 4: Run all tests and build the preview**

Run: `BOLETIN_CHROMIUM=… uv run pytest -q`, then `PYTHONUTF8=1 BOLETIN_CHROMIUM=… uv run python salida/armar_local.py armar 2026-2`
Expected: todo PASS. `salida/semestral/2026-2/` queda con el borrador y su PDF; el único pendiente es el de las fotos de los monitores.

- [ ] **Step 5: Commit** — `chore(semestral): apartado EmprendeLab y monitores en el Vol. 8`

### Task 6: Revisión en el navegador y publicación

**Files:** los que pidan los arreglos que salgan de la revisión.

- [ ] **Step 1: Revisar la vista previa en el navegador**
  - En computador (1366 × 860) y en celular (375 × 812): el carrusel, las pestañas, el arrastre, «Su proyecto» y el riel con «EmprendeLab».
  - En el PDF: hojas sin huecos, ningún bloque partido, todas las pantallas como pares, QR legibles.
  - Mirar el movimiento cuadro a cuadro, como dice la memoria del proyecto, y comparar con `todo-junto.html`.
- [ ] **Step 2: Arreglar lo que falle, con su prueba cuando sea comportamiento, y volver a correr todo.**
- [ ] **Step 3: Cuando estén las fotos de los monitores:** quitar el `pendiente`, poner `estado = "aprobada"`, armar (genera `publicada/`) y revisar la versión publicada.
- [ ] **Step 4: Commit y PR** solo con el visto bueno del usuario: rama `feat/emprendelab-monitores` hacia `main`. Al fusionarse, GitHub Pages publica el Vol. 8 actualizado.
