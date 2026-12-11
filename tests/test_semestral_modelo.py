"""El modelo de la edición: qué archivo es válido y qué cuenta como pendiente."""

import pytest
import tomli_w
from conftest import DOCENTES, SISTEMA, edicion_con_docentes, edicion_con_sistema, leer_datos
from pydantic import ValidationError

from boletin_semestral.edicion import ErrorEdicion, cargar
from boletin_semestral.modelo import (
    Edicion,
    antetitulo,
    fotos_de_retrato,
    fotos_nombradas,
    pendientes,
)


def _edicion(carpeta, **cambios) -> Edicion:
    datos = leer_datos(carpeta)
    datos.update(cambios)
    return Edicion.model_validate(datos)


def test_una_edicion_completa_valida_y_no_tiene_pendientes(carpeta_edicion):
    edicion = _edicion(carpeta_edicion)

    assert edicion.volumen == 8
    assert len(edicion.secciones) == 6
    assert pendientes(edicion) == []


def test_tipo_desconocido_falla(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][0]["tipo"] = "foto"

    with pytest.raises(ValidationError):
        Edicion.model_validate(datos)


def test_porcentaje_fuera_de_rango_falla(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][3]["grupos"][0]["indicadores"][0]["actual"] = 101

    with pytest.raises(ValidationError):
        Edicion.model_validate(datos)


def test_enlace_de_video_sin_https_falla(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][4]["videos"][0]["enlace"] = "http://www.youtube.com/watch?v=abc123XYZ00"

    with pytest.raises(ValidationError):
        Edicion.model_validate(datos)


def test_semestre_mal_escrito_falla(carpeta_edicion):
    with pytest.raises(ValidationError):
        _edicion(carpeta_edicion, semestre="2026-3")


def test_campo_desconocido_falla(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][0]["color"] = "rojo"

    with pytest.raises(ValidationError):
        Edicion.model_validate(datos)


def test_seccion_marcada_pendiente_cuenta(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][1]["pendiente"] = "Falta X"

    resultado = pendientes(Edicion.model_validate(datos))

    assert len(resultado) == 1
    assert resultado[0].motivo == "Falta X"
    assert resultado[0].lugar == "02 · Planeta — Nuestro compromiso con el *planeta*"


def test_seccion_sin_contenido_minimo_cuenta(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][1]["cuerpo"] = ""
    datos["secciones"][0]["cifras"] = []
    del datos["secciones"][5]["archivo"]

    resultado = pendientes(Edicion.model_validate(datos))

    assert len(resultado) == 3
    assert all(p.motivo == "Sin contenido" for p in resultado)
    lugares = " ".join(p.lugar for p in resultado)
    assert "01 · Cifras" in lugares
    assert "02 · Planeta" in lugares
    assert "06 · Sistema" in lugares


