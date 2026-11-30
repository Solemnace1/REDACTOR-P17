"""Matriz de permisos de Redactor P17: única fuente de verdad sobre quién puede hacer qué."""

from typing import Any

from fastapi import HTTPException, status

from app.models import Rol, Usuario

T, P = Rol.titular, Rol.proyectista

MATRIZ: dict[str, set[Rol]] = {
    "proyecto:ver": {T, P},
    "proyecto:crear": {T, P},
    "proyecto:editar": {T, P},
    "proyecto:enviar": {T, P},
    "proyecto:aprobar": {T},
    "proyecto:eliminar": {T},
    "machote:ver": {T, P},
    "machote:administrar": {T},
    "firmante:ver": {T, P},
    "firmante:administrar": {T},
    "juzgado:administrar": {T},
    "usuario:administrar": {T},
    "auditoria:ver": {T},
}


def puede(usuario: Usuario, accion: str, recurso: Any = None) -> bool:
    if not usuario.activo or usuario.rol not in MATRIZ.get(accion, set()):
        return False
    return recurso is None or getattr(recurso, "despacho_id", usuario.despacho_id) == usuario.despacho_id


def exigir(usuario: Usuario, accion: str, recurso: Any = None) -> None:
    if not puede(usuario, accion, recurso):
        raise HTTPException(status.HTTP_403_FORBIDDEN, {"codigo": "sin_permiso", "mensaje": "No tienes permiso."})
