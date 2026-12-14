"""Utilidades puras de procesamiento de imágenes con Pillow y caché de avatares."""

from __future__ import annotations

from functools import lru_cache
import io
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps, UnidentifiedImageError

from src.views.estilos import RUTA_AVATAR_DEFECTO, RUTA_WALLPAPER

FACTOR_SUPERMUESTREO = 4
LADO_BASE_AVATAR = 112


@lru_cache(maxsize=8)
def cargar_imagen(ruta: Path, modo: str = "RGBA") -> Image.Image:
    """Carga y cachea una imagen desde disco en el modo indicado."""
    with Image.open(ruta) as img:
        return img.convert(modo)


def ajustar_fondo(ancho: int, alto: int) -> Image.Image:
    """Recorta y escala el wallpaper para cubrir `(ancho, alto)` sin deformarlo."""
    wallpaper = cargar_imagen(RUTA_WALLPAPER, "RGB")
    origen_w, origen_h = wallpaper.size
    escala = max(ancho / origen_w, alto / origen_h)
    nuevo = (max(ancho, round(origen_w * escala)), max(alto, round(origen_h * escala)))
    foto = wallpaper.resize(nuevo, Image.Resampling.BILINEAR)
    izq = (nuevo[0] - ancho) // 2
    sup = (nuevo[1] - alto) // 2
    return foto.crop((izq, sup, izq + ancho, sup + alto))


def renderizar_superficie(
    ancho: int,
    alto: int,
    radio: int,
    grosor_borde: int,
    relleno: str,
    borde: str,
) -> Image.Image:
    """Genera una superficie redondeada suavizada mediante supermuestreo."""
    factor = FACTOR_SUPERMUESTREO
    img = Image.new("RGBA", (ancho * factor, alto * factor), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle(
        (0, 0, ancho * factor - 1, alto * factor - 1),
        radius=radio * factor,
        fill=relleno,
        outline=borde,
        width=grosor_borde * factor,
    )
    return img.resize((ancho, alto), Image.Resampling.LANCZOS)


def recortar_avatar_circular(
    imagen: Image.Image,
    lado_base: int = LADO_BASE_AVATAR,
) -> Image.Image:
    """Recorta una imagen a formato circular supermuestreado."""
    lado = FACTOR_SUPERMUESTREO * lado_base
    recortada = ImageOps.fit(imagen, (lado, lado), Image.Resampling.LANCZOS)
    mascara = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(mascara).ellipse((0, 0, lado - 1, lado - 1), fill=255)
    recortada.putalpha(mascara)
    return recortada


@lru_cache(maxsize=1)
def obtener_avatar_defecto() -> Image.Image:
    """Retorna el avatar circular por defecto cacheado."""
    return recortar_avatar_circular(cargar_imagen(RUTA_AVATAR_DEFECTO, "RGBA"))


def decodificar_avatar(datos_imagen: bytes) -> Image.Image:
    """Decodifica bytes de imagen en un avatar circular, o retorna el de respaldo."""
    if not datos_imagen:
        return obtener_avatar_defecto()
    try:
        with Image.open(io.BytesIO(datos_imagen)) as img:
            return recortar_avatar_circular(img.convert("RGBA"))
    except (UnidentifiedImageError, OSError, ValueError):
        return obtener_avatar_defecto()


class RepositorioAvatares:
    """Caché de avatares circulares decodificados y adaptados a `CTkImage`."""

    def __init__(self) -> None:
        self._imagenes_base: dict[str | int, Image.Image] = {}
        self._imagenes_ctk: dict[tuple[str | int, int], ctk.CTkImage] = {}

    def obtener(
        self,
        clave: str | int,
        datos_imagen: bytes,
        tamano: int,
    ) -> ctk.CTkImage:
        """Retorna un `CTkImage` cacheado para `clave` y `tamano` en píxeles."""
        clave_ctk = (clave, tamano)
        if clave_ctk not in self._imagenes_ctk:
            if clave not in self._imagenes_base:
                self._imagenes_base[clave] = decodificar_avatar(datos_imagen)
            img = self._imagenes_base[clave]
            self._imagenes_ctk[clave_ctk] = ctk.CTkImage(
                light_image=img,
                dark_image=img,
                size=(tamano, tamano),
            )
        return self._imagenes_ctk[clave_ctk]