def test_portada_sin_titular_y_editorial_sin_cuerpo_cuentan(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    datos["portada"]["titular"] = ""
    datos["editorial"]["cuerpo"] = ""

    lugares = [p.lugar for p in pendientes(Edicion.model_validate(datos))]

    assert lugares == ["Portada", "Editorial"]


def test_antetitulo_numera_desde_uno_con_dos_cifras(carpeta_edicion):
    edicion = _edicion(carpeta_edicion)

    assert antetitulo(1, edicion.secciones[1]) == "02 · Planeta"


def test_fotos_nombradas_sin_repetir_en_orden(carpeta_edicion):
    edicion = _edicion(carpeta_edicion)

    assert fotos_nombradas(edicion) == ["portada.jpg", "siembra.jpg", "taller.jpg", "sistema.png"]


def test_sistema_valido_no_tiene_pendientes(carpeta_edicion):
    edicion = edicion_con_sistema(carpeta_edicion)

    assert edicion.secciones[-1].tipo == "sistema"
    assert pendientes(edicion) == []


def test_sistema_sin_ejes_queda_pendiente(carpeta_edicion):
    edicion = edicion_con_sistema(carpeta_edicion, dict(SISTEMA, ejes=[]))

    lugares = [p.lugar for p in pendientes(edicion)]
    assert lugares == ["07 · Sistema — Sistema de *proyección social*"]


def test_sistema_acepta_textos_o_fichas(carpeta_edicion):
    sistema = dict(
        SISTEMA,
        sublineas=["Una", {"nombre": "Dos", "icono": "libro"}],
        teoria_del_cambio=["Insumos", "Impactos"],
    )

    seccion = edicion_con_sistema(carpeta_edicion, sistema).secciones[-1]

    assert [(s.nombre, s.icono) for s in seccion.sublineas] == [("Una", None), ("Dos", "libro")]
    assert [p.nombre for p in seccion.teoria_del_cambio] == ["Insumos", "Impactos"]


def test_icono_desconocido_dice_los_validos(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    metodologia = dict(SISTEMA["metodologia"], icono="lupita")
    datos["secciones"].append(dict(SISTEMA, metodologia=metodologia))
    (carpeta_edicion / "edicion.toml").write_text(tomli_w.dumps(datos), encoding="utf-8")

    with pytest.raises(ErrorEdicion) as error:
        cargar(carpeta_edicion)

    mensaje = str(error.value)
    assert "icono" in mensaje
    assert "lupita" in mensaje
    assert "diana" in mensaje


def test_docentes_validos_no_tienen_pendientes(carpeta_edicion):
    edicion = edicion_con_docentes(carpeta_edicion)

    assert edicion.secciones[-1].tipo == "docentes"
    assert pendientes(edicion) == []


def test_docentes_vacio_queda_pendiente(carpeta_edicion):
    vacio = {k: v for k, v in DOCENTES.items() if k != "docentes"}

    faltan = pendientes(edicion_con_docentes(carpeta_edicion, vacio))

    assert [(p.lugar, p.motivo) for p in faltan] == [
        ("07 · Docentes — Vinculación de *docentes*", "Sin contenido")
    ]


def test_docentes_nombran_sus_fotos(carpeta_edicion):
    edicion = edicion_con_docentes(carpeta_edicion)

    nombradas = fotos_nombradas(edicion)

    assert {"docente-uno.jpg", "docente-dos.jpg"} <= set(nombradas)
    assert fotos_de_retrato(edicion) == ["docente-uno.jpg", "docente-dos.jpg"]


# ---------- Dibujos de trazo ----------


def test_dibujo_desconocido_dice_los_validos(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][0]["cifras"][0]["dibujo"] = "unicornio"
    (carpeta_edicion / "edicion.toml").write_text(tomli_w.dumps(datos), encoding="utf-8")

    with pytest.raises(ErrorEdicion) as error:
        cargar(carpeta_edicion)

    mensaje = str(error.value)
    assert "«unicornio» no es válido" in mensaje
    assert "mundo" in mensaje and "casco" in mensaje


def test_dibujo_es_opcional_en_apartado_cifra_y_proyecto(carpeta_edicion):
    datos = leer_datos(carpeta_edicion)
    datos["secciones"][0]["dibujo"] = "barras"
    datos["secciones"][0]["cifras"][0]["dibujo"] = "mundo"

    edicion = Edicion.model_validate(datos)

    assert edicion.secciones[0].dibujo == "barras"
    assert edicion.secciones[0].cifras[0].dibujo == "mundo"
    assert edicion.secciones[0].cifras[1].dibujo is None


# ---------- Balance anual ----------


def test_balance_valido_no_tiene_pendientes(carpeta_edicion):
    from conftest import edicion_con_balance

    edicion = edicion_con_balance(carpeta_edicion)

    assert edicion.secciones[-1].tipo == "balance"
    assert pendientes(edicion) == []


def test_balance_vacio_queda_pendiente(carpeta_edicion):
    from conftest import edicion_con_balance

    vacio = {"tipo": "balance", "etiqueta": "Balance 2026", "titulo": "Balance *2026*"}

    lugares = [p.lugar for p in pendientes(edicion_con_balance(carpeta_edicion, vacio))]

    assert lugares == ["07 · Balance 2026 — Balance *2026*"]


def test_barra_con_valor_negativo_es_error(carpeta_edicion):
    from conftest import BALANCE, edicion_con_balance

    grafica = {"titulo": "X", "barras": [{"nombre": "Mal", "valor": -3}]}

    with pytest.raises(ValidationError):
        edicion_con_balance(carpeta_edicion, dict(BALANCE, graficas=[grafica]))


# ---------- Apartado «vitrina» (EmprendeLab) y «monitores» ----------


def test_vitrina_se_carga_y_nombra_sus_fotos(carpeta_edicion):
    from conftest import edicion_con_vitrina

    edicion = edicion_con_vitrina(carpeta_edicion)
    vitrina = next(s for s in edicion.secciones if s.tipo == "vitrina")

    assert [p.etiqueta_corta for p in vitrina.sitios[0].pantallas] == ["Portada", "Celular"]
    assert vitrina.nombres_de_fotos() == [
        "a1.jpg",
        "d1.jpg",
        "a2.jpg",
        "d2.jpg",
        "cap.jpg",
        "flo.jpg",
    ]
    assert pendientes(edicion) == []


@pytest.mark.parametrize(
    "escrito",
    ["suaa_35", "@suaa_35", "https://www.instagram.com/suaa_35/", "instagram.com/suaa_35"],
)
def test_instagram_se_guarda_como_usuario(escrito):
    from boletin_semestral.modelo import Monitor, PersonaCredito

    assert Monitor(nombre="X", instagram=escrito).instagram == "suaa_35"
    assert PersonaCredito(nombre="X", instagram=escrito).instagram == "suaa_35"


def test_instagram_invalido_dice_como_es():
    from boletin_semestral.modelo import Monitor

    with pytest.raises(ValidationError, match="usuario, como suaa_35"):
        Monitor(nombre="X", instagram="no vale con espacios")


def test_enlace_de_sitio_solo_https():
    from boletin_semestral.modelo import Sitio

    with pytest.raises(ValidationError, match="https://"):
        Sitio(ancla="a", nombre="A", enlace="http://emprendelab.co")


def test_monitor_con_ancla_inexistente_no_carga(carpeta_edicion):
    from conftest import edicion_con_monitores

    def mal(datos):
        datos["secciones"][-1]["monitores"][0]["ancla"] = "nexo-humbolt"

    with pytest.raises(ValidationError, match="Sebastián Ordóñez.*nexo-humbolt"):
        edicion_con_monitores(carpeta_edicion, mal)


def test_retratos_incluyen_monitores_y_celulares(carpeta_edicion):
    from conftest import edicion_con_monitores

    retratos = set(fotos_de_retrato(edicion_con_monitores(carpeta_edicion)))

    assert {"a2.jpg", "d2.jpg", "monitor-a.jpg"} <= retratos
    assert "a1.jpg" not in retratos


@pytest.mark.parametrize(
    "ancla, motivo",
    [("nexo-humboldt", "se repite"), ("portada", "reservada"), ("seccion-03", "reservada")],
)
def test_anclas_repetidas_o_reservadas_no_cargan(carpeta_edicion, ancla, motivo):
    from conftest import edicion_con_vitrina

    def cambiar(datos):
        datos["secciones"][-1]["sitios"][0]["ancla"] = ancla

    with pytest.raises(ValidationError, match=motivo):
        edicion_con_vitrina(carpeta_edicion, cambiar)
