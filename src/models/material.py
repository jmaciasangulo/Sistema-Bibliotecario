"""Archivo con el Modelo de Material"""

from dataclasses import dataclass


@dataclass
class Material:
    """Clase que representa el modelo de Material"""
    id_material: str
    titulo: str
    autor: str
    tipo: str
    cantidad_total: int
    cantidad_disponible: int
