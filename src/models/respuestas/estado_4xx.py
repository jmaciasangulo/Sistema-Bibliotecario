"""Modulo que aloja las dataclases de código de estado de respuesta. Estado 4xx"""

from dataclasses import dataclass
from models.respuestas.respuestas_db import Respuesta


@dataclass(frozen=True)
class Estado400(Respuesta):
    """ODT de respuesta. Estado 400. Petición mal formada"""

    @property
    def codigo_estado(self)-> int:
        return 400

    @property
    def exito_peticion(self)-> bool:
        return False

    @property
    def mensaje(self)-> str:
        return "400 Bad Request. Peticion mal formada"

    @property
    def error(self)-> str:
        return "Client"


@dataclass(frozen=True)
class Estado401(Respuesta):
    """ODT de respuesta. Estado 401. No autorizado, credenciales inválidas o faltantes"""

    @property
    def codigo_estado(self) -> int:
        return 401

    @property
    def exito_peticion(self) -> bool:
        return False

    @property
    def mensaje(self) -> str:
        return "401 Unauthorized. No autorizado, credenciales inválidas o faltantes"

    @property
    def error(self) -> str:
        return "Client"

    detalle: str


@dataclass(frozen=True)
class Estado404(Respuesta):
    """ODT de respuesta. Estado 404. No se encontró el recurso"""

    @property
    def codigo_estado(self)-> int:
        return 404

    @property
    def exito_peticion(self)-> bool:
        return False

    @property
    def mensaje(self)-> str:
        return "404 Not Found. No se encontró el recurso"

    @property
    def error(self)-> str:
        return "Client"

    detalle: str


@dataclass(frozen=True)
class Estado422(Respuesta):
    """ODT de respuesta. Estado 422. El formato de la petición es válido pero no cumplen con las reglas"""

    @property
    def codigo_estado(self)-> int:
        return 422

    @property
    def exito_peticion(self)-> bool:
        return False

    @property
    def mensaje(self)-> str:
        return "422 Unprocessable Entity. El formato de la petición es válido pero no cumplen con las reglas"

    @property
    def error(self)-> str:
        return "Client"

    detalle: str
