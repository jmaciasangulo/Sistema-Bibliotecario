"""Módulo que aloja las dataclasses de código de estado de respuesta. Estado 5xx"""

from dataclasses import dataclass
from models.respuestas.respuestas_db import Respuesta

@dataclass(frozen=True)
class Estado500(Respuesta):
    """ODT de respuesta. Estado 5xx. Error género de base de datos"""

    @property
    def codigo_estado(self)-> int:
        return 500

    @property
    def exito_peticion(self) -> bool:
        return False

    @property
    def mensaje(self) -> str:
        return "500 Internal Server Error"

    @property
    def error(self) -> str:
        return "Server"