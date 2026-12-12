"""Módulo que aloja la clase AdministradorService"""

from pathlib import Path
import re
import secrets

import bcrypt

from core.decoradores import inmutable
from data.administrador_dao import AdministradorDAO
from models.administrador import Administrador
from models.respuestas import (
    Estado200,
    Estado204,
    Estado401,
    Estado404,
    Estado422,
    Estado500,
    Respuesta,
)

DEFAULT_IMAGEN_PERFIL_PATH: Path = (
    Path(__file__).resolve().parents[2] / "assets" / "images" / "default_avatar.jpg"
)
PATRON_EMAIL: str = (
    r"[A-Za-z0-9_%+-]+(?:\.[A-Za-z0-9_%+-]+)*"
    r"@(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}"
)
PATRON_PIN: str = r"^\d{4}$"
MAX_INTENTOS_GENERACION_ID: int = 10
LONGITUD_MINIMA_CONTRASENA: int = 8
EXTENSIONES_IMAGEN_VALIDAS: frozenset[str] = frozenset(
    {".png", ".jpg", ".jpeg", ".webp"}
)


@inmutable("administrador_dao", "ruta_imagen_perfil")
class AdministradorService:
    """Clase AdministradorService, encargada de la lógica de negocio de los administradores"""

    def __init__(
        self,
        administrador_dao: AdministradorDAO,
        ruta_imagen_perfil: Path | str | None = None,
    ) -> None:
        """Inicializa el servicio de administradores con sus dependencias"""
        self.administrador_dao = administrador_dao
        self.ruta_imagen_perfil = (
            DEFAULT_IMAGEN_PERFIL_PATH
            if ruta_imagen_perfil is None
            else Path(ruta_imagen_perfil)
        )

    @staticmethod
    def _es_email_valido(email: str) -> bool:
        """Valida si el correo electrónico cumple con un formato válido"""
        return bool(re.fullmatch(PATRON_EMAIL, email))

    @staticmethod
    def _es_pin_valido(pin: str) -> bool:
        """Valida si el PIN contiene exactamente 4 dígitos numéricos"""
        return bool(re.fullmatch(PATRON_PIN, pin, re.ASCII))

    @staticmethod
    def _hashear_secreto(texto_plano: str) -> str:
        """Genera un hash bcrypt en formato str a partir de un texto plano"""
        return bcrypt.hashpw(
            texto_plano.encode("utf-8"),
            bcrypt.gensalt(),
        ).decode("utf-8")

    @staticmethod
    def _verificar_llave(texto_plano: str, hash_guardado: str) -> bool:
        """Verifica si un texto plano coincide con un hash bcrypt almacenado"""
        try:
            return bcrypt.checkpw(
                texto_plano.encode("utf-8"),
                hash_guardado.encode("utf-8"),
            )
        except ValueError:
            return False

    def _generar_id_unico(self, nombre: str, apellidos: str) -> str:
        """Genera un ID único con formato AD_INICIALES_XXXX verificando en la BD"""
        iniciales = "".join(
            palabra[0].upper()
            for palabra in f"{nombre} {apellidos}".split()
        )
        if not iniciales:
            raise ValueError(
                "Se requiere al menos un nombre o apellido válido para generar el ID"
            )

        for _ in range(MAX_INTENTOS_GENERACION_ID):
            numero = f"{secrets.randbelow(10000):04d}"
            id_candidato = f"AD_{iniciales}_{numero}"
            respuesta = self.administrador_dao.obtener_admin_por_id(id_candidato)
            if isinstance(respuesta, Estado404):
                return id_candidato

        raise RuntimeError(
            "No se pudo generar un ID único de administrador tras varios intentos"
        )

    def _cargar_avatar_por_defecto(self) -> bytes:
        """Lee y retorna los bytes de la imagen de perfil por defecto"""
        return self.ruta_imagen_perfil.read_bytes()

    def registrar_administrador(
        self,
        nombre: str,
        apellidos: str,
        email: str,
        contrasena: str,
        confirmar_contrasena: str,
        pin: str,
    ) -> Respuesta:
        """Valida los datos y registra un nuevo administrador en la base de datos"""
        nombre_limpio = nombre.strip()
        apellidos_limpios = apellidos.strip()
        email_limpio = email.strip().lower()

        if not nombre_limpio:
            return Estado422("El nombre no puede estar vacío")
        if not apellidos_limpios:
            return Estado422("Los apellidos no pueden estar vacíos")
        if not email_limpio:
            return Estado422("El correo electrónico no puede estar vacío")
        if not contrasena or not contrasena.strip():
            return Estado422("La contraseña no puede estar vacía")
        if not confirmar_contrasena or not confirmar_contrasena.strip():
            return Estado422("La confirmación de contraseña no puede estar vacía")
        if not pin or not pin.strip():
            return Estado422("El PIN no puede estar vacío")

        if not self._es_email_valido(email_limpio):
            return Estado422("El formato del correo electrónico no es válido")

        if len(contrasena) < LONGITUD_MINIMA_CONTRASENA:
            return Estado422(
                f"La contraseña debe tener al menos {LONGITUD_MINIMA_CONTRASENA} caracteres"
            )
        if contrasena != confirmar_contrasena:
            return Estado422("Las contraseñas no coinciden")

        if not self._es_pin_valido(pin):
            return Estado422("El PIN debe contener exactamente 4 dígitos numéricos")

        respuesta_email = self.administrador_dao.obtener_admin_por_email(email_limpio)
        if isinstance(respuesta_email, Estado200):
            return Estado422("El correo electrónico ya está registrado")
        if isinstance(respuesta_email, Respuesta) and not isinstance(
            respuesta_email, Estado404
        ):
            return respuesta_email

        try:
            id_administrador = self._generar_id_unico(nombre_limpio, apellidos_limpios)
            imagen_perfil = self._cargar_avatar_por_defecto()
        except (OSError, RuntimeError):
            return Estado500()

        hash_contrasena = self._hashear_secreto(contrasena)
        hash_pin = self._hashear_secreto(pin)

        nuevo_administrador = Administrador(
            id_administrador=id_administrador,
            nombre=nombre_limpio,
            apellidos=apellidos_limpios,
            email=email_limpio,
            hash_contrasena=hash_contrasena,
            hash_pin=hash_pin,
            imagen_perfil=imagen_perfil,
            sesion_activa=True,
        )

        return self.administrador_dao.crear_admin(nuevo_administrador)

    def iniciar_sesion_correo(self, email: str, contrasena: str) -> Respuesta:
        """Autentica un administrador con correo y contraseña y activa su sesión"""
        email_limpio = email.strip().lower()

        if not email_limpio:
            return Estado422("El correo electrónico no puede estar vacío")
        if not contrasena or not contrasena.strip():
            return Estado422("La contraseña no puede estar vacía")

        respuesta_busqueda = self.administrador_dao.obtener_admin_por_email(email_limpio)
        if isinstance(respuesta_busqueda, Estado404):
            return Estado401("Correo o contraseña incorrectos")
        if not isinstance(respuesta_busqueda, Estado200):
            return respuesta_busqueda

        admin: Administrador = respuesta_busqueda.otd
        if not self._verificar_llave(contrasena, admin.hash_contrasena):
            return Estado401("Correo o contraseña incorrectos")

        respuesta_sesion = self.administrador_dao.actualizar_ses_admin(
            admin.id_administrador, True
        )
        if not isinstance(respuesta_sesion, Estado204):
            return respuesta_sesion

        return self.administrador_dao.obtener_admin_por_id(admin.id_administrador)

    def desbloquear_con_pin(self, id_administrador: str, pin: str) -> Respuesta:
        """Valida el PIN de un administrador para desbloquear su sesión"""
        id_limpio = id_administrador.strip()

        if not id_limpio:
            return Estado422("El ID de administrador no puede estar vacío")
        if not self._es_pin_valido(pin):
            return Estado422("El PIN debe contener exactamente 4 dígitos numéricos")

        respuesta_busqueda = self.administrador_dao.obtener_admin_por_id(id_limpio)
        if not isinstance(respuesta_busqueda, Estado200):
            return respuesta_busqueda

        admin: Administrador = respuesta_busqueda.otd
        if not self._verificar_llave(pin, admin.hash_pin):
            return Estado401("PIN incorrecto")

        return Estado200(admin)

    def obtener_sesiones_activadas(self) -> Respuesta:
        """Obtiene los administradores con sesión activa"""
        return self.administrador_dao.obtener_sesiones_activas()

    def cerrar_sesion(self, id_administrador: str) -> Respuesta:
        """Cierra la sesión de un administrador"""
        id_limpio = id_administrador.strip()

        if not id_limpio:
            return Estado422("El ID de administrador no puede estar vacío")

        return self.administrador_dao.actualizar_ses_admin(id_limpio, False)

    def actualizar_email(self, id_administrador: str, nuevo_email: str) -> Respuesta:
        """Actualiza el correo electrónico de un administrador"""
        id_limpio = id_administrador.strip()
        email_limpio = nuevo_email.strip().lower()

        if not id_limpio:
            return Estado422("El ID de administrador no puede estar vacío")
        if not self._es_email_valido(email_limpio):
            return Estado422("El formato del correo electrónico no es válido")

        return self.administrador_dao.actualizar_email_admin(id_limpio, email_limpio)

    def actualizar_imagen_perfil(
        self, id_administrador: str, ruta_imagen: Path | str
    ) -> Respuesta:
        """Valida y actualiza la imagen de perfil de un administrador"""
        id_limpio = id_administrador.strip()

        if not id_limpio:
            return Estado422("El ID de administrador no puede estar vacío")

        if isinstance(ruta_imagen, str) and not ruta_imagen.strip():
            return Estado422("La ruta de la imagen no puede estar vacía")

        ruta = Path(ruta_imagen)

        try:
            if not ruta.is_file():
                return Estado422("El archivo de imagen especificado no existe")

            if ruta.suffix.lower() not in EXTENSIONES_IMAGEN_VALIDAS:
                return Estado422(
                    "Formato de imagen no válido. Use .png, .jpg, .jpeg o .webp"
                )

            bytes_imagen = ruta.read_bytes()
        except OSError:
            return Estado500()

        if not bytes_imagen:
            return Estado422("El archivo de imagen está vacío")

        return self.administrador_dao.actualizar_img_admin(id_limpio, bytes_imagen)
