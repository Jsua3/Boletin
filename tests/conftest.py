"""Datos de prueba compartidos por las pruebas del boletín semestral."""

import os
import shutil
import tomllib
from collections.abc import Iterator
from pathlib import Path

import pytest
from PIL import Image
from playwright.sync_api import Browser, Error, sync_playwright

from boletin_semestral.modelo import Edicion
from boletin_semestral.render import Modo, copiar_estaticos, renderizar

EDICION_COMPLETA = """\
volumen = 8
semestre = "2026-2"
fecha = "Diciembre 2026"
estado = "borrador"

[portada]
titular = "Ecohumboldt, entre las 20 experiencias del país en acción climática"
foto = "portada.jpg"

[editorial]
titulo = "Construyendo *impacto* desde la academia"
cuerpo = "Primer párrafo.\\n\\nSegundo párrafo con **negrita**."
firma = "Coordinación de Proyección Social"

[[secciones]]
tipo = "cifras"
etiqueta = "Cifras"
titulo = "El semestre en *números*"
foto = "siembra.jpg"
cifras = [
  { valor = "20", texto = "experiencias significativas" },
  { valor = "4", texto = "emprendimientos" },
]

[[secciones]]
tipo = "texto"
etiqueta = "Planeta"
titulo = "Nuestro compromiso con el *planeta*"
cuerpo = "VII jornada de siembra."
fotos = [{ archivo = "siembra.jpg", pie = "Siembra" }, { archivo = "taller.jpg", pie = "Taller" }]

[[secciones]]
tipo = "proyectos"
etiqueta = "Comunidades"
titulo = "Proyectos que *transforman*"

[[secciones.proyectos]]
nombre = "Huellas con Bienestar"
docentes = ["Diana María Melo Taborda"]
programas = ["Ingeniería de Software", "Medicina Veterinaria"]
descripcion = "Bienestar animal."
foto = "taller.jpg"

[[secciones]]
tipo = "comparativo"
etiqueta = "Prácticas empresariales"
titulo = "Indicadores de *prácticas*"
periodo_anterior = "2025-2"
periodo_actual = "2026-2"
meta = 80

[[secciones.grupos]]
nombre = "Ingeniería Industrial"
indicadores = [{ nombre = "Impacto de la empresa", anterior = 90.0, actual = 100.0 }]

[[secciones]]
tipo = "videos"
etiqueta = "Videos"
titulo = "Videos de la *proyección social*"

[[secciones.videos]]
titulo = "Siembra 2026"
enlace = "https://www.youtube.com/watch?v=abc123XYZ00"
miniatura = "siembra.jpg"

[[secciones]]
tipo = "imagen"
etiqueta = "Sistema"
titulo = "Sistema de *proyección social*"
archivo = "sistema.png"
descripcion = "Ejes, líneas y productos del sistema de proyección social"
"""

FOTOS_DE_LA_EDICION = ("portada.jpg", "siembra.jpg", "taller.jpg", "sistema.png")


