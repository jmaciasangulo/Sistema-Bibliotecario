"""Módulo que aloja la clase padre de respuestas"""

from abc import ABC, abstractmethod

class Respuesta(ABC):

    @property
    @abstractmethod
    def codigo_estado(self)-> int:
        pass

    @property
    @abstractmethod
    def exito_peticion(self) -> bool:
        pass

    @property
    @abstractmethod
    def mensaje(self) -> str:
        pass

if __name__ == '__main__':
    respuestas = Respuesta()