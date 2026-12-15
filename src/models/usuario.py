"""Archivo con el Modelo de Usuario"""

from dataclasses import dataclass


@dataclass
class Usuario:
    """Clase que representa el modelo de Usuario"""
    id_usuario: str
    nombre: str
    apellidos: str
    email: str
    telefono: str
    fecha_registro: str
    activo: bool = True
