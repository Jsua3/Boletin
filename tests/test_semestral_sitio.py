"""La sección /semestral/ del sitio: solo ediciones aprobadas, la última destacada y el archivo."""

from conftest import edicion_publicada
from selectolax.lexbor import LexborHTMLParser as HTMLParser

from boletin_semestral.sitio import anteriores, main, publicadas, publicar

ANTERIORES_CON_VOL_7 = """\
[[anteriores]]
volumen = 7
fecha = "Junio 2026"
enlace = "https://heyzine.com/flip-book/df92099d87.html"
"""


def test_solo_se_publican_las_aprobadas_con_publicada(tmp_path):
    edicion_publicada(tmp_path, "2026-2", 8)
    edicion_publicada(tmp_path, "2027-1", 9, aprobada=False, con_publicada=False)

    assert [e.volumen for e in publicadas(tmp_path)] == [8]


def test_la_mas_reciente_va_primero(tmp_path):
    edicion_publicada(tmp_path, "2026-2", 8)
    edicion_publicada(tmp_path, "2027-1", 9)

    assert [e.volumen for e in publicadas(tmp_path)] == [9, 8]


def test_publicar_copia_y_arma_el_indice(tmp_path):
    base = tmp_path / "semestral"
    edicion_publicada(base, "2026-2", 8)
    destino = tmp_path / "sitio" / "semestral"

    publicar(base, destino)

    assert (destino / "vol-8" / "index.html").is_file()
    assert (destino / "vol-8" / "boletin-vol-8.pdf").is_file()
    assert (destino / "estilo.css").is_file()
    indice = (destino / "index.html").read_text(encoding="utf-8")
    assert 'href="vol-8/index.html"' in indice
    assert 'href="vol-8/boletin-vol-8.pdf"' in indice
    assert "Titular del Vol. 8" in indice


def test_indice_lista_las_anteriores(tmp_path):
    base = tmp_path / "semestral"
    edicion_publicada(base, "2026-2", 8)
    (base / "anteriores.toml").write_text(ANTERIORES_CON_VOL_7, encoding="utf-8")
    destino = tmp_path / "sitio" / "semestral"

    publicar(base, destino)

    indice = (destino / "index.html").read_text(encoding="utf-8")
    assert "https://heyzine.com/flip-book/df92099d87.html" in indice
    assert 'rel="noopener"' in indice
    assert "Vol. 7" in indice


def test_indice_sin_nada(tmp_path):
    base = tmp_path / "semestral"
    base.mkdir()
    destino = tmp_path / "sitio" / "semestral"

    assert publicar(base, destino) == []

    assert "Todavía no hay ediciones publicadas." in (destino / "index.html").read_text("utf-8")


def test_sin_pdf_no_se_publica(tmp_path):
    carpeta = edicion_publicada(tmp_path, "2026-2", 8)
    (carpeta / "publicada" / "boletin-vol-8.pdf").unlink()

    assert publicadas(tmp_path) == []


def test_una_edicion_malformada_no_rompe_la_lista(tmp_path):
    carpeta = edicion_publicada(tmp_path, "2026-2", 8)
    archivo = carpeta / "edicion.toml"
    texto = archivo.read_text(encoding="utf-8").replace("[portada]\n", "[otra]\n")
    archivo.write_text(texto + 'portada = "x"\n', encoding="utf-8")
    edicion_publicada(tmp_path, "2027-1", 9)

    assert [e.volumen for e in publicadas(tmp_path)] == [9]


def test_anteriores_ausente_es_lista_vacia(tmp_path):
    assert anteriores(tmp_path) == []


def test_el_comando_construye_el_sitio(tmp_path):
    """El flujo de GitHub lo invoca como `python -m boletin_semestral.sitio`."""
    base = tmp_path / "semestral"
    edicion_publicada(base, "2026-2", 8)
    destino = tmp_path / "sitio"

    codigo = main(["--datos", str(base), "--destino", str(destino)])

    assert codigo == 0
    assert (destino / "index.html").is_file()
    assert (destino / "vol-8" / "boletin-vol-8.pdf").is_file()


def test_el_indice_no_enlaza_fuera_del_sitio(tmp_path):
    """El boletín ya no vive dentro del sitio de empleos: no hay página padre."""
    base = tmp_path / "semestral"
    edicion_publicada(base, "2026-2", 8)

    publicar(base, tmp_path / "sitio")

    assert "../index.html" not in (tmp_path / "sitio" / "index.html").read_text("utf-8")


def test_el_indice_del_sitio_lleva_la_cabecera(tmp_path):
    base = tmp_path / "semestral"
    edicion_publicada(base, "2026-2", 8)
    destino = tmp_path / "sitio" / "semestral"

    publicar(base, destino)

    indice = HTMLParser((destino / "index.html").read_text(encoding="utf-8"))
    assert indice.css_first(".cabecera .cabecera__titulo") is not None
    assert indice.css_first(".riel") is None
    assert indice.css_first(".hoja") is None
    assert indice.css_first('script[src="riel.js"]') is None


def test_el_indice_del_sitio_lleva_el_icono(tmp_path):
    base = tmp_path / "semestral"
    edicion_publicada(base, "2026-2", 8)
    destino = tmp_path / "sitio" / "semestral"

    publicar(base, destino)

    indice = HTMLParser((destino / "index.html").read_text(encoding="utf-8"))
    assert indice.css_first('link[rel="icon"]').attributes["href"] == "icono-32.png"
    assert indice.css_first('link[rel="apple-touch-icon"]').attributes["href"] == "icono-180.png"
    assert (destino / "icono-32.png").is_file()
