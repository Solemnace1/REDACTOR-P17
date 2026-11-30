import uuid
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import Estado, Genero, Rol
from app.redaccion.diseno import Diseno

T = TypeVar("T")


class Salida(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Pagina(BaseModel, Generic[T]):
    elementos: list[T]
    total: int
    pagina: int
    limite: int


# ---------------------------------------------------------------- auth / usuarios (misma forma que Expedientes y Contratos)


class LoginEntrada(BaseModel):
    correo: EmailStr
    contrasena: str = Field(min_length=1, max_length=200)
    codigo_totp: str | None = Field(default=None, max_length=10)
    recordarme: bool = False


class TokenSalida(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expira_en_segundos: int
    debe_configurar_2fa: bool = False


class UsuarioSalida(Salida):
    id: uuid.UUID
    nombre_completo: str
    correo: str
    rol: Rol
    activo: bool
    totp_activo: bool
    ultimo_login: datetime | None
    iniciales: str | None


class CambioContrasena(BaseModel):
    actual: str
    nueva: str = Field(min_length=12, max_length=200)


class Recuperar(BaseModel):
    correo: EmailStr


class Restablecer(BaseModel):
    token: str
    nueva: str = Field(min_length=12, max_length=200)


class Totp2FAInicio(BaseModel):
    secreto: str
    uri: str


class Totp2FAConfirmar(BaseModel):
    codigo: str = Field(min_length=6, max_length=8)


class UsuarioEntrada(BaseModel):
    nombre_completo: str = Field(min_length=1, max_length=200)
    correo: EmailStr
    contrasena: str = Field(min_length=12, max_length=200)
    rol: Rol
    iniciales: str | None = Field(None, max_length=12)


class UsuarioCambio(BaseModel):
    activo: bool | None = None
    rol: Rol | None = None
    iniciales: str | None = Field(None, max_length=12)


class SesionSalida(Salida):
    id: uuid.UUID
    creado_en: datetime
    expira_en: datetime
    ip: str | None
    user_agent: str | None
    actual: bool = False


# ---------------------------------------------------------------- juzgado


class JuzgadoSalida(Salida):
    id: uuid.UUID
    nombre: str
    ciudad: str
    domicilio: str | None


class JuzgadoCambio(BaseModel):
    nombre: str | None = Field(None, min_length=1, max_length=200)
    ciudad: str | None = Field(None, min_length=1, max_length=120)
    domicilio: str | None = Field(None, max_length=300)


class FirmanteEntrada(BaseModel):
    nombre: str = Field(min_length=3, max_length=200)
    genero: Genero
    cargo: str = Field(min_length=3, max_length=300)
    diseno: Diseno = Diseno()


class FirmanteCambio(BaseModel):
    nombre: str | None = Field(None, min_length=3, max_length=200)
    genero: Genero | None = None
    cargo: str | None = Field(None, min_length=3, max_length=300)
    diseno: Diseno | None = None
    activo: bool | None = None
    version: int


class FirmanteSalida(Salida):
    id: uuid.UUID
    nombre: str
    genero: Genero
    cargo: str
    diseno: dict
    activo: bool
    version: int


# ---------------------------------------------------------------- machotes


class Variante(BaseModel):
    clave: str = Field(pattern=r"^[a-z0-9_]{1,60}$")
    nombre: str = Field(min_length=1, max_length=120)
    descripcion: str = Field("", max_length=300)
    rubro: str = Field("", max_length=300)
    plantilla: str = Field(min_length=1, max_length=40000)


class MachoteEntrada(BaseModel):
    clave: str = Field(pattern=r"^[a-z0-9_]{1,60}$")
    nombre: str = Field(min_length=1, max_length=200)
    descripcion: str = Field("", max_length=500)
    preguntas: list[dict] = Field(max_length=80)
    variantes: list[Variante] = Field(min_length=1, max_length=6)


class MachoteCambio(BaseModel):
    nombre: str | None = Field(None, min_length=1, max_length=200)
    descripcion: str | None = Field(None, max_length=500)
    preguntas: list[dict] | None = Field(None, max_length=80)
    variantes: list[Variante] | None = Field(None, min_length=1, max_length=6)
    activo: bool | None = None
    version: int


class MachoteResumen(Salida):
    id: uuid.UUID
    clave: str
    nombre: str
    descripcion: str
    activo: bool
    version: int
    variantes_n: int = 0


class MachoteSalida(MachoteResumen):
    preguntas: list[dict]
    variantes: list[dict]


class ParcialesEntrada(BaseModel):
    bloques: dict[str, str]
    version: int


class VistaPreviaEntrada(BaseModel):
    machote: MachoteEntrada | None = None
    machote_id: uuid.UUID | None = None
    respuestas: dict = {}
    firmante_id: uuid.UUID | None = None
    escrito: str | None = Field(None, max_length=200_000)


class ExtraerEntrada(BaseModel):
    texto: str = Field(min_length=1, max_length=200_000)


# ---------------------------------------------------------------- proyectos


class Hallazgo(BaseModel):
    nivel: str
    codigo: str
    mensaje: str


class BorradorSalida(Salida):
    id: uuid.UUID | None = None
    variante: str
    nombre: str = ""
    numero: int = 1
    origen: str = "generado"
    texto: str
    faltantes: list[str] = []
    hallazgos: list[Hallazgo] = []
    creado_en: datetime | None = None


class ProyectoEntrada(BaseModel):
    machote_id: uuid.UUID
    firmante_id: uuid.UUID | None = None
    respuestas: dict
    escrito: str | None = Field(None, max_length=200_000)


class ProyectoCambio(BaseModel):
    respuestas: dict | None = None
    firmante_id: uuid.UUID | None = None
    escrito: str | None = Field(None, max_length=200_000)
    diseno: Diseno | None = None
    version: int


class EdicionEntrada(BaseModel):
    variante: str
    texto: str = Field(min_length=1, max_length=60000)
    version: int


class EleccionEntrada(BaseModel):
    variante: str
    version: int


class DecisionEntrada(BaseModel):
    version: int
    comentario: str | None = Field(None, max_length=4000)
    aceptar_avisos: bool = False


class ComentarioEntrada(BaseModel):
    texto: str = Field(min_length=1, max_length=4000)


class ComentarioSalida(Salida):
    id: uuid.UUID
    texto: str
    autor_nombre: str
    creado_en: datetime


class ProyectoResumen(Salida):
    id: uuid.UUID
    causa: str
    titulo: str
    machote_nombre: str
    estado: Estado
    variante_elegida: str | None
    firmante_nombre: str | None
    creado_por_nombre: str | None = None
    actualizado_en: datetime
    version: int


class ProyectoSalida(ProyectoResumen):
    machote_id: uuid.UUID
    firmante_id: uuid.UUID | None
    respuestas: dict
    escrito: str | None
    texto_final: str | None
    diseno: dict | None
    diseno_efectivo: dict
    borradores: list[BorradorSalida]
    comentarios: list[ComentarioSalida]
    aprobado_en: datetime | None


class DiferenciaSalida(BaseModel):
    tramos: list[dict]
    agregadas: int
    quitadas: int


class PanelSalida(BaseModel):
    por_estado: dict[str, int]
    pendientes_revision: list[ProyectoResumen]
    devueltos: list[ProyectoResumen]
    recientes: list[ProyectoResumen]
    por_machote: list[dict]


class AuditoriaSalida(Salida):
    id: uuid.UUID
    accion: str
    entidad: str
    entidad_id: uuid.UUID | None
    proyecto_id: uuid.UUID | None
    usuario_id: uuid.UUID | None
    detalle: dict
    creado_en: datetime
