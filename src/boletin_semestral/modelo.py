"""Qué es una edición válida del boletín semestral y qué le falta para publicarse.

El archivo `edicion.toml` se valida contra estos modelos. Ningún campo admite
claves desconocidas: un error de dedo en un nombre de campo debe avisarse, no
ignorarse en silencio.
"""

import re
from enum import StrEnum
from typing import Annotated, Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

TIPOS_DE_SECCION = (
    "texto",
    "cifras",
    "proyectos",
    "comparativo",
    "videos",
    "imagen",
    "sistema",
    "docentes",
    "balance",
    "vitrina",
    "monitores",
)

# Los iconos de línea que el programa sabe dibujar (plantillas/_iconos.html.j2).
ICONOS = (
    "diana",
    "enlace",
    "personas",
    "grafica",
    "hoja",
    "chip",
    "arbol",
    "bombillo",
    "libro",
    "egresado",
    "lupa",
    "lista",
    "caja",
    "barras",
    "medalla",
)
Icono = Literal[ICONOS]

# Los dibujos de trazo que adornan apartados, cifras y proyectos (plantillas/_dibujos.html.j2).
DIBUJOS = (
    "mundo",
    "medalla",
    "maletin",
    "birrete",
    "tapa",
    "cohete",
    "huella",
    "reciclaje",
    "brote",
    "cafe",
    "grafica",
    "tienda",
    "ave",
    "barras",
    "casas",
    "pizarra",
    "insignia",
    "casco",
    "personas",
    "ubicacion",
    "navegador",
)
Dibujo = Literal[DIBUJOS]


