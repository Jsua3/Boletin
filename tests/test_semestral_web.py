"""La web del boletín en un navegador de verdad: disposición, navegación e impresión.

Se saltan si no hay Chromium; `BOLETIN_CHROMIUM` permite usar otro ejecutable (ver conftest).
"""

import json
import os
import re
from pathlib import Path

import pytest
from conftest import (
    DOCENTES,
    edicion_con_docentes,
    edicion_con_sistema,
    escribir_edicion,
    foto_jpg,
    leer_datos,
)
from playwright.sync_api import Browser, Page

from boletin_semestral import pdf
from boletin_semestral.edicion import cargar
from boletin_semestral.modelo import Edicion
from boletin_semestral.render import Modo

LINEA_BASE = Path(__file__).parent / "datos" / "impresion_base.json"

# Lo que se mide para saber si la impresión cambió: una caja por cada elemento de estos.
SELECTORES = [
    ".pagina",
    ".antetitulo",
    ".titulo",
    ".regla",
    ".cuerpo p",
    "figure img",
    "figcaption",
    ".cifra",
    ".franja",
    ".proyecto",
    ".grupo",
    ".indicador",
    ".fila",
    ".video",
    ".video__impreso",
    ".portada__foto",
    ".marca",
    ".portada__titular",
    ".portada__pie",
    ".firma",
    ".contraportada__cuerpo",
]

_FIRMA = """(selectores) => [...document.querySelectorAll('main.boletin *')].flatMap((el) => {
    const i = selectores.findIndex((s) => el.matches(s));
    if (i < 0) return [];
    const r = el.getBoundingClientRect();
    return [[i, r.x, r.y + scrollY, r.width, r.height].map(Math.round)];
})"""

_CAJA = """([selector, n]) => {
    const r = document.querySelectorAll(selector)[n].getBoundingClientRect();
    return {x: r.x, y: r.y, ancho: r.width, alto: r.height, derecha: r.right, abajo: r.bottom};
}"""


def _abrir(
    navegador: Browser,
    html: Path,
    ancho: int,
    alto: int = 900,
    ancla: str = "",
    guion: str = "",
    **contexto,
) -> tuple[Page, list[str]]:
    """Abre la página a ese tamaño y devuelve también la lista viva de errores del navegador.

    `guion` es JavaScript que corre antes que la página; `contexto` va a `new_context`.
    """
    ctx = navegador.new_context(viewport={"width": ancho, "height": alto}, **contexto)
    if guion:
        ctx.add_init_script(guion)
    # Sin red: lo que no sea un archivo local (el reproductor de YouTube) se responde vacío.
    ctx.route(
        "**/*",
        lambda ruta: (
            ruta.continue_()
            if ruta.request.url.startswith("file:")
            else ruta.fulfill(status=200, content_type="text/html", body="")
        ),
    )
    pagina = ctx.new_page()
    errores: list[str] = []
    pagina.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)
    pagina.on("pageerror", lambda e: errores.append(str(e)))
    pagina.goto(html.as_uri() + ancla)
    pagina.wait_for_load_state("networkidle")
    pagina.evaluate("document.fonts.ready.then(() => true)")
    return pagina, errores


def _caja(pagina: Page, selector: str, n: int = 0) -> dict:
    """La caja del n-ésimo elemento que cumple el selector, en píxeles de la ventana."""
    return pagina.evaluate(_CAJA, [selector, n])


@pytest.mark.parametrize("ancho", [1280, 820, 390])
def test_la_pagina_abre_sin_errores(navegador, carpeta_edicion, tmp_path, ancho):
    html = escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")

    _, errores = _abrir(navegador, html, ancho)

    assert errores == []


def test_la_impresion_no_cambia(navegador, carpeta_edicion, tmp_path):
    """El PDF sale de imprimir este HTML: la posición de cada elemento impreso no se mueve.

    `BOLETIN_LINEA_BASE=1` vuelve a escribir la referencia; solo tras un cambio querido del PDF.
    """
    html = escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, html, pdf._ANCHO_UTIL_PX, 1000)
    pagina.emulate_media(media="print")
    firma = pagina.evaluate(_FIRMA, SELECTORES)
    mayor = navegador.version.split(".")[0]

    if os.environ.get("BOLETIN_LINEA_BASE"):
        filas = ",\n".join(f"    {json.dumps(fila)}" for fila in firma)
        LINEA_BASE.parent.mkdir(exist_ok=True)
        LINEA_BASE.write_text(
            f'{{\n  "chromium": "{mayor}",\n  "firma": [\n{filas}\n  ]\n}}\n', encoding="utf-8"
        )
        pytest.skip("línea base escrita")

    base = json.loads(LINEA_BASE.read_text(encoding="utf-8"))
    if base["chromium"] != mayor:
        pytest.skip(f"la línea base es de Chromium {base['chromium']} y este es el {mayor}")

    assert len(firma) == len(base["firma"])
    for fila, esperada in zip(firma, base["firma"], strict=True):
        assert fila[0] == esperada[0]
        cerca = all(abs(a - b) <= 1 for a, b in zip(fila[1:], esperada[1:], strict=True))
        assert cerca, (SELECTORES[fila[0]], fila, esperada)


# ---------- Disposición del contenido ----------

_SIN_DESBORDE = "document.documentElement.scrollWidth <= document.documentElement.clientWidth"

_TEXTOS_CHICOS = """() => [...document.querySelectorAll('main.boletin *')]
    .filter((el) => el.offsetParent !== null)
    .filter((el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()))
    .filter((el) => parseFloat(getComputedStyle(el).fontSize) < 12)
    .map((el) => el.tagName + '.' + el.className + ' ' + getComputedStyle(el).fontSize)"""


def _edicion_amplia(carpeta_edicion) -> Edicion:
    """La edición de prueba con 4 cifras, 3 proyectos y dos secciones de texto (3 fotos y 1).

    Queda así: 01 Cifras, 02 Planeta (texto), 03 Emprendimiento (texto, invertida),
    04 Comunidades (proyectos), 05 Prácticas, 06 Videos y 07 Sistema.
    """
    datos = leer_datos(carpeta_edicion)
    cifras, texto, proyectos = datos["secciones"][:3]
    cifras["cifras"] = [
        {"valor": str(valor), "texto": f"cifra número {valor} del semestre"}
        for valor in (20, 4, 158, 21)
    ]
    parrafo = "Un párrafo sobre la jornada de siembra. " * 4
    texto["cuerpo"] = "\n\n".join([parrafo] * 4)
    texto["fotos"] = [
        {"archivo": "siembra.jpg", "pie": "Siembra"},
        {"archivo": "taller.jpg", "pie": "Taller"},
        {"archivo": "portada.jpg", "pie": "Grupo"},
    ]
    proyectos["proyectos"] = [
        dict(proyectos["proyectos"][0], nombre=f"Proyecto {n}") for n in (1, 2, 3)
    ]
    otra = dict(
        texto,
        etiqueta="Emprendimiento",
        titulo="Ruta de *emprendimiento*",
        fotos=[{"archivo": "taller.jpg", "pie": "Taller"}],
    )
    datos["secciones"].insert(2, otra)
    return Edicion.model_validate(datos)


