"""Paquete de estrategias de transición entre vistas."""

from src.views.transiciones.desplazamiento_arriba import (
    TransicionDesplazamientoArriba,
    ease_out,
    interpolar_color,
)
from src.views.transiciones.simple import TransicionSimple
from src.views.transiciones.transicion_vista import TransicionVista

__all__ = [
    "TransicionVista",
    "TransicionSimple",
    "TransicionDesplazamientoArriba",
    "ease_out",
    "interpolar_color",
]
