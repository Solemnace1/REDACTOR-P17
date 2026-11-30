"""Opciones de diseño del Word. Cada juez puede tener el suyo guardado; el acuerdo usa el del
juez que firma salvo que se elija otro. Copia en frontend/src/motor/diseno.ts."""

from pydantic import BaseModel, Field

FUENTES = ("Arial", "Times New Roman", "Calibri", "Book Antiqua", "Garamond", "Century Gothic")


class Margenes(BaseModel):
    sup: float = Field(3.0, ge=0.5, le=6)
    inf: float = Field(2.5, ge=0.5, le=6)
    izq: float = Field(3.0, ge=0.5, le=6)
    der: float = Field(3.0, ge=0.5, le=6)


class Diseno(BaseModel):
    fuente: str = "Arial"
    tamano: float = Field(12, ge=9, le=16)
    interlineado: float = Field(2.0, ge=1, le=3)
    alineacion: str = Field("justificado", pattern="^(justificado|izquierda)$")
    sangria: bool = True
    espacio_parrafos: float = Field(0, ge=0, le=24)
    papel: str = Field("carta", pattern="^(carta|oficio)$")
    margenes: Margenes = Margenes()
    encabezado_centrado: bool = True
    encabezado_subrayado: bool = True
    correos_color: str | None = Field("1F4E9E", pattern="^[0-9A-Fa-f]{6}$")
    membrete: str | None = Field(None, max_length=400)
    numerar_paginas: bool = True
    marca_borrador: bool = True  # "BORRADOR" al pie mientras no esté aprobado


PREDETERMINADOS = {
    "juzgado": Diseno(),
    "compacto": Diseno(interlineado=1.5, tamano=11, margenes=Margenes(sup=2.5, inf=2, izq=2.5, der=2.5)),
    "clasico": Diseno(
        fuente="Times New Roman", tamano=13, interlineado=1.5, encabezado_subrayado=False, correos_color=None
    ),
}