def _filas(pagina: Page, selector: str, cuantos: int) -> list[int]:
    """La coordenada superior de los primeros elementos: iguales si comparten fila."""
    return [round(_caja(pagina, selector, n)["y"]) for n in range(cuantos)]


def test_en_computador_el_contenido_usa_el_ancho(navegador, carpeta_edicion, tmp_path):
    html = escribir_edicion(_edicion_amplia(carpeta_edicion), carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, html, 1440)

    assert _caja(pagina, "main.boletin")["ancho"] >= 1100
    assert len(set(_filas(pagina, ".cifra", 4))) == 1
    assert len(set(_filas(pagina, ".proyecto", 3))) == 1
    texto, fotos = "#seccion-02 .cuerpo", "#seccion-02 .foto-principal"
    assert _caja(pagina, texto)["derecha"] <= _caja(pagina, fotos)["x"]
    texto, fotos = "#seccion-03 .cuerpo", "#seccion-03 .foto-principal"
    assert _caja(pagina, fotos)["derecha"] <= _caja(pagina, texto)["x"]
    assert _caja(pagina, ".portada__cuerpo")["derecha"] <= _caja(pagina, ".portada__foto")["x"]
    assert (
        _caja(pagina, "#editorial .encabezado")["derecha"]
        <= _caja(pagina, "#editorial .cuerpo")["x"]
    )


def test_en_tableta_van_de_dos_en_dos(navegador, carpeta_edicion, tmp_path):
    html = escribir_edicion(_edicion_amplia(carpeta_edicion), carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, html, 820)

    cifras = _filas(pagina, ".cifra", 4)
    assert cifras[0] == cifras[1] < cifras[2] == cifras[3]
    proyectos = _filas(pagina, ".proyecto", 3)
    assert proyectos[0] == proyectos[1] < proyectos[2]


def test_en_celular_todo_va_en_una_columna(navegador, carpeta_edicion, tmp_path):
    html = escribir_edicion(_edicion_amplia(carpeta_edicion), carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, html, 390)

    assert pagina.evaluate(_SIN_DESBORDE)
    cifras = _filas(pagina, ".cifra", 4)
    assert cifras == sorted(set(cifras))
    assert _caja(pagina, ".cifra__valor")["derecha"] <= _caja(pagina, ".cifra__texto")["x"]
    proyectos = _filas(pagina, ".proyecto", 3)
    assert proyectos == sorted(set(proyectos))
    assert pagina.evaluate(
        "(() => { const f = document.querySelector('#seccion-02 .fotos-par');"
        " return f.scrollWidth > f.clientWidth; })()"
    )
    assert pagina.evaluate(_TEXTOS_CHICOS) == []


def test_portada_sin_foto_no_se_descuadra(navegador, carpeta_edicion, tmp_path):
    datos = leer_datos(carpeta_edicion)
    del datos["portada"]["foto"]
    edicion = Edicion.model_validate(datos)
    html = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web", Modo.BORRADOR)
    pagina, _ = _abrir(navegador, html, 1280)

    assert _caja(pagina, ".portada__cuerpo")["ancho"] >= 800
    assert pagina.evaluate(_SIN_DESBORDE)


# ---------- Navegación sin JavaScript ----------


def _web(carpeta_edicion, tmp_path) -> Path:
    return escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")