def foto_jpg(ruta: Path, ancho: int = 1200, alto: int = 800) -> Path:
    """Una imagen lisa del tamaño pedido; el formato sale de la extensión."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (ancho, alto), (20, 61, 104)).save(ruta)
    return ruta


@pytest.fixture
def carpeta_edicion(tmp_path) -> Path:
    """Una edición 2026-2 completa, sin pendientes, con todas sus fotos."""
    carpeta = tmp_path / "semestral" / "2026-2"
    carpeta.mkdir(parents=True)
    (carpeta / "edicion.toml").write_text(EDICION_COMPLETA, encoding="utf-8")
    for nombre in FOTOS_DE_LA_EDICION:
        foto_jpg(carpeta / "fotos" / nombre)
    return carpeta


def edicion_publicada(
    base: Path, semestre: str, volumen: int, *, aprobada: bool = True, con_publicada: bool = True
) -> Path:
    """Deja en disco una edición como la dejaría `semestral armar`: TOML y, si toca, publicada/."""
    carpeta = base / semestre
    carpeta.mkdir(parents=True)
    anio, mitad = semestre.split("-")
    fecha = f"{'Junio' if mitad == '1' else 'Diciembre'} {anio}"
    (carpeta / "edicion.toml").write_text(
        f'volumen = {volumen}\nsemestre = "{semestre}"\nfecha = "{fecha}"\n'
        f'estado = "{"aprobada" if aprobada else "borrador"}"\nsecciones = []\n\n'
        f'[portada]\ntitular = "Titular del Vol. {volumen}"\n\n[editorial]\ncuerpo = "Texto."\n',
        encoding="utf-8",
    )
    if con_publicada:
        publicada = carpeta / "publicada"
        publicada.mkdir()
        (publicada / "index.html").write_text(f"<html>Vol. {volumen}</html>", encoding="utf-8")
        (publicada / f"boletin-vol-{volumen}.pdf").write_bytes(b"%PDF-falso")
    return carpeta


def leer_datos(carpeta: Path) -> dict:
    """El TOML de una edición como diccionario, para modificarlo en las pruebas."""
    with (carpeta / "edicion.toml").open("rb") as f:
        return tomllib.load(f)


def escribir_edicion(
    edicion: Edicion, carpeta_edicion: Path, destino: Path, modo: Modo = Modo.FINAL
) -> Path:
    """Deja en `destino` la web de la edición (HTML, estáticos y fotos) y devuelve su HTML."""
    destino.mkdir(parents=True)
    (destino / "index.html").write_text(renderizar(edicion, modo), encoding="utf-8")
    copiar_estaticos(destino)
    shutil.copytree(carpeta_edicion / "fotos", destino / "fotos")
    return destino / "index.html"


@pytest.fixture(scope="module")
def navegador() -> Iterator[Browser]:
    """Chromium para las pruebas de navegador; sin él, se saltan.

    `BOLETIN_CHROMIUM` apunta a otro ejecutable, por si el de Playwright no está instalado.
    Es de módulo y no de sesión: Playwright no admite dos `sync_playwright()` a la vez, y las
    pruebas de PDF abren el suyo.
    """
    ejecutable = os.environ.get("BOLETIN_CHROMIUM")
    with sync_playwright() as p:
        try:
            navegador = p.chromium.launch(executable_path=ejecutable)
        except Error:
            if ejecutable:
                raise
            pytest.skip("Chromium no disponible (BOLETIN_CHROMIUM o playwright install)")
        yield navegador
        navegador.close()


# El apartado «Sistema de proyección social» del Vol. 8, con un icono en cada ficha.
SISTEMA = {
    "tipo": "sistema",
    "etiqueta": "Sistema",
    "titulo": "Sistema de *proyección social*",
    "objetivo": (
        "Fortalecer la relación universidad–sociedad mediante estrategias de proyección social "
        "que integren ingeniería y ciencias básicas para generar soluciones sostenibles, "
        "innovadoras y con impacto territorial, alineadas con los ODS y el Plan de Desarrollo "
        "Institucional."
    ),
    "pdi": [
        {
            "nombre": "Línea PDI",
            "texto": "Fortalecimiento académico: Proyección Social",
            "icono": "diana",
        },
        {
            "nombre": "Programa PDI",
            "texto": "Relacionamiento con el sector externo",
            "icono": "enlace",
        },
        {
            "nombre": "Proyecto PDI",
            "texto": "Generación de programas de impacto social con la comunidad, articulados "
            "a los ODS y a la misión institucional",
            "icono": "personas",
        },
    ],
    "ejes": [
        {
            "numero": "2",
            "nombre": "Desarrollo productivo, empresarial y economía solidaria",
            "icono": "grafica",
            "lineas": [{"codigo": "2.1", "nombre": "Fortalecimiento empresarial y emprendimiento"}],
        },
        {
            "numero": "3",
            "nombre": "Sostenibilidad ambiental y desarrollo territorial",
            "icono": "hoja",
            "lineas": [
                {"codigo": "3.1", "nombre": "Gestión ambiental y educación ecológica"},
                {"codigo": "3.3", "nombre": "Desarrollo territorial sostenible"},
            ],
        },
        {
            "numero": "4",
            "nombre": "Innovación, ciencia, tecnología y transformación digital",
            "icono": "chip",
            "lineas": [
                {"codigo": "4.1", "nombre": "Innovación social y productiva"},
                {
                    "codigo": "4.3",
                    "nombre": "Transformación digital y uso de TIC para el desarrollo",
                },
            ],
        },
    ],
    "sublineas": [
        {"nombre": "Ingeniería para el Desarrollo Sostenible y el Territorio", "icono": "arbol"},
        {
            "nombre": "Innovación, Transformación Digital y Productividad Organizacional",
            "icono": "bombillo",
        },
        {"nombre": "Articulación Académica y Proyección Formativa", "icono": "libro"},
        {"nombre": "Red de Egresados y Vinculación Profesional", "icono": "egresado"},
    ],
    "metodologia": {
        "nombre": "Investigación–participación",
        "texto": "Enfoque colaborativo que integra conocimiento académico y saberes del entorno "
        "para generar soluciones con impacto social.",
        "icono": "lupa",
    },
    "teoria_del_cambio": [
        {"nombre": "Insumos", "icono": "lista"},
        {"nombre": "Actividades", "icono": "personas"},
        {"nombre": "Productos", "icono": "caja"},
        {"nombre": "Resultados", "icono": "barras"},
        {"nombre": "Impactos", "icono": "diana"},
    ],
    "evaluacion": "Evaluación continua para mejorar la calidad y el impacto.",
    "productos": [
        {
            "nombre": "Gestión y reconocimiento",
            "icono": "medalla",
            "items": [
                "Proyectos en convocatorias internas y externas",
                "Productos de apropiación social del conocimiento",
                "Reconocimiento del sector externo",
            ],
        },
        {
            "nombre": "Impacto y calidad",
            "icono": "barras",
            "items": ["Indicadores de calidad", "Cobertura", "Eficacia", "Eficiencia", "Impacto"],
        },
    ],
}


def edicion_con_sistema(carpeta_edicion: Path, sistema: dict | None = None) -> Edicion:
    """La edición de prueba con el apartado del sistema al final (queda como el 07)."""
    datos = leer_datos(carpeta_edicion)
    datos["secciones"].append(SISTEMA if sistema is None else sistema)
    return Edicion.model_validate(datos)


DOCENTES = {
    "tipo": "docentes",
    "etiqueta": "Docentes",
    "titulo": "Vinculación de *docentes*",
    "introduccion": "Los docentes que lideran los proyectos postulados para 2027.",
    "docentes": [
        {
            "nombre": "Andrea Gómez Escudero",
            "foto": "docente-uno.jpg",
            "proyectos": ["Más allá del grano, Café con Valor"],
        },
        {
            "nombre": "Mónica María Vásquez Arias",
            "foto": "docente-dos.jpg",
            "proyectos": ["Economía popular del Quindío", "PRAE con biodiversidad y avifauna"],
        },
        {"nombre": "José Alfredo Ramírez", "proyectos": ["Economía popular del Quindío"]},
    ],
}


def edicion_con_docentes(carpeta_edicion: Path, docentes: dict | None = None) -> Edicion:
    """La edición de prueba con el apartado de docentes al final (queda como el 07).

    Deja en `fotos/` los dos retratos que nombra `DOCENTES`.
    """
    for nombre in ("docente-uno.jpg", "docente-dos.jpg"):
        foto_jpg(carpeta_edicion / "fotos" / nombre, 480, 600)
    datos = leer_datos(carpeta_edicion)
    datos["secciones"].append(DOCENTES if docentes is None else docentes)
    return Edicion.model_validate(datos)


BALANCE = {
    "tipo": "balance",
    "etiqueta": "Balance 2026",
    "titulo": "Balance *2026*",
    "dibujo": "grafica",
    "introduccion": "Lo que sumaron en el año las actividades de proyección social.",
    "cifras": [
        {"valor": "28", "texto": "actividades", "dibujo": "pizarra"},
        {"valor": "1.171", "texto": "personas beneficiadas", "dibujo": "personas"},
    ],
    "fuente": "Indicadores de Proyección Social 2026.",
    "graficas": [
        {
            "titulo": "Personas beneficiadas por eje",
            "barras": [
                {
                    "etiqueta": "Eje 3",
                    "nombre": "Sostenibilidad ambiental",
                    "valor": 540,
                    "detalle": "11 actividades",
                    "dibujo": "reciclaje",
                },
                {"etiqueta": "Eje 2", "nombre": "Desarrollo productivo", "valor": 135},
            ],
        },
        {
            "titulo": "Personas beneficiadas por ODS",
            "nota": "32 % llegó por acción por el clima.",
            "barras": [
                {
                    "insignia": "13",
                    "nombre": "Acción por el clima",
                    "valor": 376,
                    "destacada": True,
                },
                {"insignia": "4", "nombre": "Educación de calidad", "valor": 94},
            ],
        },
    ],
}


def edicion_con_balance(carpeta_edicion: Path, balance: dict | None = None) -> Edicion:
    """La edición de prueba con el apartado de balance al final (queda como el 07)."""
    datos = leer_datos(carpeta_edicion)
    datos["secciones"].append(BALANCE if balance is None else balance)
    return Edicion.model_validate(datos)
