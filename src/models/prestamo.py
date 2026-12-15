"""Archivo con el Modelo de Préstamo"""

from dataclasses import dataclass


@dataclass
class Prestamo:
    """Clase que representa el modelo de Préstamo"""
    id_prestamo: str
    id_usuario: str
    id_material: str
    id_administrador: str
    fecha_prestamo: str
    fecha_limite: str
    fecha_devolucion: str | None = None
    estado: str = "activo"