def test_sin_javascript_el_riel_es_una_lista_que_funciona(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(
        navegador,
        _web(carpeta_edicion, tmp_path),
        1280,
        java_script_enabled=False,
        reduced_motion="reduce",
    )

    riel = _caja(pagina, ".riel")
    assert round(riel["ancho"]) == 264
    assert round(riel["derecha"]) == 1280
    assert round(_caja(pagina, "main.boletin")["derecha"]) == round(riel["x"])

    pagina.click('.riel__lista a[href="#seccion-03"]')

    assert pagina.evaluate("location.hash") == "#seccion-03"
    assert 0 <= _caja(pagina, "#seccion-03")["y"] <= _caja(pagina, ".cabecera")["alto"] + 4


def test_sin_javascript_la_cabecera_ofrece_el_pdf(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(navegador, _web(carpeta_edicion, tmp_path), 390, java_script_enabled=False)

    assert pagina.locator(".cabecera__pdf").is_visible()
    assert _caja(pagina, ".cabecera__pdf")["alto"] >= 44
    assert not pagina.locator(".cabecera__secciones").is_visible()
    assert pagina.evaluate(_SIN_DESBORDE)


def test_la_cabecera_queda_fija(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(navegador, _web(carpeta_edicion, tmp_path), 1280, reduced_motion="reduce")

    pagina.evaluate("window.scrollTo(0, 2000)")

    assert pagina.evaluate("scrollY") == 2000
    assert round(_caja(pagina, ".cabecera")["y"]) == 0


def test_en_tableta_no_hay_riel(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(navegador, _web(carpeta_edicion, tmp_path), 820)

    assert not pagina.locator(".riel").is_visible()


# ---------- Cabecera viva y hoja de secciones (celular) ----------

_HOJA_ABIERTA = "document.querySelector('dialog.hoja').open"


def _celular(navegador, carpeta_edicion, tmp_path, **opciones) -> tuple[Page, list[str]]:
    web = _web(carpeta_edicion, tmp_path)
    return _abrir(navegador, web, 390, 844, reduced_motion="reduce", **opciones)


def test_secciones_abre_la_hoja_y_lleva_a_la_seccion(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _celular(navegador, carpeta_edicion, tmp_path)
    boton = _caja(pagina, ".cabecera__secciones")
    assert pagina.locator(".cabecera__secciones").is_visible()
    assert boton["ancho"] >= 44
    assert boton["alto"] >= 44

    pagina.click(".cabecera__secciones")

    assert pagina.evaluate(_HOJA_ABIERTA)
    altos = pagina.evaluate(
        "[...document.querySelectorAll('.hoja__lista a')]"
        ".map((a) => a.getBoundingClientRect().height)"
    )
    assert min(altos) >= 48

    pagina.click('.hoja__lista a[href="#seccion-03"]')
    pagina.wait_for_timeout(300)

    assert not pagina.evaluate(_HOJA_ABIERTA)
    assert abs(_caja(pagina, "#seccion-03")["y"] - _caja(pagina, ".cabecera")["alto"]) <= 4
    assert pagina.inner_text(".cabecera__num") == "03"
    assert pagina.inner_text(".cabecera__nombre") == "Comunidades"
    actuales = pagina.evaluate(
        "[...document.querySelectorAll('.hoja__lista a[aria-current]')].map((a) => a.hash)"
    )
    assert actuales == ["#seccion-03"]


def test_la_hoja_se_cierra_con_escape_y_devuelve_el_foco(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _celular(navegador, carpeta_edicion, tmp_path)
    pagina.click(".cabecera__secciones")
    assert pagina.evaluate(_HOJA_ABIERTA)

    pagina.keyboard.press("Escape")

    assert not pagina.evaluate(_HOJA_ABIERTA)
    assert "cabecera__secciones" in pagina.evaluate("document.activeElement.className")


def test_la_linea_de_avance_crece(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _celular(navegador, carpeta_edicion, tmp_path)
    assert _caja(pagina, ".cabecera__avance i")["ancho"] <= 1

    pagina.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    pagina.wait_for_timeout(300)

    lleno = _caja(pagina, ".cabecera")["ancho"]
    assert abs(_caja(pagina, ".cabecera__avance i")["ancho"] - lleno) <= 2


def test_al_abrir_con_ancla_la_cabecera_dice_la_seccion(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _celular(navegador, carpeta_edicion, tmp_path, ancla="#seccion-02")
    pagina.wait_for_timeout(300)

    assert pagina.inner_text(".cabecera__nombre") == "Planeta"


def test_sin_dialog_no_hay_boton(navegador, carpeta_edicion, tmp_path):
    sin_dialog = "delete HTMLDialogElement.prototype.showModal"
    pagina, errores = _celular(navegador, carpeta_edicion, tmp_path, guion=sin_dialog)

    assert not pagina.locator(".cabecera__secciones").is_visible()
    assert pagina.locator(".cabecera__pdf").is_visible()
    assert errores == []


# ---------- El riel de letras (computador) ----------

NOMBRES = [
    "Portada",
    "Editorial",
    "Cifras",
    "Planeta",
    "Comunidades",
    "Prácticas empresariales",
    "Videos",
    "Sistema",
]

_LETRAS = "document.querySelectorAll('.riel__letra').length"

# El giro de cada letra de una parte, en grados, leído de su transformación calculada.
_ANGULOS = """(parte) => [...document.querySelectorAll('.riel__letra')]
    .filter((letra) => parte === null || letra.dataset.parte === String(parte))
    .map((letra) => {
        const m = new DOMMatrix(getComputedStyle(letra).transform);
        return Math.round(Math.atan2(m.b, m.a) * 180 / Math.PI);
    })"""

_LLEVAR = """([selector, fraccion]) => {
    const arriba = document.querySelector(selector).getBoundingClientRect().top + scrollY;
    window.scrollTo({top: arriba - innerHeight * fraccion, behavior: 'instant'});
}"""


def _recorrer(pagina: Page, pasos: int = 12):
    """Baja por toda la página en pasos iguales y se detiene un momento en cada uno."""
    total = pagina.evaluate("document.documentElement.scrollHeight - innerHeight")
    for paso in range(pasos + 1):
        pagina.evaluate(f"window.scrollTo({{top: {total * paso / pasos}, behavior: 'instant'}})")
        pagina.wait_for_timeout(80)
        yield paso


def test_el_riel_crea_una_letra_por_caracter(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(navegador, _web(carpeta_edicion, tmp_path), 1280)

    assert "riel--vivo" in pagina.get_attribute(".riel", "class")
    assert pagina.evaluate(_LETRAS) == sum(len(n.replace(" ", "")) for n in NOMBRES)
    assert pagina.get_attribute(".riel__capa", "aria-hidden") == "true"
    assert pagina.locator(".riel__lista a").all_text_contents() == NOMBRES


def test_las_letras_son_las_mismas_al_desplazarse(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(navegador, _web(carpeta_edicion, tmp_path), 1280)
    antes = pagina.evaluate(
        "(window.__letras = [...document.querySelectorAll('.riel__letra')]).length"
    )
    assert antes > 0

    for _ in _recorrer(pagina):
        pass

    assert pagina.evaluate("window.__letras.every((letra) => letra.isConnected)")
    assert pagina.evaluate(_LETRAS) == antes


def test_el_titulo_actual_va_horizontal_y_el_siguiente_vertical(
    navegador, carpeta_edicion, tmp_path
):
    pagina, _ = _abrir(navegador, _web(carpeta_edicion, tmp_path), 1280)

    pagina.evaluate(_LLEVAR, ["#seccion-03", 0.8])
    pagina.wait_for_timeout(700)

    actual, siguiente = pagina.evaluate(_ANGULOS, 3), pagina.evaluate(_ANGULOS, 4)
    assert actual
    assert all(abs(angulo) <= 1 for angulo in actual)
    assert siguiente
    assert all(abs(angulo + 90) <= 1 for angulo in siguiente)


def test_clic_en_el_riel_lleva_a_la_seccion(navegador, carpeta_edicion, tmp_path):
    web = _web(carpeta_edicion, tmp_path)
    pagina, _ = _abrir(navegador, web, 1280, reduced_motion="reduce")
    enlace = '.riel__lista a[href="#seccion-04"]'

    pagina.click(enlace)
    pagina.wait_for_timeout(300)

    assert abs(_caja(pagina, "#seccion-04")["y"] - _caja(pagina, ".cabecera")["alto"]) <= 4
    assert pagina.get_attribute(enlace, "aria-current") == "true"


def test_al_abrir_con_ancla_el_riel_muestra_esa_seccion(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(navegador, _web(carpeta_edicion, tmp_path), 1280, ancla="#seccion-03")
    pagina.wait_for_timeout(800)

    enlace = '.riel__lista a[href="#seccion-03"]'
    assert pagina.get_attribute(enlace, "aria-current") == "true"
    angulos = pagina.evaluate(_ANGULOS, 4)
    assert angulos
    assert all(abs(angulo) <= 1 for angulo in angulos)


def test_con_movimiento_reducido_no_hay_letras_giradas(navegador, carpeta_edicion, tmp_path):
    web = _web(carpeta_edicion, tmp_path)
    pagina, _ = _abrir(navegador, web, 1280, reduced_motion="reduce")
    assert pagina.evaluate(_LETRAS) > 0

    for _ in _recorrer(pagina):
        assert set(pagina.evaluate(_ANGULOS, None)) == {0}


def test_cruzar_1100_px_no_duplica_letras(navegador, carpeta_edicion, tmp_path):
    pagina, errores = _abrir(navegador, _web(carpeta_edicion, tmp_path), 1280)
    antes = pagina.evaluate(_LETRAS)
    assert antes > 0

    pagina.set_viewport_size({"width": 800, "height": 900})
    pagina.wait_for_timeout(300)
    assert not pagina.locator(".riel").is_visible()
    assert pagina.evaluate(_LETRAS) == 0

    pagina.set_viewport_size({"width": 1280, "height": 900})
    pagina.wait_for_timeout(300)
    assert pagina.evaluate(_LETRAS) == antes
    assert errores == []


def test_nombre_largo_no_se_sale_del_riel(navegador, carpeta_edicion, tmp_path):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][1]["etiqueta"] = "Internacionalizacionesextraordinarias & <co>"
    edicion = Edicion.model_validate(datos)
    web = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web")
    pagina, errores = _abrir(navegador, web, 1280, ancla="#seccion-02", reduced_motion="reduce")
    pagina.wait_for_timeout(400)

    fuera = pagina.evaluate(
        """() => {
            const riel = document.querySelector('.riel').getBoundingClientRect();
            return [...document.querySelectorAll('.riel__letra[data-parte="3"]')]
                .map((letra) => letra.getBoundingClientRect())
                .filter((c) => c.left < riel.left - 1 || c.right > riel.right + 1
                    || c.top < riel.top - 1 || c.bottom > riel.bottom + 1).length;
        }"""
    )
    assert (
        pagina.evaluate("document.querySelectorAll('.riel__letra[data-parte=\"3\"]').length") > 30
    )
    assert fuera == 0
    assert errores == []


def test_edicion_sin_secciones_no_falla(navegador, carpeta_edicion, tmp_path):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"] = []
    edicion = Edicion.model_validate(datos)
    web = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web", Modo.BORRADOR)

    pagina, errores = _abrir(navegador, web, 1280)

    assert errores == []
    assert pagina.evaluate(_LETRAS) == len("Portada") + len("Editorial")


# ---------- Apartado del sistema ----------


def test_sistema_en_celular_no_se_desborda(navegador, carpeta_edicion, tmp_path):
    edicion = edicion_con_sistema(carpeta_edicion)
    web = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web")

    pagina, errores = _abrir(navegador, web, 390, 844, ancla="#seccion-07")

    assert pagina.evaluate(_SIN_DESBORDE)
    assert pagina.evaluate(_TEXTOS_CHICOS) == []
    assert errores == []


def test_sistema_cabe_en_una_hoja_al_imprimir(navegador, carpeta_edicion, tmp_path):
    edicion = edicion_con_sistema(carpeta_edicion)
    web = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, web, pdf._ANCHO_UTIL_PX, 1000)

    pagina.emulate_media(media="print")

    alto = pagina.evaluate("document.getElementById('seccion-07').offsetHeight")
    assert alto <= pdf._ALTO_UTIL_PX


def test_docentes_en_celular_no_se_desborda(navegador, carpeta_edicion, tmp_path):
    edicion = edicion_con_docentes(carpeta_edicion)
    web = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web")

    pagina, errores = _abrir(navegador, web, 390, 844, ancla="#seccion-07")

    assert pagina.evaluate(_SIN_DESBORDE)
    assert pagina.evaluate(_TEXTOS_CHICOS) == []
    assert errores == []
    columnas = pagina.evaluate(
        "getComputedStyle(document.querySelector('.docentes')).gridTemplateColumns"
    )
    assert len(columnas.split()) == 2


def test_docentes_caben_en_una_hoja_al_imprimir(navegador, carpeta_edicion, tmp_path):
    # El peor caso razonable: seis docentes, cada uno con dos proyectos de nombre largo.
    largos = [
        "Fortalecimiento organizativo y digitalización de la economía popular del Quindío",
        "Articulación de PRAE con biodiversidad y avifauna en 4 colegios del Quindío",
    ]
    seis = [
        {
            "nombre": f"Docente de nombre largo {n}",
            "foto": f"docente-{'uno' if n % 2 else 'dos'}.jpg",
            "proyectos": largos,
        }
        for n in range(1, 7)
    ]
    edicion = edicion_con_docentes(carpeta_edicion, dict(DOCENTES, docentes=seis))
    web = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, web, pdf._ANCHO_UTIL_PX, 1000)

    pagina.emulate_media(media="print")

    alto = pagina.evaluate("document.getElementById('seccion-07').offsetHeight")
    assert alto <= pdf._ALTO_UTIL_PX


# ---------- Hojas del PDF: sin páginas a medio llenar ----------


def _con(carpeta_edicion, *secciones) -> Edicion:
    """La edición de prueba con estos apartados al final (el primero queda como el 07)."""
    datos = leer_datos(carpeta_edicion)
    datos["secciones"].extend(secciones)
    return Edicion.model_validate(datos)


def _corto(n: int) -> dict:
    return {
        "tipo": "proyectos",
        "etiqueta": f"Corto {n}",
        "titulo": f"Apartado *corto {n}*",
        "proyectos": [{"nombre": "Proyecto breve", "descripcion": "Una línea."}],
    }


_MEDIANO = {
    "tipo": "texto",
    "etiqueta": "Mediano",
    "titulo": "Apartado *mediano*",
    "cuerpo": "\n\n".join(
        ["Texto de relleno que ocupa varias líneas del ancho de la hoja impresa. " * 4] * 9
    ),
}


def _hojas(navegador, edicion, carpeta_edicion, destino) -> int:
    """Cuántas hojas tiene el PDF de la edición, impreso como lo hace `pdf.generar_pdf`."""
    web = escribir_edicion(edicion, carpeta_edicion, destino)
    pagina, _ = _abrir(navegador, web, pdf._ANCHO_UTIL_PX, 1000)
    pagina.emulate_media(media="print")
    datos = pagina.pdf(format="A4", print_background=True, margin=pdf._MARGENES)
    return len(re.findall(rb"/Type\s*/Page[^s]", datos))


def test_mosaico_pone_las_fotos_arriba_y_juntas(navegador, carpeta_edicion, tmp_path):
    for nombre in ("a.jpg", "b.jpg", "c.jpg"):
        foto_jpg(carpeta_edicion / "fotos" / nombre)
    tres_fotos = {
        "tipo": "texto",
        "etiqueta": "Mosaico",
        "titulo": "Con *tres fotos*",
        "cuerpo": "Un párrafo.",
        "fotos": [{"archivo": n, "pie": n} for n in ("a.jpg", "b.jpg", "c.jpg")],
    }
    web = escribir_edicion(_con(carpeta_edicion, tres_fotos), carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, web, pdf._ANCHO_UTIL_PX, 1000)

    pagina.emulate_media(media="print")

    caja = {
        sel: pagina.locator(f"#seccion-07 {sel}").bounding_box()
        for sel in (".foto-principal", ".fotos-par", ".cuerpo")
    }
    principal, par, cuerpo = caja[".foto-principal"], caja[".fotos-par"], caja[".cuerpo"]
    assert par["x"] >= principal["x"] + principal["width"] - 1
    assert abs(par["y"] - principal["y"]) <= 2
    assert cuerpo["y"] >= max(principal["y"] + principal["height"], par["y"] + par["height"]) - 1


def test_apartado_corto_comparte_hoja(navegador, carpeta_edicion, tmp_path):
    uno = _hojas(navegador, _con(carpeta_edicion, _corto(1)), carpeta_edicion, tmp_path / "a")

    dos = _hojas(
        navegador, _con(carpeta_edicion, _corto(1), _corto(2)), carpeta_edicion, tmp_path / "b"
    )

    assert dos == uno


def test_apartado_que_no_cabe_empieza_hoja_nueva(navegador, carpeta_edicion, tmp_path):
    # Guarda contra hojas en blanco: el apartado que no cabe suma exactamente una hoja.
    uno = _hojas(navegador, _con(carpeta_edicion, _corto(1)), carpeta_edicion, tmp_path / "a")

    con_mediano = _hojas(
        navegador, _con(carpeta_edicion, _corto(1), _MEDIANO), carpeta_edicion, tmp_path / "b"
    )

    assert con_mediano == uno + 1


def test_contraportada_sin_foto_baja_al_pie(navegador, carpeta_edicion, tmp_path):
    web = escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, web, pdf._ANCHO_UTIL_PX, 1000)

    pagina.emulate_media(media="print")

    hoja = pagina.locator("#contraportada").bounding_box()
    cuerpo = pagina.locator(".contraportada__cuerpo").bounding_box()
    pie = cuerpo["y"] + cuerpo["height"] - hoja["y"]
    assert pdf._ALTO_UTIL_PX - 40 <= pie <= pdf._ALTO_UTIL_PX


def test_contraportada_con_foto_cabe_en_una_hoja(navegador, carpeta_edicion, tmp_path):
    # El bloque del QR no debe alargarla: con o sin foto, la contraportada es una sola hoja.
    sin_foto = _hojas(navegador, _con(carpeta_edicion), carpeta_edicion, tmp_path / "a")
    datos = leer_datos(carpeta_edicion)
    datos["contraportada"] = {"foto": "siembra.jpg"}

    con_foto = _hojas(navegador, Edicion.model_validate(datos), carpeta_edicion, tmp_path / "b")

    assert con_foto == sin_foto


_CHOQUES = """() => [...document.querySelectorAll('.cifra')].filter(c => {
    const d = c.querySelector('.cifra__dibujo');
    if (!d) return false;
    const a = d.getBoundingClientRect();
    return [...c.querySelectorAll('.cifra__valor, .cifra__texto')].some(t => {
        const r = document.createRange(); r.selectNodeContents(t);
        return [...r.getClientRects()].some(b =>
            a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom);
    });
}).length"""


@pytest.mark.parametrize("ancho", [390, 1440, pdf._ANCHO_UTIL_PX])
def test_dibujos_de_las_cifras_no_tapan_el_texto(navegador, carpeta_edicion, tmp_path, ancho):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][0]["dibujo"] = "barras"
    for cifra, nombre in zip(datos["secciones"][0]["cifras"], ["mundo", "medalla"], strict=False):
        cifra["dibujo"] = nombre
    web = escribir_edicion(Edicion.model_validate(datos), carpeta_edicion, tmp_path / "web")

    pagina, errores = _abrir(navegador, web, ancho, 900, ancla="#seccion-01")
    if ancho == pdf._ANCHO_UTIL_PX:
        pagina.emulate_media(media="print")

    assert pagina.evaluate(_CHOQUES) == 0
    assert pagina.evaluate(_SIN_DESBORDE)
    assert errores == []


def test_balance_en_celular_no_se_desborda(navegador, carpeta_edicion, tmp_path):
    from conftest import edicion_con_balance

    web = escribir_edicion(edicion_con_balance(carpeta_edicion), carpeta_edicion, tmp_path / "web")

    pagina, errores = _abrir(navegador, web, 390, 844, ancla="#seccion-07")

    assert pagina.evaluate(_SIN_DESBORDE)
    assert pagina.evaluate(_TEXTOS_CHICOS) == []
    assert errores == []


def test_balance_cabe_en_una_hoja_al_imprimir(navegador, carpeta_edicion, tmp_path):
    from conftest import BALANCE, edicion_con_balance

    # El peor caso razonable: seis cifras, tres ejes y seis ODS, como el Vol. 8.
    cifras = [
        {"valor": "1.171", "texto": "personas beneficiadas en el año", "dibujo": "personas"}
    ] * 6
    ejes = {
        "titulo": "Por eje",
        "barras": [
            {
                "etiqueta": "Eje 3",
                "nombre": "Sostenibilidad ambiental y desarrollo territorial",
                "valor": 540,
                "detalle": "11 actividades",
                "dibujo": "reciclaje",
            }
        ]
        * 3,
    }  # noqa: E501
    ods = {
        "titulo": "Por ODS",
        "nota": "32 % llegó por acción por el clima.",
        "barras": [{"insignia": "13", "nombre": "Acción por el clima", "valor": 376}] * 6,
    }  # noqa: E501
    edicion = edicion_con_balance(
        carpeta_edicion, dict(BALANCE, cifras=cifras, graficas=[ejes, ods])
    )
    web = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, web, pdf._ANCHO_UTIL_PX, 1000)

    pagina.emulate_media(media="print")

    assert (
        pagina.evaluate("document.getElementById('seccion-07').offsetHeight") <= pdf._ALTO_UTIL_PX
    )


def test_barras_del_balance_terminan_parejas(navegador, carpeta_edicion, tmp_path):
    from conftest import edicion_con_balance

    web = escribir_edicion(edicion_con_balance(carpeta_edicion), carpeta_edicion, tmp_path / "web")

    pagina, _ = _abrir(navegador, web, 1440, 900, ancla="#seccion-07")

    bordes = pagina.evaluate(
        """[...document.querySelectorAll('.balance__grafica')].map(g =>
            [...g.querySelectorAll('.balance__pista')]
                .map(p => Math.round(p.getBoundingClientRect().right)))"""
    )
    assert bordes and all(len(set(b)) == 1 for b in bordes), bordes


# ---------- Movimiento, doodles y riel ----------


def _con_dibujos_y_balance(carpeta_edicion) -> Edicion:
    from conftest import BALANCE

    datos = leer_datos(carpeta_edicion)
    datos["secciones"][0]["dibujo"] = "barras"
    datos["secciones"].append(BALANCE)
    return Edicion.model_validate(datos)


def test_numeros_terminan_en_su_valor(navegador, carpeta_edicion, tmp_path):
    datos = leer_datos(carpeta_edicion)
    esperados = [c["valor"] for c in datos["secciones"][0]["cifras"]]
    web = escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")

    pagina, errores = _abrir(navegador, web, 1440, 900, ancla="#seccion-01")
    pagina.wait_for_timeout(1800)

    assert pagina.evaluate("document.documentElement.classList.contains('con-movimiento')")
    textos = pagina.evaluate(
        "[...document.querySelectorAll('#seccion-01 .cifra__valor')].map(n => n.textContent.trim())"
    )
    assert textos == esperados
    assert errores == []


def test_al_imprimir_todo_queda_en_su_estado_final(navegador, carpeta_edicion, tmp_path):
    edicion = _con_dibujos_y_balance(carpeta_edicion)
    web = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web")
    pagina, _ = _abrir(navegador, web, pdf._ANCHO_UTIL_PX, 1000)

    pagina.emulate_media(media="print")

    estado = pagina.evaluate(
        """({
        numeros: [...document.querySelectorAll('.balance__cifra b')].map(n => n.textContent.trim()),
        barra: document.querySelector('.balance__pista i').getBoundingClientRect().width,
        pista: document.querySelector('.balance__pista').getBoundingClientRect().width,
        opacidad: getComputedStyle(document.querySelector('.proyecto')).opacity,
        trazos: [...document.querySelectorAll('[data-trazo]')]
            .map(t => getComputedStyle(t).strokeDashoffset).filter(v => v !== '0px').length,
        tapiz: getComputedStyle(document.body, '::after').content,
    })"""
    )
    assert estado["numeros"] == ["28", "1.171"]
    assert abs(estado["barra"] - estado["pista"]) < 1
    assert estado["opacidad"] == "1"
    assert estado["trazos"] == 0
    assert estado["tapiz"] == "none"


def test_reducir_movimiento_deja_todo_quieto(navegador, carpeta_edicion, tmp_path):
    web = escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")

    pagina, _ = _abrir(navegador, web, 1440, 900, reduced_motion="reduce")

    assert not pagina.evaluate("document.documentElement.classList.contains('con-movimiento')")


@pytest.mark.parametrize("ancho", [390, 1440])
def test_tapiz_fijo_solo_detras_de_las_franjas_de_datos(
    navegador, carpeta_edicion, tmp_path, ancho
):
    web = escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")

    pagina, _ = _abrir(navegador, web, ancho, 900)

    tapiz = pagina.evaluate(
        "(() => { const s = getComputedStyle(document.body, '::after');"
        " return [s.position, s.backgroundImage.includes('svg')]; })()"
    )
    assert tapiz == ["fixed", True]
    fondo = pagina.evaluate(
        "id => getComputedStyle(document.getElementById(id)).backgroundColor", "seccion-01"
    )
    assert fondo == "rgba(0, 0, 0, 0)"  # cifras: deja ver el tapiz
    fondo_texto = pagina.evaluate(
        "id => getComputedStyle(document.getElementById(id)).backgroundColor", "seccion-02"
    )
    assert fondo_texto == "rgb(255, 255, 255)"  # texto: blanca


def test_franjas_pasan_bajo_el_riel_y_la_contraportada_no(navegador, carpeta_edicion, tmp_path):
    web = escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")

    pagina, _ = _abrir(navegador, web, 1440, 900)

    bordes = pagina.evaluate(
        """({
        seccion: document.getElementById('seccion-01').getBoundingClientRect().right,
        contra: document.getElementById('contraportada').getBoundingClientRect().right,
        riel: document.querySelector('.riel').getBoundingClientRect().left,
        ancho: document.documentElement.clientWidth,
    })"""
    )
    assert abs(bordes["seccion"] - bordes["ancho"]) <= 1
    assert bordes["contra"] <= bordes["riel"] + 1


def test_contraportada_conserva_su_azul_y_su_texto_blanco(navegador, carpeta_edicion, tmp_path):
    web = escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")

    pagina, _ = _abrir(navegador, web, 1905, 1085)

    colores = pagina.evaluate(
        """[getComputedStyle(document.getElementById('contraportada')).backgroundColor,
            getComputedStyle(document.querySelector('.contraportada .marca__pro')).color]"""
    )
    assert colores == ["rgb(20, 61, 104)", "rgb(255, 255, 255)"]


def test_sin_barra_de_scroll_clasica_en_el_computador(navegador, carpeta_edicion, tmp_path):
    web = escribir_edicion(cargar(carpeta_edicion), carpeta_edicion, tmp_path / "web")

    pagina, _ = _abrir(navegador, web, 1440, 900)

    assert pagina.evaluate("getComputedStyle(document.documentElement).scrollbarWidth") == "none"


# ---------- Apartado «vitrina»: el carrusel de antes y después ----------


def _web_vitrina(carpeta_edicion, tmp_path) -> Path:
    from conftest import edicion_con_vitrina

    return escribir_edicion(edicion_con_vitrina(carpeta_edicion), carpeta_edicion, tmp_path / "web")


@pytest.fixture
def pagina_vitrina(navegador, carpeta_edicion, tmp_path) -> Page:
    pagina, errores = _abrir(
        navegador, _web_vitrina(carpeta_edicion, tmp_path), 1280, 900, ancla="#seccion-07"
    )
    assert errores == []
    return pagina


def test_flechas_y_pestanas_cambian_de_pantalla(pagina_vitrina):
    pagina_vitrina.click(".carrusel__flecha[data-ir='1']")

    assert pagina_vitrina.text_content("[data-cuenta]") == "2 / 2"
    assert (
        pagina_vitrina.text_content(".carrusel [data-url]")
        == "emprendelab.co/ruta-de-emprendimiento"
    )
    assert pagina_vitrina.text_content(".carrusel__cambio").startswith(
        "Ruta de Emprendimiento en el celular."
    )
    assert pagina_vitrina.is_visible(".pantalla--celular")

    pagina_vitrina.click(".carrusel__pestanas button >> nth=0")

    assert pagina_vitrina.text_content("[data-cuenta]") == "1 / 2"
    assert (
        pagina_vitrina.get_attribute(".carrusel__pestanas button >> nth=0", "aria-pressed")
        == "true"
    )


def test_teclado_y_control_del_comparador(pagina_vitrina):
    pagina_vitrina.focus(".carrusel")
    pagina_vitrina.keyboard.press("ArrowRight")
    assert pagina_vitrina.text_content("[data-cuenta]") == "2 / 2"
    pagina_vitrina.keyboard.press("ArrowLeft")
    assert pagina_vitrina.text_content("[data-cuenta]") == "1 / 2"

    pagina_vitrina.fill(".pantalla.activa .comparador__control", "20")

    corte = ".pantalla.activa .comparador"
    assert (
        pagina_vitrina.eval_on_selector(corte, "c => c.style.getPropertyValue('--corte')") == "20%"
    )
    # Las flechas del control deslizante mueven la línea, no cambian de pantalla.
    pagina_vitrina.focus(".pantalla.activa .comparador__control")
    pagina_vitrina.keyboard.press("ArrowRight")
    assert pagina_vitrina.text_content("[data-cuenta]") == "1 / 2"


def test_sin_script_primera_pantalla_y_sin_flechas(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(
        navegador,
        _web_vitrina(carpeta_edicion, tmp_path),
        1280,
        900,
        ancla="#seccion-07",
        java_script_enabled=False,
    )

    assert pagina.is_visible(".pantalla.activa .comparador")
    assert not pagina.is_visible(".pantalla--celular")
    assert not pagina.is_visible(".carrusel__flecha")
    assert not pagina.is_visible(".carrusel__pestanas")
    # Sin script la línea no se mueve: ni perilla ni control deslizante que enfocar, ni
    # carrusel que reciba el foco para nada.
    assert not pagina.is_visible(".pantalla.activa .comparador__perilla")
    assert not pagina.is_visible(".pantalla.activa .comparador__control")
    assert pagina.get_attribute(".carrusel", "tabindex") is None


def test_al_imprimir_se_ven_todas_las_pantallas(pagina_vitrina):
    pagina_vitrina.click(".carrusel__flecha[data-ir='1']")

    pagina_vitrina.emulate_media(media="print")

    assert all(p.is_visible() for p in pagina_vitrina.query_selector_all(".carrusel .pantalla"))
    assert pagina_vitrina.is_visible(".sitio__direccion svg")
    for oculto in (
        ".carrusel__flecha",
        ".carrusel__pestanas",
        ".carrusel__cambio",
        ".sitio__boton",
    ):
        assert not pagina_vitrina.is_visible(oculto), oculto


def test_reducir_movimiento_sin_pista(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(
        navegador,
        _web_vitrina(carpeta_edicion, tmp_path),
        1280,
        900,
        ancla="#seccion-07",
        reduced_motion="reduce",
    )
    pagina.wait_for_timeout(500)

    assert pagina.query_selector(".comparador.pista") is None


def test_la_linea_ensena_que_se_arrastra(pagina_vitrina):
    pagina_vitrina.wait_for_selector(".pantalla.activa .comparador.pista", timeout=3000)


def test_vitrina_en_celular_no_se_desborda(navegador, carpeta_edicion, tmp_path):
    from conftest import edicion_con_vitrina

    def ocho(datos):
        sitio = datos["secciones"][-1]["sitios"][0]
        base = sitio["pantallas"][0]
        sitio["pantallas"] = [
            dict(
                base,
                nombre=f"Pantalla con un nombre largo {n}",
                direccion="emprendelab.co/" + "x" * 60,
            )
            for n in range(1, 9)
        ]

    edicion = edicion_con_vitrina(carpeta_edicion, ocho)
    web = escribir_edicion(edicion, carpeta_edicion, tmp_path / "web")
    pagina, errores = _abrir(navegador, web, 390, 844, ancla="#seccion-07")

    assert pagina.evaluate(_SIN_DESBORDE)
    assert errores == []
    pestanas = _caja(pagina, ".carrusel__pestanas")
    assert pestanas["alto"] < 48  # una sola fila que se desplaza de lado
    assert _caja(pagina, ".carrusel .marco__url")["derecha"] <= 390


# ---------- Apartado «monitores» ----------


def _web_monitores(carpeta_edicion, tmp_path) -> Path:
    from conftest import edicion_con_monitores

    return escribir_edicion(
        edicion_con_monitores(carpeta_edicion), carpeta_edicion, tmp_path / "web"
    )


def test_proyecto_del_monitor_lleva_y_resalta(navegador, carpeta_edicion, tmp_path):
    pagina, errores = _abrir(
        navegador, _web_monitores(carpeta_edicion, tmp_path), 1280, 900, ancla="#seccion-08"
    )

    pagina.click("a.monitor__proyecto")

    pagina.wait_for_selector("#nexo-humboldt.resaltado", timeout=3000)
    assert errores == []


def test_monitores_en_celular_una_por_fila_y_fotos_pequenas(navegador, carpeta_edicion, tmp_path):
    pagina, errores = _abrir(
        navegador, _web_monitores(carpeta_edicion, tmp_path), 390, 844, ancla="#seccion-08"
    )

    assert pagina.evaluate(_SIN_DESBORDE)
    assert errores == []
    columnas = pagina.evaluate(
        "getComputedStyle(document.querySelector('.monitores')).gridTemplateColumns"
    )
    assert len(columnas.split()) == 1
    assert _caja(pagina, ".monitor__foto")["ancho"] <= 120


def test_fotos_de_monitores_pequenas_en_computador(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(
        navegador, _web_monitores(carpeta_edicion, tmp_path), 1440, 900, ancla="#seccion-08"
    )

    foto = _caja(pagina, ".monitor__foto")
    assert foto["ancho"] <= 120 and abs(foto["ancho"] - foto["alto"]) < 1
    columnas = pagina.evaluate(
        "getComputedStyle(document.querySelector('.monitores')).gridTemplateColumns"
    )
    assert len(columnas.split()) == 3


def _web_proyecto_sin_enlace(carpeta_edicion, tmp_path) -> Path:
    """Como en el Vol. 8: Santiago con un proyecto que no es un bloque del boletín."""
    from conftest import edicion_con_monitores

    def sin_enlace(datos):
        datos["secciones"][-1]["monitores"][1]["proyecto"] = "Renovación de puntos ecológicos"

    return escribir_edicion(
        edicion_con_monitores(carpeta_edicion, sin_enlace), carpeta_edicion, tmp_path / "web"
    )


def test_en_el_pdf_el_proyecto_sin_enlace_no_lleva_borde(navegador, carpeta_edicion, tmp_path):
    """Al imprimir, los proyectos son texto azul; el que no lleva enlace perdía el relleno pero no
    el borde, que quedaba pegado a las letras."""
    web = _web_proyecto_sin_enlace(carpeta_edicion, tmp_path)
    pagina, _ = _abrir(navegador, web, pdf._ANCHO_UTIL_PX, 1000)
    pagina.emulate_media(media="print")

    borde = "getComputedStyle(document.querySelector('span.monitor__proyecto')).borderTopWidth"
    assert pagina.evaluate(borde) == "0px"


def test_un_proyecto_largo_se_parte_en_lineas_parejas(navegador, carpeta_edicion, tmp_path):
    """A 720 px, con tres tarjetas por fila, «Renovación de puntos ecológicos» no cabe en una
    línea: las dos quedan parejas en vez de dejar «ecológicos» sola."""
    web = _web_proyecto_sin_enlace(carpeta_edicion, tmp_path)
    pagina, _ = _abrir(navegador, web, 720, 900, ancla="#seccion-08")

    anchos = pagina.evaluate(
        "(() => { const r = document.createRange();"
        " r.selectNodeContents(document.querySelector('span.monitor__proyecto'));"
        " return [...r.getClientRects()].map(c => c.width); })()"
    )
    assert len(anchos) >= 2 and min(anchos) / max(anchos) >= 0.6


def test_al_imprimir_cargan_todas_las_imagenes_de_la_vitrina(navegador, carpeta_edicion, tmp_path):
    # Como lo imprime pdf.generar_pdf: al ancho útil de la hoja, sin desplazarse hasta la vitrina.
    pagina, _ = _abrir(navegador, _web_vitrina(carpeta_edicion, tmp_path), pdf._ANCHO_UTIL_PX, 1000)
    pagina.emulate_media(media="print")

    sin_cargar = pagina.evaluate(
        "[...document.querySelectorAll('.seccion--vitrina img')]"
        ".filter(i => !(i.complete && i.naturalWidth > 0)).map(i => i.getAttribute('src'))"
    )
    assert sin_cargar == []


def test_la_vitrina_empieza_hoja_nueva_al_imprimir(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(navegador, _web_vitrina(carpeta_edicion, tmp_path), pdf._ANCHO_UTIL_PX, 1000)
    pagina.emulate_media(media="print")

    assert (
        pagina.evaluate("getComputedStyle(document.querySelector('.seccion--vitrina')).breakBefore")
        == "page"
    )


def test_al_imprimir_las_tildes_del_antetitulo_no_pasan_a_la_hoja_anterior(
    navegador, carpeta_edicion, tmp_path
):
    """Con `line-height: 1`, la tilde de «DIAGNÓSTICO» sobresalía de su línea y, como el bloque
    abría hoja, Chromium la pintaba al pie de la anterior. Al imprimir, el texto cabe en su caja."""
    pagina, _ = _abrir(navegador, _web_vitrina(carpeta_edicion, tmp_path), pdf._ANCHO_UTIL_PX, 1000)
    pagina.emulate_media(media="print")

    sobresale = pagina.evaluate(
        "[...document.querySelectorAll('.sitio__antetitulo')].map(e => {"
        " const r = document.createRange(); r.selectNodeContents(e);"
        " return e.getBoundingClientRect().top - r.getBoundingClientRect().top; })"
    )
    assert sobresale and max(sobresale) <= 0


def test_en_celular_la_pestana_activa_queda_a_la_vista(navegador, carpeta_edicion, tmp_path):
    from conftest import edicion_con_vitrina

    def ocho(datos):
        sitio = datos["secciones"][-1]["sitios"][0]
        base = sitio["pantallas"][0]
        sitio["pantallas"] = [
            dict(base, nombre=f"Pantalla {n}", pestana=f"Pestaña {n}") for n in range(1, 9)
        ]

    web = escribir_edicion(
        edicion_con_vitrina(carpeta_edicion, ocho), carpeta_edicion, tmp_path / "web"
    )
    pagina, _ = _abrir(navegador, web, 390, 844, ancla="#seccion-07", reduced_motion="reduce")

    pagina.click(".carrusel__pestanas button >> nth=0")
    for _ in range(6):
        pagina.click(".carrusel__flecha[data-ir='1']")

    fila = _caja(pagina, ".carrusel__pestanas")
    activa = _caja(pagina, ".carrusel__pestanas button.activa")
    assert fila["x"] - 1 <= activa["x"] and activa["derecha"] <= fila["derecha"] + 1


def test_el_cambio_anuncia_la_posicion(pagina_vitrina):
    pagina_vitrina.click(".carrusel__flecha[data-ir='1']")

    assert "2 de 2" in pagina_vitrina.text_content(".carrusel__cambio")
    control = ".pantalla.activa .comparador__control"
    pagina_vitrina.click(".carrusel__flecha[data-ir='1']")
    pagina_vitrina.fill(control, "30")
    assert pagina_vitrina.get_attribute(control, "aria-valuetext") == "Antes 30 %, después 70 %"


def test_su_proyecto_deja_el_bloque_arriba_en_celular(navegador, carpeta_edicion, tmp_path):
    pagina, _ = _abrir(
        navegador,
        _web_monitores(carpeta_edicion, tmp_path),
        390,
        844,
        ancla="#seccion-08",
        reduced_motion="reduce",
    )

    pagina.click("a.monitor__proyecto")
    pagina.wait_for_timeout(300)

    arriba = _caja(pagina, "#nexo-humboldt")["y"]
    assert 0 <= arriba <= 160  # el título del bloque queda a la vista, bajo la cabecera
