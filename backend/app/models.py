"""Modelo de datos de Redactor P17.

- Todo lleva `despacho_id` (el juzgado) y nunca se cruza con otro juzgado.
- `version` = concurrencia optimista; `eliminado_en` = borrado lógico.
- Las respuestas del cuestionario y los textos de los borradores se guardan cifrados: traen
  nombres, domicilios y teléfonos de las partes.
"""

import enum
import uuid
from datetime import UTC, datetime

from cryptography.fernet import Fernet
from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    TypeDecorator,
    Uuid,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from app.config import get_settings


def ahora() -> datetime:
    return datetime.now(UTC)


def fernet() -> Fernet:
    return Fernet(get_settings().campo_clave.encode())


class Cifrado(TypeDecorator):
    """Texto cifrado a nivel campo (Fernet)."""

    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None or value == "":
            return None
        return fernet().encrypt(value.encode()).decode()

    def process_result_value(self, value, dialect):
        return None if value is None else fernet().decrypt(value.encode()).decode()


def _enum(e: type[enum.Enum], nombre: str):
    return Enum(e, name=nombre, values_callable=lambda x: [m.value for m in x])


class Base(DeclarativeBase):
    pass


class ConTiempos:
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora, onupdate=ahora)


class DelDespacho(ConTiempos):
    despacho_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("despacho.id"), index=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    eliminado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


# ---------------------------------------------------------------- catálogos


class Rol(enum.StrEnum):
    titular = "titular"  # juez o secretario: aprueba, administra machotes y usuarios
    proyectista = "proyectista"  # redacta y manda a revisión


class Estado(enum.StrEnum):
    borrador = "borrador"
    en_revision = "en_revision"
    devuelto = "devuelto"
    aprobado = "aprobado"


class Genero(enum.StrEnum):
    m = "m"
    f = "f"


# ---------------------------------------------------------------- tablas


class Despacho(ConTiempos, Base):
    __tablename__ = "despacho"
    nombre: Mapped[str] = mapped_column(String(200))
    zona_horaria: Mapped[str] = mapped_column(String(64), default="America/Chihuahua")
    ciudad: Mapped[str] = mapped_column(String(120), default="CHIHUAHUA, CHIHUAHUA")
    domicilio: Mapped[str | None] = mapped_column(String(300))


class Usuario(ConTiempos, Base):
    __tablename__ = "usuario"
    despacho_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("despacho.id"), index=True)
    nombre_completo: Mapped[str] = mapped_column(String(200))
    correo: Mapped[str] = mapped_column(String(254), unique=True)
    contrasena_hash: Mapped[str] = mapped_column(String(200))
    rol: Mapped[Rol] = mapped_column(_enum(Rol, "rol"))
    iniciales: Mapped[str | None] = mapped_column(String(12))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    totp_secreto: Mapped[str | None] = mapped_column(Cifrado)
    totp_activo: Mapped[bool] = mapped_column(Boolean, default=False)
    ultimo_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    intentos_fallidos: Mapped[int] = mapped_column(Integer, default=0)
    bloqueado_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    despacho: Mapped[Despacho] = relationship(lazy="joined")


class Sesion(ConTiempos, Base):
    __tablename__ = "sesion"
    usuario_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuario.id"), index=True)
    refresh_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revocada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reemplazada_por_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    ip: Mapped[str | None] = mapped_column(String(64))
    user_agent: Mapped[str | None] = mapped_column(String(300))


class Firmante(DelDespacho, Base):
    """Juez o jueza que firma. Guarda su diseño de Word preferido."""

    __tablename__ = "firmante"
    nombre: Mapped[str] = mapped_column(String(200))
    genero: Mapped[Genero] = mapped_column(_enum(Genero, "genero"))
    cargo: Mapped[str] = mapped_column(String(300))
    diseno: Mapped[dict] = mapped_column(JSON, default=dict)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)


class Machote(DelDespacho, Base):
    __tablename__ = "machote"
    clave: Mapped[str] = mapped_column(String(60))
    nombre: Mapped[str] = mapped_column(String(200))
    descripcion: Mapped[str] = mapped_column(Text, default="")
    preguntas: Mapped[list] = mapped_column(JSON, default=list)
    variantes: Mapped[list] = mapped_column(JSON, default=list)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)


class Parciales(ConTiempos, Base):
    """Bloques comunes del juzgado (encabezado, notificaciones, estrados, firma)."""

    __tablename__ = "parciales"
    despacho_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("despacho.id"), unique=True)
    bloques: Mapped[dict] = mapped_column(JSON, default=dict)
    version: Mapped[int] = mapped_column(Integer, default=1)


class Proyecto(DelDespacho, Base):
    __tablename__ = "proyecto"
    machote_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("machote.id"), index=True)
    firmante_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("firmante.id"))
    causa: Mapped[str] = mapped_column(String(60), index=True)
    titulo: Mapped[str] = mapped_column(String(300))
    respuestas: Mapped[str] = mapped_column(Cifrado)  # JSON
    escrito: Mapped[str | None] = mapped_column(Cifrado)  # texto del escrito u oficio que se acuerda
    estado: Mapped[Estado] = mapped_column(_enum(Estado, "estado"), default=Estado.borrador, index=True)
    variante_elegida: Mapped[str | None] = mapped_column(String(60))
    texto_final: Mapped[str | None] = mapped_column(Cifrado)
    diseno: Mapped[dict | None] = mapped_column(JSON)  # si se eligió uno distinto al del juez
    creado_por_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuario.id"))
    aprobado_por_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("usuario.id"))
    aprobado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    machote: Mapped[Machote] = relationship(lazy="joined")
    firmante: Mapped[Firmante | None] = relationship(lazy="joined")


class Borrador(ConTiempos, Base):
    __tablename__ = "borrador"
    proyecto_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("proyecto.id", ondelete="CASCADE"), index=True)
    variante: Mapped[str] = mapped_column(String(60))
    numero: Mapped[int] = mapped_column(Integer, default=1)  # 1 = generado; 2+ = ediciones
    texto: Mapped[str] = mapped_column(Cifrado)
    origen: Mapped[str] = mapped_column(String(20), default="generado")
    autor_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("usuario.id"))


class Comentario(ConTiempos, Base):
    __tablename__ = "comentario"
    proyecto_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("proyecto.id", ondelete="CASCADE"), index=True)
    autor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuario.id"))
    texto: Mapped[str] = mapped_column(Cifrado)

    autor: Mapped[Usuario] = relationship(lazy="joined")


class Auditoria(Base):
    """Bitácora de solo inserción (trigger en la BD)."""

    __tablename__ = "auditoria"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    despacho_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("despacho.id"), index=True)
    usuario_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("usuario.id"), index=True)
    accion: Mapped[str] = mapped_column(String(30), index=True)
    entidad: Mapped[str] = mapped_column(String(40))
    entidad_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    proyecto_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, index=True)
    detalle: Mapped[dict] = mapped_column(JSON, default=dict)
    ip: Mapped[str | None] = mapped_column(String(64))
    user_agent: Mapped[str | None] = mapped_column(String(300))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora, index=True)