class _Modelo(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Estado(StrEnum):
    BORRADOR = "borrador"
    APROBADA = "aprobada"


Porcentaje = Annotated[float, Field(ge=0, le=100)]


class Foto(_Modelo):
    archivo: str
    pie: str = ""


class Cifra(_Modelo):
    valor: str
    texto: str
    dibujo: Dibujo | None = None


class Proyecto(_Modelo):
    nombre: str
    docentes: list[str] = []
    programas: list[str] = []
    descripcion: str = ""
    foto: str | None = None
    # Sale solo si el proyecto no tiene foto.
    dibujo: Dibujo | None = None


class Indicador(_Modelo):
    nombre: str
    anterior: Porcentaje
    actual: Porcentaje


class Grupo(_Modelo):
    nombre: str
    indicadores: list[Indicador] = []


class Video(_Modelo):
    titulo: str
    enlace: str
    miniatura: str | None = None

    @field_validator("enlace")
    @classmethod
    def _solo_https(cls, enlace: str) -> str:
        if not enlace.startswith("https://"):
            raise ValueError("el enlace del video debe empezar con https://")
        return enlace


class _Seccion(_Modelo):
    etiqueta: str
    titulo: str
    pendiente: str | None = None
    # Dibujo de trazo junto al título.
    dibujo: Dibujo | None = None

    def tiene_contenido(self) -> bool:
        raise NotImplementedError

    def nombres_de_fotos(self) -> list[str]:
        return []


class SeccionTexto(_Seccion):
    tipo: Literal["texto"]
    cuerpo: str = ""
    fotos: list[Foto] = Field(default=[], max_length=3)

    def tiene_contenido(self) -> bool:
        return bool(self.cuerpo.strip())

    def nombres_de_fotos(self) -> list[str]:
        return [f.archivo for f in self.fotos]


class SeccionCifras(_Seccion):
    tipo: Literal["cifras"]
    cifras: list[Cifra] = Field(default=[], max_length=6)
    foto: str | None = None

    def tiene_contenido(self) -> bool:
        return bool(self.cifras)

    def nombres_de_fotos(self) -> list[str]:
        return [self.foto] if self.foto else []


class SeccionProyectos(_Seccion):
    tipo: Literal["proyectos"]
    proyectos: list[Proyecto] = []

    def tiene_contenido(self) -> bool:
        return bool(self.proyectos)

    def nombres_de_fotos(self) -> list[str]:
        return [p.foto for p in self.proyectos if p.foto]


class SeccionComparativo(_Seccion):
    tipo: Literal["comparativo"]
    periodo_anterior: str = ""
    periodo_actual: str = ""
    meta: Porcentaje | None = None
    grupos: list[Grupo] = []

    def tiene_contenido(self) -> bool:
        return any(g.indicadores for g in self.grupos)


class SeccionVideos(_Seccion):
    tipo: Literal["videos"]
    videos: list[Video] = []

    def tiene_contenido(self) -> bool:
        return bool(self.videos)

    def nombres_de_fotos(self) -> list[str]:
        return [v.miniatura for v in self.videos if v.miniatura]


class SeccionImagen(_Seccion):
    tipo: Literal["imagen"]
    archivo: str | None = None
    descripcion: str = ""

    def tiene_contenido(self) -> bool:
        return bool(self.archivo)

    def nombres_de_fotos(self) -> list[str]:
        return [self.archivo] if self.archivo else []


class Elemento(_Modelo):
    nombre: str
    icono: Icono | None = None


class Paso(_Modelo):
    nombre: str
    texto: str = ""
    icono: Icono | None = None


class Linea(_Modelo):
    codigo: str
    nombre: str


class Eje(_Modelo):
    numero: str
    nombre: str
    icono: Icono | None = None
    lineas: list[Linea] = []


class Producto(_Modelo):
    nombre: str
    icono: Icono | None = None
    items: list[str] = []


class SeccionSistema(_Seccion):
    """La infografía del sistema de proyección social, dibujada con el diseño del boletín."""

    tipo: Literal["sistema"]
    objetivo: str = ""
    pdi: list[Paso] = []
    ejes: list[Eje] = []
    sublineas: list[Elemento] = []
    metodologia: Paso | None = None
    teoria_del_cambio: list[Elemento] = []
    evaluacion: str = ""
    productos: list[Producto] = []

    @field_validator("sublineas", "teoria_del_cambio", mode="before")
    @classmethod
    def _textos_a_fichas(cls, valor):
        # En el TOML cada elemento puede ser un texto o una ficha { nombre, icono }.
        if isinstance(valor, list):
            return [{"nombre": v} if isinstance(v, str) else v for v in valor]
        return valor

    def tiene_contenido(self) -> bool:
        return bool(self.objetivo.strip()) and bool(self.ejes)


class Docente(_Modelo):
    nombre: str
    foto: str | None = None
    proyectos: list[str] = []


class SeccionDocentes(_Seccion):
    """Los docentes de los proyectos, cada uno con su retrato y sus proyectos."""

    tipo: Literal["docentes"]
    introduccion: str = ""
    docentes: list[Docente] = []

    def tiene_contenido(self) -> bool:
        return bool(self.docentes)

    def nombres_de_fotos(self) -> list[str]:
        return [d.foto for d in self.docentes if d.foto]


class Barra(_Modelo):
    nombre: str
    valor: int = Field(ge=0)
    # Texto corto en rojo antes del nombre, por ejemplo «Eje 3».
    etiqueta: str = ""
    detalle: str = ""
    dibujo: Dibujo | None = None
    # Texto corto dentro de un círculo, por ejemplo el número de un ODS.
    insignia: str = ""
    destacada: bool = False


class Grafica(_Modelo):
    titulo: str
    barras: list[Barra] = []
    nota: str = ""


class SeccionBalance(_Seccion):
    """El balance del año: números grandes y gráficas de barras (por eje, por ODS…)."""

    tipo: Literal["balance"]
    introduccion: str = ""
    cifras: list[Cifra] = Field(default=[], max_length=6)
    graficas: list[Grafica] = []
    fuente: str = ""

    def tiene_contenido(self) -> bool:
        return bool(self.cifras) or any(g.barras for g in self.graficas)


# Los ids que ya usa la página: un bloque de vitrina no puede llamarse igual.
_ANCLAS_RESERVADAS = {"portada", "editorial", "contraportada"}
_ANCLA_DE_SECCION = re.compile(r"seccion-\d+")
_USUARIO_INSTAGRAM = re.compile(r"^[A-Za-z0-9._]{1,30}$")
_DIRECCION_INSTAGRAM = re.compile(r"^(https?://)?(www\.)?instagram\.com/", re.IGNORECASE)


def _usuario_de_instagram(escrito: str) -> str:
    """De «@suaa_35» o «https://www.instagram.com/suaa_35/?igsh=…» deja «suaa_35»."""
    usuario = _DIRECCION_INSTAGRAM.sub("", escrito.strip())
    usuario = re.split(r"[?#]", usuario)[0].strip("/").lstrip("@")
    if usuario and not _USUARIO_INSTAGRAM.fullmatch(usuario):
        raise ValueError("el Instagram debe ser un usuario, como suaa_35")
    return usuario


def _solo_https(enlace: str | None) -> str | None:
    if enlace is not None and not enlace.startswith("https://"):
        raise ValueError("el enlace debe empezar con https://")
    return enlace


class CifraCambio(_Modelo):
    """Una cifra de antes y después («8 → 0»). Sin `antes`, sale solo el número de después."""

    texto: str
    despues: str
    antes: str = ""


class PersonaCredito(_Modelo):
    nombre: str
    detalle: str = ""
    instagram: str = ""

    @field_validator("instagram")
    @classmethod
    def _instagram(cls, escrito: str) -> str:
        return _usuario_de_instagram(escrito)


class Credito(_Modelo):
    """Un rol de los créditos («Rediseño») con las personas que lo cumplieron."""

    rol: str
    personas: list[PersonaCredito] = Field(min_length=1)


class Pantalla(_Modelo):
    """Una pantalla del carrusel: la misma parte del sitio antes y después."""

    nombre: str
    # Nombre corto para la pestaña del carrusel; si falta, se usa el nombre.
    pestana: str = ""
    # Lo que se lee en la barra del navegador dibujado (solo texto, no es un enlace).
    direccion: str
    antes: str
    despues: str
    # Qué cambió, en una o dos frases.
    cambio: str = ""
    # Las de celular se muestran como dos teléfonos, no con la línea que se arrastra.
    celular: bool = False

    @property
    def etiqueta_corta(self) -> str:
        return self.pestana or self.nombre


class Sitio(_Modelo):
    """Un bloque de la vitrina: un sitio o herramienta web, con su carrusel o sus capturas."""

    # El id del bloque en la página; los monitores enlazan a él («#nexo-humboldt»).
    ancla: str = Field(pattern=r"^[a-z0-9-]+$")
    antetitulo: str = ""
    nombre: str
    texto: str = ""
    enlace: str | None = None
    boton: str = ""
    cifras: list[CifraCambio] = []
    creditos: list[Credito] = []
    pantallas: list[Pantalla] = []
    # Sin pantallas: una captura en el marco y otra que flota encima.
    captura: str | None = None
    captura_flotante: str | None = None
    nota: str = ""

    @field_validator("enlace")
    @classmethod
    def _enlace(cls, enlace: str | None) -> str | None:
        return _solo_https(enlace)


class SeccionVitrina(_Seccion):
    """Trabajos web mostrados en marcos de navegador: antes y después, cifras y créditos."""

    tipo: Literal["vitrina"]
    introduccion: str = ""
    sitios: list[Sitio] = []
    # Una línea al final del apartado; admite **negrita**.
    cierre: str = ""

    def tiene_contenido(self) -> bool:
        return bool(self.sitios)

    def nombres_de_fotos(self) -> list[str]:
        nombres = []
        for sitio in self.sitios:
            for pantalla in sitio.pantallas:
                nombres += [pantalla.antes, pantalla.despues]
            nombres += [n for n in (sitio.captura, sitio.captura_flotante) if n]
        return nombres


class Monitor(_Modelo):
    nombre: str
    programa: str = ""
    foto: str | None = None
    # El proyecto y el ancla del bloque de una vitrina donde se ve; sin proyecto, no sale nada.
    proyecto: str = ""
    ancla: str = ""
    instagram: str = ""

    @field_validator("instagram")
    @classmethod
    def _instagram(cls, escrito: str) -> str:
        return _usuario_de_instagram(escrito)


class SeccionMonitores(_Seccion):
    """Los monitores del semestre: foto pequeña, programa, su proyecto y su Instagram."""

    tipo: Literal["monitores"]
    introduccion: str = ""
    monitores: list[Monitor] = []

    def tiene_contenido(self) -> bool:
        return bool(self.monitores)

    def nombres_de_fotos(self) -> list[str]:
        return [m.foto for m in self.monitores if m.foto]


Seccion = Annotated[
    SeccionTexto
    | SeccionCifras
    | SeccionProyectos
    | SeccionComparativo
    | SeccionVideos
    | SeccionImagen
    | SeccionSistema
    | SeccionDocentes
    | SeccionBalance
    | SeccionVitrina
    | SeccionMonitores,
    Field(discriminator="tipo"),
]


class Portada(_Modelo):
    titular: str = ""
    foto: str | None = None


class Editorial(_Modelo):
    titulo: str = ""
    cuerpo: str = ""
    # Frase destacada que sale después del primer párrafo.
    cita: str = ""
    firma: str = ""


class Contraportada(_Modelo):
    foto: str | None = None


class Edicion(_Modelo):
    volumen: int = Field(ge=1)
    semestre: str = Field(pattern=r"^\d{4}-[12]$")
    fecha: str
    estado: Estado = Estado.BORRADOR
    portada: Portada
    editorial: Editorial
    contraportada: Contraportada = Contraportada()
    secciones: list[Seccion]

    @model_validator(mode="after")
    def _anclas_de_los_monitores(self) -> "Edicion":
        anclas = [sitio.ancla for s in self.secciones if s.tipo == "vitrina" for sitio in s.sitios]
        for ancla in anclas:
            if ancla in _ANCLAS_RESERVADAS or _ANCLA_DE_SECCION.fullmatch(ancla):
                raise ValueError(
                    f"El ancla «{ancla}» está reservada para otra parte del boletín; usa otra"
                )
            if anclas.count(ancla) > 1:
                raise ValueError(
                    f"El ancla «{ancla}» se repite: cada bloque de una vitrina necesita la suya"
                )
        for seccion in self.secciones:
            if seccion.tipo != "monitores":
                continue
            for monitor in seccion.monitores:
                if monitor.ancla and monitor.ancla not in anclas:
                    raise ValueError(
                        f"El monitor «{monitor.nombre}» lleva a «#{monitor.ancla}», "
                        "que no es ningún bloque de una vitrina"
                    )
        return self


class Pendiente(NamedTuple):
    lugar: str
    motivo: str


def antetitulo(indice: int, seccion: _Seccion) -> str:
    """El antetítulo numerado que va sobre el título: «04 · Planeta»."""
    return f"{indice + 1:02d} · {seccion.etiqueta}"


def lugar_de(indice: int, seccion: _Seccion) -> str:
    """Cómo se nombra una sección en la lista de pendientes."""
    return f"{antetitulo(indice, seccion)} — {seccion.titulo}"


def pendientes(edicion: Edicion) -> list[Pendiente]:
    """Lo que le falta a la edición, en el orden en que aparece en el boletín."""
    resultado = []

    faltan_en_portada = []
    if not edicion.portada.titular.strip():
        faltan_en_portada.append("el titular")
    if not edicion.portada.foto:
        faltan_en_portada.append("la foto")
    if faltan_en_portada:
        resultado.append(Pendiente("Portada", "Falta " + " y ".join(faltan_en_portada)))

    if not edicion.editorial.cuerpo.strip():
        resultado.append(Pendiente("Editorial", "Falta el texto"))

    for indice, seccion in enumerate(edicion.secciones):
        lugar = lugar_de(indice, seccion)
        if seccion.pendiente:
            resultado.append(Pendiente(lugar, seccion.pendiente))
        elif not seccion.tiene_contenido():
            resultado.append(Pendiente(lugar, "Sin contenido"))

    return resultado


def fotos_nombradas(edicion: Edicion) -> list[str]:
    """Todas las fotos que nombra la edición, sin repetir y en orden de aparición."""
    nombres = [edicion.portada.foto]
    for seccion in edicion.secciones:
        nombres.extend(seccion.nombres_de_fotos())
    nombres.append(edicion.contraportada.foto)
    return list(dict.fromkeys(n for n in nombres if n))


def fotos_de_retrato(edicion: Edicion) -> list[str]:
    """Las fotos que se dibujan como retrato: piden menos ancho que una foto a lo ancho."""
    nombres = []
    for seccion in edicion.secciones:
        if seccion.tipo in ("docentes", "monitores"):
            nombres.extend(seccion.nombres_de_fotos())
        elif seccion.tipo == "vitrina":
            for sitio in seccion.sitios:
                for pantalla in sitio.pantallas:
                    if pantalla.celular:
                        nombres += [pantalla.antes, pantalla.despues]
    return list(dict.fromkeys(nombres))
