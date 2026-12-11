"""El HTML del boletín: el mismo documento sirve para la web y para el PDF."""

import pytest
from conftest import (
    DOCENTES,
    SISTEMA,
    edicion_con_docentes,
    edicion_con_sistema,
    leer_datos,
)
from selectolax.lexbor import LexborHTMLParser as HTMLParser

from boletin_semestral.edicion import cargar
from boletin_semestral.modelo import Edicion
from boletin_semestral.render import Modo, copiar_estaticos, manuscrita, parrafos, renderizar


def _edicion_con(carpeta, cambio) -> Edicion:
    datos = leer_datos(carpeta)
    cambio(datos)
    return Edicion.model_validate(datos)


def test_borrador_lleva_marca_y_recuadros(carpeta_edicion):
    def marcar(datos):
        datos["secciones"][1]["pendiente"] = "Falta X"

    html = HTMLParser(renderizar(_edicion_con(carpeta_edicion, marcar), Modo.BORRADOR))

    assert html.css_first(".marca-borrador") is not None
    assert any("Falta X" in p.text() for p in html.css(".pendiente"))


def test_final_no_lleva_marca_ni_recuadros(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    assert html.css_first(".marca-borrador") is None
    assert html.css(".pendiente") == []


def test_cada_seccion_es_una_pagina(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    assert len(html.css(".pagina.seccion")) == 6
    for clase in ("portada", "editorial", "contraportada"):
        assert html.css_first(f".pagina.{clase}") is not None


def test_titulo_con_manuscrita(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    assert "planeta" in [em.text() for em in html.css("em.manuscrita")]


def test_barras_del_comparativo(carpeta_edicion):
    html = renderizar(cargar(carpeta_edicion), Modo.FINAL)

    assert "width: 90.0%" in html
    assert "width: 100.0%" in html
    assert "left: 80.0%" in html
    assert "90,0 %" in html


def test_videos_reproductor_y_qr(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    reproductor = html.css_first(".solo-pantalla iframe")
    assert "youtube-nocookie.com/embed/abc123XYZ00" in reproductor.attributes["src"]
    assert html.css_first(".solo-impresion svg") is not None


def test_textos_con_caracteres_especiales(carpeta_edicion):
    def ensuciar(datos):
        datos["secciones"][1]["cuerpo"] = (
            'A & B <script>alert(1)</script> "citas" año ñandú 5 * 3 = 15 * 2'
        )

    html = renderizar(_edicion_con(carpeta_edicion, ensuciar), Modo.FINAL)

    assert "&lt;script&gt;" in html
    assert "<script>alert" not in html
    assert "5 * 3 = 15 * 2" in html
    assert "ñandú" in html
    assert HTMLParser(html).css_first(".seccion--texto .cuerpo em.manuscrita") is None


def test_proyectos_sin_fotos_no_dibujan_huecos(carpeta_edicion):
    def sin_fotos(datos):
        del datos["secciones"][2]["proyectos"][0]["foto"]

    html = HTMLParser(renderizar(_edicion_con(carpeta_edicion, sin_fotos), Modo.FINAL))

    assert html.css(".proyecto__sin-foto") == []
    assert html.css_first(".proyectos--sin-fotos") is not None


def test_comparativo_sin_datos_no_dibuja_leyenda(carpeta_edicion):
    def sin_grupos(datos):
        datos["secciones"][3]["grupos"] = []

    html = HTMLParser(renderizar(_edicion_con(carpeta_edicion, sin_grupos), Modo.BORRADOR))

    assert html.css(".seccion--comparativo .leyenda") == []


def test_manuscrita_escapa_y_marca():
    assert str(manuscrita("<b>*hola*</b>")) == '&lt;b&gt;<em class="manuscrita">hola</em>&lt;/b&gt;'


def test_parrafos_y_negrita():
    resultado = str(parrafos("a\n\nb **c**"))

    assert resultado.count("<p>") == 2
    assert "<strong>c</strong>" in resultado


def test_copiar_estaticos(tmp_path):
    copiar_estaticos(tmp_path)

    for nombre in (
        "estilo.css",
        "movimiento.js",
        "riel.js",
        "vitrina.js",
        "logo-humboldt.png",
        "icono-32.png",
        "icono-180.png",
    ):
        assert (tmp_path / nombre).is_file()
    assert len(list((tmp_path / "fuentes").glob("*.woff2"))) == 5


def test_icono_de_la_pestana(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    assert html.css_first('link[rel="icon"]').attributes["href"] == "icono-32.png"
    assert html.css_first('link[rel="apple-touch-icon"]').attributes["href"] == "icono-180.png"


ANCLAS = ["#portada", "#editorial"] + [f"#seccion-{n:02d}" for n in range(1, 7)]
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


def test_el_indice_enlaza_cada_parte_en_orden(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    enlaces = html.css(".riel__lista a")
    assert [a.attributes["href"] for a in enlaces] == ANCLAS
    assert [a.text() for a in enlaces] == NOMBRES
    numeros = [a.attributes["data-num"] or "" for a in enlaces]
    assert numeros == ["", ""] + [f"{n:02d}" for n in range(1, 7)]
    assert [a.attributes["href"] for a in html.css(".hoja__lista a")] == ANCLAS
    for ancla in ANCLAS:
        assert len(html.css(f'[id="{ancla[1:]}"]')) == 1


def test_etiquetas_repetidas_tienen_identificadores_distintos(carpeta_edicion):
    def repetir(datos):
        datos["secciones"][1]["etiqueta"] = "Proyectos"
        datos["secciones"][2]["etiqueta"] = "Proyectos"

    html = HTMLParser(renderizar(_edicion_con(carpeta_edicion, repetir), Modo.FINAL))

    identificadores = [pagina.attributes.get("id") for pagina in html.css(".pagina")]
    assert None not in identificadores
    assert len(set(identificadores)) == len(identificadores) == 9


def test_la_etiqueta_se_escapa_en_el_indice(carpeta_edicion):
    def ensuciar(datos):
        datos["secciones"][0]["etiqueta"] = "<b>A&B</b>"

    crudo = renderizar(_edicion_con(carpeta_edicion, ensuciar), Modo.FINAL)

    assert "<b>A&B</b>" not in crudo
    enlace = HTMLParser(crudo).css_first('.riel__lista a[href="#seccion-01"]')
    assert enlace is not None
    assert enlace.text() == "<b>A&B</b>"


def test_edicion_sin_secciones_solo_lista_portada_y_editorial(carpeta_edicion):
    def vaciar(datos):
        datos["secciones"] = []

    html = HTMLParser(renderizar(_edicion_con(carpeta_edicion, vaciar), Modo.BORRADOR))

    assert [a.attributes["href"] for a in html.css(".riel__lista a")] == ["#portada", "#editorial"]


@pytest.mark.parametrize(
    ("modo", "nombre"),
    [(Modo.BORRADOR, "boletin-vol-8-borrador.pdf"), (Modo.FINAL, "boletin-vol-8.pdf")],
)
def test_enlace_al_pdf_segun_el_modo(carpeta_edicion, modo, nombre):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), modo))

    enlaces = html.css("a.cabecera__pdf, a.hoja__pdf")
    assert len(enlaces) == 2
    for enlace in enlaces:
        assert enlace.attributes["href"] == nombre
        assert "download" in enlace.attributes


def test_la_navegacion_no_se_imprime(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    for selector in (".cabecera", ".riel", ".hoja"):
        nodo = html.css_first(selector)
        assert nodo is not None, selector
        assert "solo-pantalla" in nodo.attributes["class"].split()


def test_las_secciones_de_texto_alternan_el_lado(carpeta_edicion):
    def triplicar(datos):
        texto = datos["secciones"][1]
        datos["secciones"] += [dict(texto), dict(texto)]

    html = HTMLParser(renderizar(_edicion_con(carpeta_edicion, triplicar), Modo.FINAL))

    clases = [seccion.attributes["class"].split() for seccion in html.css(".seccion--texto")]
    assert ["seccion--invertida" in c for c in clases] == [False, True, False]


def test_sistema_dibuja_cada_bloque(carpeta_edicion):
    html = HTMLParser(renderizar(edicion_con_sistema(carpeta_edicion), Modo.FINAL))

    seccion = html.css_first("#seccion-07.seccion--sistema")
    assert "universidad–sociedad" in seccion.css_first(".sistema__objetivo").text()
    assert len(seccion.css(".sistema__paso")) == 3
    assert len(seccion.css(".sistema__eje")) == 3
    codigos = [b.text() for b in seccion.css(".sistema__lineas b")]
    assert codigos == ["2.1", "3.1", "3.3", "4.1", "4.3"]
    assert len(seccion.css(".sistema__sublineas li")) == 4
    pasos = [li.text(strip=True) for li in seccion.css(".sistema__cambio li")]
    assert pasos == ["Insumos", "Actividades", "Productos", "Resultados", "Impactos"]
    assert len(seccion.css(".sistema__producto")) == 2
    iconos = seccion.css("svg.icono")
    assert len(iconos) == 19  # los 18 que pide el TOML y el del objetivo
    assert all(svg.attributes.get("aria-hidden") == "true" for svg in iconos)


def test_sistema_vacio_no_dibuja_bloques(carpeta_edicion):
    vacio = {"tipo": "sistema", "etiqueta": "Sistema", "titulo": "Sistema de *proyección social*"}

    html = HTMLParser(renderizar(edicion_con_sistema(carpeta_edicion, vacio), Modo.BORRADOR))

    seccion = html.css_first("#seccion-07")
    assert seccion.css(".pendiente")
    bloques = (".sistema__objetivo", ".sistema__pdi", ".sistema__ejes", ".sistema__sublineas")
    for bloque in (*bloques, ".sistema__metodo", ".sistema__productos"):
        assert seccion.css_first(bloque) is None, bloque


def test_sistema_escapa_el_texto(carpeta_edicion):
    sucio = dict(SISTEMA, objetivo="A & B <script>x</script>", sublineas=["<b>uno</b>"])

    crudo = renderizar(edicion_con_sistema(carpeta_edicion, sucio), Modo.FINAL)

    assert "<script>x" not in crudo
    assert "A &amp; B &lt;script&gt;" in crudo
    assert "&lt;b&gt;uno&lt;/b&gt;" in crudo


def test_docentes_dibuja_cada_ficha(carpeta_edicion):
    html = HTMLParser(renderizar(edicion_con_docentes(carpeta_edicion), Modo.FINAL))

    seccion = html.css_first("#seccion-07.seccion--docentes")
    assert "proyectos postulados para 2027" in seccion.css_first(".docentes__intro").text()
    fichas = seccion.css(".docente")
    assert [f.css_first(".docente__nombre").text(strip=True) for f in fichas] == [
        "Andrea Gómez Escudero",
        "Mónica María Vásquez Arias",
        "José Alfredo Ramírez",
    ]
    proyectos = [[li.text(strip=True) for li in f.css(".docente__proyectos li")] for f in fichas]
    assert proyectos == [
        ["Más allá del grano, Café con Valor"],
        ["Economía popular del Quindío", "PRAE con biodiversidad y avifauna"],
        ["Economía popular del Quindío"],
    ]
    assert fichas[0].css_first("img.docente__foto").attributes["src"] == "fotos/docente-uno.jpg"


def test_docente_sin_foto_muestra_iniciales(carpeta_edicion):
    html = HTMLParser(renderizar(edicion_con_docentes(carpeta_edicion), Modo.FINAL))

    sin_foto = html.css("#seccion-07 .docente")[2]
    assert sin_foto.css_first(".docente__iniciales").text(strip=True) == "JR"
    assert sin_foto.css("img") == []


def test_docentes_vacio_no_dibuja_la_grilla(carpeta_edicion):
    vacio = {k: v for k, v in DOCENTES.items() if k != "docentes"}

    html = HTMLParser(renderizar(edicion_con_docentes(carpeta_edicion, vacio), Modo.BORRADOR))

    seccion = html.css_first("#seccion-07")
    assert seccion.css(".pendiente")
    assert seccion.css_first(".docentes") is None


def test_docentes_escapa_el_texto(carpeta_edicion):
    sucio = dict(
        DOCENTES,
        introduccion="A & B <script>x</script>",
        docentes=[{"nombre": "<b>uno</b>", "proyectos": ["C & D"]}],
    )

    crudo = renderizar(edicion_con_docentes(carpeta_edicion, sucio), Modo.FINAL)

    assert "<script>x" not in crudo
    assert "A &amp; B &lt;script&gt;" in crudo
    assert "&lt;b&gt;uno&lt;/b&gt;" in crudo
    assert "C &amp; D" in crudo


# ---------- Editorial con cita y contraportada con enlace ----------


def _con_cita(carpeta_edicion, cita: str) -> Edicion:
    datos = leer_datos(carpeta_edicion)
    datos["editorial"]["cita"] = cita
    return Edicion.model_validate(datos)


def test_editorial_lleva_la_cita_despues_del_primer_parrafo(carpeta_edicion):
    edicion = _con_cita(carpeta_edicion, "La ingeniería se demuestra en el territorio.")

    html = HTMLParser(renderizar(edicion, Modo.FINAL))

    cuerpo = html.css_first("#editorial .cuerpo")
    assert [n.tag for n in cuerpo.iter()] == ["p", "blockquote", "p"]
    cita = cuerpo.css_first("blockquote.editorial__cita")
    assert cita.text(strip=True) == "La ingeniería se demuestra en el territorio."


def test_editorial_sin_cita_no_dibuja_la_cita(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    cuerpo = html.css_first("#editorial .cuerpo")
    assert [n.tag for n in cuerpo.iter()] == ["p", "p"]


def test_cita_escapa_el_texto(carpeta_edicion):
    crudo = renderizar(_con_cita(carpeta_edicion, "A & B <script>x</script>"), Modo.FINAL)

    assert "<script>x" not in crudo
    assert "A &amp; B &lt;script&gt;" in crudo


def test_contraportada_lleva_enlace_y_qr(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    enlace = html.css_first("#contraportada .contraportada__enlace.solo-impresion")
    assert enlace.css_first("a").attributes["href"] == "https://jsua3.github.io/Boletin/vol-8/"
    assert "jsua3.github.io/Boletin/vol-8" in enlace.text()
    assert enlace.css_first("svg") is not None


def test_qr_de_la_contraportada_se_puede_escalar(carpeta_edicion):
    # Sin viewBox, el CSS agranda la caja del SVG pero no el dibujo del código.
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    svg = html.css_first("#contraportada .contraportada__enlace svg")
    assert "viewbox" in {k.lower() for k in svg.attributes}
    assert "width" not in svg.attributes


# ---------- Dibujos de trazo ----------


def _con_dibujos(carpeta_edicion, **cambios) -> Edicion:
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][0]["dibujo"] = "barras"
    datos["secciones"][0]["cifras"][0]["dibujo"] = "mundo"
    datos["secciones"][2]["proyectos"].append(
        {"nombre": "Café con Valor", "descripcion": "Sin foto.", "dibujo": "cafe"}
    )
    datos["secciones"][2]["proyectos"][0]["dibujo"] = "huella"  # tiene foto: manda la foto
    datos.update(cambios)
    return Edicion.model_validate(datos)


def test_sin_dibujos_no_hay_dibujos(carpeta_edicion):
    html = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))

    assert html.css("svg.dibujo") == []


def test_encabezado_lleva_su_dibujo(carpeta_edicion):
    html = HTMLParser(renderizar(_con_dibujos(carpeta_edicion), Modo.FINAL))

    dibujo = html.css_first("#seccion-01 .encabezado svg.dibujo.encabezado__dibujo")
    assert dibujo.attributes["aria-hidden"] == "true"
    assert html.css_first("#seccion-02 .encabezado svg.dibujo") is None


def test_cifra_lleva_su_dibujo(carpeta_edicion):
    html = HTMLParser(renderizar(_con_dibujos(carpeta_edicion), Modo.FINAL))

    cifras = html.css("#seccion-01 .cifra")
    assert cifras[0].css_first("svg.dibujo.cifra__dibujo") is not None
    assert cifras[1].css_first("svg.dibujo") is None


def test_proyecto_sin_foto_lleva_su_dibujo_y_con_foto_manda_la_foto(carpeta_edicion):
    html = HTMLParser(renderizar(_con_dibujos(carpeta_edicion), Modo.FINAL))

    con_foto, sin_foto = html.css("#seccion-03 .proyecto")
    assert con_foto.css_first("img") is not None
    assert con_foto.css_first("svg.dibujo") is None
    assert sin_foto.css_first("svg.dibujo.proyecto__dibujo") is not None


def test_contraportada_sin_foto_lleva_paisaje_y_con_foto_no(carpeta_edicion):
    sin_foto = HTMLParser(renderizar(cargar(carpeta_edicion), Modo.FINAL))
    con_foto = HTMLParser(
        renderizar(_con_dibujos(carpeta_edicion, contraportada={"foto": "siembra.jpg"}), Modo.FINAL)
    )

    assert sin_foto.css_first("#contraportada svg.contraportada__paisaje") is not None
    assert con_foto.css_first("#contraportada svg.contraportada__paisaje") is None


# ---------- Balance anual ----------


def test_balance_dibuja_cifras_y_graficas(carpeta_edicion):
    from conftest import edicion_con_balance

    html = HTMLParser(renderizar(edicion_con_balance(carpeta_edicion), Modo.FINAL))

    seccion = html.css_first("#seccion-07.seccion--balance")
    assert "proyección social" in seccion.css_first(".balance__intro").text()
    assert [b.text() for b in seccion.css(".balance__cifra b")] == ["28", "1.171"]
    assert len(seccion.css(".balance__cifra svg.dibujo")) == 2
    graficas = seccion.css(".balance__grafica")
    assert [g.css_first("h3").text() for g in graficas] == [
        "Personas beneficiadas por eje",
        "Personas beneficiadas por ODS",
    ]
    ejes = graficas[0].css(".balance__fila")
    assert ejes[0].css_first(".balance__fila-nombre b").text() == "Eje 3"
    assert ejes[0].css_first("svg.dibujo") is not None
    assert "11 actividades" in ejes[0].css_first(".balance__fila-valor").text()
    assert "--v:1.000" in ejes[0].css_first(".balance__pista i").attributes["style"]
    assert "--v:0.250" in ejes[1].css_first(".balance__pista i").attributes["style"]
    ods = graficas[1].css(".balance__fila")
    assert ods[0].css_first(".balance__insignia").text() == "13"
    assert "balance__fila--destacada" in ods[0].attributes["class"]
    assert "balance__fila--destacada" not in ods[1].attributes["class"]
    assert "acción por el clima" in graficas[1].css_first(".balance__nota").text()
    assert "Indicadores" in seccion.css_first(".balance__fuente").text()


def test_balance_vacio_no_dibuja_bloques(carpeta_edicion):
    from conftest import edicion_con_balance

    vacio = {"tipo": "balance", "etiqueta": "Balance 2026", "titulo": "Balance *2026*"}

    html = HTMLParser(renderizar(edicion_con_balance(carpeta_edicion, vacio), Modo.BORRADOR))

    seccion = html.css_first("#seccion-07")
    assert seccion.css(".pendiente")
    for bloque in (".balance__cifras", ".balance__graficas", ".balance__fuente"):
        assert seccion.css_first(bloque) is None, bloque


def test_balance_con_barras_en_cero_no_se_rompe(carpeta_edicion):
    from conftest import BALANCE, edicion_con_balance

    ceros = {
        "titulo": "Ceros",
        "barras": [{"nombre": "A", "valor": 0}, {"nombre": "B", "valor": 0}],
    }

    html = HTMLParser(
        renderizar(
            edicion_con_balance(carpeta_edicion, dict(BALANCE, graficas=[ceros])), Modo.FINAL
        )
    )

    anchos = [i.attributes["style"] for i in html.css("#seccion-07 .balance__pista i")]
    assert anchos == ["--v:0.000", "--v:0.000"]


def test_balance_escapa_el_texto(carpeta_edicion):
    from conftest import BALANCE, edicion_con_balance

    sucio = dict(
        BALANCE,
        introduccion="A & B <script>x</script>",
        graficas=[{"titulo": "<b>t</b>", "barras": [{"nombre": "C & D", "valor": 1}]}],
    )

    crudo = renderizar(edicion_con_balance(carpeta_edicion, sucio), Modo.FINAL)

    assert "<script>x" not in crudo
    assert "A &amp; B &lt;script&gt;" in crudo
    assert "&lt;b&gt;t&lt;/b&gt;" in crudo


# ---------- Apartado «vitrina» (EmprendeLab) ----------


def test_vitrina_dibuja_el_carrusel(carpeta_edicion):
    from conftest import edicion_con_vitrina

    html = HTMLParser(renderizar(edicion_con_vitrina(carpeta_edicion), Modo.FINAL))

    pantallas = html.css(".carrusel .pantalla")
    assert len(pantallas) == 2
    assert "activa" in pantallas[0].attributes["class"]
    assert html.css_first(".marco__url [data-url]").text() == "emprendelab.co"
    assert html.css_first("[data-cuenta]").text() == "1 / 2"
    assert html.css_first(".comparador__control").attributes["value"] == "50"
    assert [b.text() for b in html.css(".carrusel__pestanas button")] == ["Portada", "Celular"]
    assert html.css_first(".pantalla .celulares") is not None
    assert html.css_first("article.sitio#sitio-web") is not None
    assert "sitio--invertido" in html.css_first("article.sitio#nexo-humboldt").attributes["class"]


def test_carrusel_de_una_pantalla_sin_controles(carpeta_edicion):
    from conftest import edicion_con_vitrina

    def una(datos):
        sitio = datos["secciones"][-1]["sitios"][0]
        sitio["pantallas"] = sitio["pantallas"][:1]

    html = HTMLParser(renderizar(edicion_con_vitrina(carpeta_edicion, una), Modo.FINAL))

    assert html.css(".carrusel__flecha") == []
    assert html.css_first(".carrusel__pestanas") is None
    assert html.css_first("[data-cuenta]") is None
    assert html.css_first(".carrusel .pantalla.activa") is not None


def test_creditos_boton_y_qr(carpeta_edicion):
    from conftest import edicion_con_vitrina

    html = HTMLParser(renderizar(edicion_con_vitrina(carpeta_edicion), Modo.FINAL))

    assert html.css_first("a.instagram").attributes["href"] == "https://www.instagram.com/suaa_35/"
    assert "Jaime Andrés Echeverri Guerrero" in html.css_first(".creditos").text()
    boton = html.css_first("a.sitio__boton")
    assert boton.attributes["href"] == "https://emprendelab.co/"
    assert boton.attributes["rel"] == "noopener"
    assert boton.attributes["target"] == "_blank"
    papel = html.css_first(".sitio__direccion.solo-impresion")
    assert papel.css_first("svg") is not None
    assert "emprendelab.co" in papel.text()


def test_cifras_de_antes_y_despues(carpeta_edicion):
    from conftest import edicion_con_vitrina

    html = HTMLParser(renderizar(edicion_con_vitrina(carpeta_edicion), Modo.FINAL))

    cifras = html.css(".cifra-cambio")
    assert cifras[0].css_first("s").text() == "8"
    assert cifras[1].css_first("s") is None


def test_sitio_con_capturas_y_su_direccion(carpeta_edicion):
    from conftest import edicion_con_vitrina

    html = HTMLParser(renderizar(edicion_con_vitrina(carpeta_edicion), Modo.FINAL))

    nexo = html.css_first("article.sitio#nexo-humboldt")
    assert nexo.css_first("img.sitio__captura").attributes["src"] == "fotos/cap.jpg"
    assert nexo.css_first("img.sitio__flotante").attributes["src"] == "fotos/flo.jpg"
    assert nexo.css_first("[data-url]").text() == "nexohumboldt.ai.studio"


def test_vitrina_escapa_y_pone_negrita_en_el_cierre(carpeta_edicion):
    from conftest import edicion_con_vitrina

    def cierre(datos):
        datos["secciones"][-1]["cierre"] = "Retos con **Lenus** <b>x</b>"

    crudo = renderizar(edicion_con_vitrina(carpeta_edicion, cierre), Modo.FINAL)

    assert "<strong>Lenus</strong>" in crudo
    assert "&lt;b&gt;x&lt;/b&gt;" in crudo


# ---------- Apartado «monitores» ----------


def test_monitores_tarjetas(carpeta_edicion):
    from conftest import edicion_con_monitores

    html = HTMLParser(renderizar(edicion_con_monitores(carpeta_edicion), Modo.FINAL))

    tarjetas = html.css("#seccion-08 li.monitor")
    assert [t.css_first(".monitor__nombre").text() for t in tarjetas] == [
        "Sebastián Ordóñez",
        "Santiago Rojas Zabala",
    ]
    assert tarjetas[0].css_first(".monitor__programa").text() == "Ingeniería de Software"
    assert tarjetas[0].css_first("img.monitor__foto").attributes["src"] == "fotos/monitor-a.jpg"
    proyecto = tarjetas[0].css_first("a.monitor__proyecto")
    assert proyecto.attributes["href"] == "#nexo-humboldt"
    assert "resalta" in proyecto.attributes["class"]
    assert "Nexo Humboldt" in proyecto.text()


def test_monitor_sin_proyecto_ni_instagram_ni_foto(carpeta_edicion):
    from conftest import edicion_con_monitores

    html = HTMLParser(renderizar(edicion_con_monitores(carpeta_edicion), Modo.FINAL))

    santiago = html.css("#seccion-08 li.monitor")[1]
    assert santiago.css_first(".monitor__proyecto") is None
    assert santiago.css_first(".monitor__etiqueta") is None
    assert santiago.css_first("a.instagram") is None
    assert santiago.css_first(".monitor__iniciales").text(strip=True) == "SZ"


def test_monitor_con_instagram_y_proyecto_sin_ancla(carpeta_edicion):
    from conftest import edicion_con_monitores

    def cambiar(datos):
        datos["secciones"][-1]["monitores"][1].update(
            proyecto="Otro proyecto", instagram="@santi.rz"
        )

    html = HTMLParser(renderizar(edicion_con_monitores(carpeta_edicion, cambiar), Modo.FINAL))

    santiago = html.css("#seccion-08 li.monitor")[1]
    assert santiago.css_first("span.monitor__proyecto").text(strip=True) == "Otro proyecto"
    assert (
        santiago.css_first("a.instagram").attributes["href"]
        == "https://www.instagram.com/santi.rz/"
    )


def test_carrusel_accesible(carpeta_edicion):
    from conftest import edicion_con_vitrina

    html = HTMLParser(renderizar(edicion_con_vitrina(carpeta_edicion), Modo.FINAL))

    carrusel = html.css_first(".carrusel")
    assert carrusel.attributes["role"] == "region"
    assert "tabindex" not in carrusel.attributes  # lo pone el script, que es el que lo hace útil
    pantalla = html.css_first(".pantalla")
    assert pantalla.attributes["role"] == "group"
    assert pantalla.attributes["aria-label"] == "1 de 2: Portada"
    assert (
        html.css_first(".comparador__control").attributes["aria-valuetext"]
        == "Antes 50 %, después 50 %"
    )
    assert "1 de 2" in html.css_first(".carrusel__cambio").text()
    cifra = html.css(".cifra-cambio")[0].css_first("b").text()
    assert "antes 8" in cifra and "ahora 0" in cifra
    assert "{% if" not in html.html
