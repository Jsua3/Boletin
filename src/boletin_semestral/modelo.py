"""Qué es una edición válida del boletín semestral y qué le falta para publicarse.

El archivo `edicion.toml` se valida contra estos modelos. Ningún campo admite
claves desconocidas: un error de dedo en un nombre de campo debe avisarse, no
ignorarse en silencio.
"""

from enum import StrEnum
from typing import Annotated, Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, field_validator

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


Seccion = Annotated[
    SeccionTexto
    | SeccionCifras
    | SeccionProyectos
    | SeccionComparativo
    | SeccionVideos
    | SeccionImagen
    | SeccionSistema
    | SeccionDocentes
    | SeccionBalance,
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
        if seccion.tipo == "docentes":
            nombres.extend(seccion.nombres_de_fotos())
    return list(dict.fromkeys(nombres))
