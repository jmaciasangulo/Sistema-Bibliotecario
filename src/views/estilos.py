"""Constantes de estilos, colores, tipografías y rutas de recursos para las vistas."""

from pathlib import Path

# Rutas de imágenes
RUTA_IMAGENES = Path(__file__).resolve().parents[2] / "assets" / "images"
RUTA_WALLPAPER = RUTA_IMAGENES / "wallpaper_velo.jpg"
RUTA_ICONO_LIBRO = RUTA_IMAGENES / "icono_libro.png"
RUTA_INSTRUCCION = RUTA_IMAGENES / "instruccion_desbloqueo.png"
RUTA_AVATAR_DEFECTO = RUTA_IMAGENES / "default_avatar.png"

# Dimensiones base de la ventana principal
TITULO_APLICACION = "PyLibrary."
ANCHO_VENTANA_INICIAL = 1280
ALTO_VENTANA_INICIAL = 720
ANCHO_VENTANA_MINIMO = 1024
ALTO_VENTANA_MINIMO = 640

# Dimensiones base del diseño (MacBook Pro 16")
ANCHO_DISENO = 1728
ALTO_DISENO = 1117

# Paleta de colores
COLOR_FONDO = "#172D2B"
COLOR_TEXTO_CLARO = "#F4F6EB"
COLOR_TEXTO_OSCURO = "#233B38"
COLOR_TEXTO_SECUNDARIO = "#53665D"
COLOR_TARJETA = "#F4F6EB"
COLOR_BORDE_TARJETA = "#E2E8DF"
COLOR_BORDE_CAMPO = "#B9C6BA"
COLOR_BOTON_PRIMARIO = "#245B49"
COLOR_BOTON_PRIMARIO_HOVER = "#1C493B"
COLOR_BLANCO = "#FFFFFF"
COLOR_ERROR = "#B91C1C"
COLOR_ACENTO = "#D9E8BA"
COLOR_SELECCION_CUENTA = "#3A4D4A"
COLOR_BORDE_SELECTOR = "#40574F"

# Tipografías
FUENTE_NORMAL = "Segoe UI"
FUENTE_MEDIA = "Segoe UI Semibold"
FUENTE_NEGRITA = "Segoe UI Semibold"

# Dimensiones base de tarjetas y campos según el diseño en Figma
ANCHO_CONTENIDO_TARJETA = 382
RELLENO_TARJETA = 36
RADIO_TARJETA = 12
ALTO_CAMPO = 46
RADIO_CAMPO = 8
PADDING_X_CAMPO = 13
