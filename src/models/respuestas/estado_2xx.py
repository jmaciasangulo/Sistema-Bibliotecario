"""Modulo que aloja las dataclases de código de estado de respuesta. Estado 2xx"""

from dataclasses import dataclass
from typing import Any
from models.respuestas.respuestas_db import Respuesta

@dataclass(frozen=True)
class Estado200(Respuesta):
    """ODT de respuesta. Estado 200, petición procesada exitosamente, retornando resultado"""

    @property
    def codigo_estado(self) -> int:
        return 200

    @property
    def exito_peticion(self) -> bool:
        return True

    @property
    def mensaje(self) -> str:
        return "200 OK. Petición procesada exitosamente, retornando resultado"

    otd: Any


@dataclass(frozen=True)
class Estado201(Respuesta):
    """ODT de respuesta. Estado 201, Se registró un nuevo recurso con exito"""

    @property
    def codigo_estado(self) -> int:
        return 201

    @property
    def exito_peticion(self) -> bool:
        return True

    @property
    def mensaje(self) -> str:
        return "201 Created. Se registró un nuevo recurso con exito"


@dataclass(frozen=True)
class Estado204(Respuesta):
    """ODT de respuesta. Estado 204, Operacion realizada correctamente. Sin nada que retornar"""

    @property
    def codigo_estado(self) -> int:
        return 204

    @property
    def exito_peticion(self) -> bool:
        return True

    @property
    def mensaje(self) -> str:
        return "204 No Content. Operacion realizada correctamente. Sin nada que retornar"

