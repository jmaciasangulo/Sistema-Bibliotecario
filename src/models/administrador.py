"""Archivo con el Modelo de Administrador"""

from dataclasses import dataclass

@dataclass
class Administrador:
    """Clase que representa el modelo de Administrador"""
    id_administrador: str
    nombre: str
    apellidos: str
    email: str
    hash_contrasena: str
    hash_pin: str
    imagen_perfil: bytes
    sesion_activa: bool = False
