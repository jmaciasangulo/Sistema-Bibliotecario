"""Módulo que aloja la clase UsuarioService"""

from datetime import date
import re
import secrets

from core.decoradores import inmutable
from data.usuario_dao import UsuarioDAO
from models.respuestas import (
    Estado200,
    Estado404,
    Estado422,
    Estado500,
    Respuesta,
)
from models.usuario import Usuario

PATRON_EMAIL: str = (
    r"[A-Za-z0-9_%+-]+(?:\.[A-Za-z0-9_%+-]+)*"
    r"@(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}"
)
PATRON_TELEFONO: str = r"^\d{10}$"
MAX_INTENTOS_GENERACION_ID: int = 10


@inmutable("usuario_dao")
class UsuarioService:
    """Clase UsuarioService, encargada de la lógica de negocio de los usuarios"""

    def __init__(self, usuario_dao: UsuarioDAO) -> None:
        """Inicializa el servicio de usuarios con sus dependencias"""
        self.usuario_dao = usuario_dao

    @staticmethod
    def _es_email_valido(email: str) -> bool:
        """Valida si el correo electrónico cumple con un formato válido"""
        return bool(re.fullmatch(PATRON_EMAIL, email))

    @staticmethod
    def _normalizar_telefono(telefono: str) -> str:
        """Elimina espacios y guiones del número telefónico"""
        return re.sub(r"[\s-]+", "", telefono)

    @staticmethod
    def _es_telefono_valido(telefono: str) -> bool:
        """Valida si el teléfono contiene exactamente 10 dígitos numéricos"""
        return bool(re.fullmatch(PATRON_TELEFONO, telefono, re.ASCII))

    def _generar_id_unico(self, nombre: str, apellidos: str) -> str:
        """Genera un ID único con formato US_INICIALES_XXXX verificando en la BD"""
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
            id_candidato = f"US_{iniciales}_{numero}"
            respuesta = self.usuario_dao.obtener_usuario_por_id(id_candidato)
            if isinstance(respuesta, Estado404):
                return id_candidato

        raise RuntimeError(
            "No se pudo generar un ID único de usuario tras varios intentos"
        )

    def registrar_usuario(
        self,
        nombre: str,
        apellidos: str,
        email: str,
        telefono: str,
    ) -> Respuesta:
        """Valida los datos y registra un nuevo usuario en la base de datos"""
        nombre_limpio = nombre.strip()
        apellidos_limpios = apellidos.strip()
        email_limpio = email.strip().lower()
        telefono_limpio = self._normalizar_telefono(telefono)

        if not nombre_limpio:
            return Estado422("El nombre no puede estar vacío")
        if not apellidos_limpios:
            return Estado422("Los apellidos no pueden estar vacíos")
        if not email_limpio:
            return Estado422("El correo electrónico no puede estar vacío")
        if not telefono_limpio:
            return Estado422("El teléfono no puede estar vacío")

        if not self._es_email_valido(email_limpio):
            return Estado422("El formato del correo electrónico no es válido")
        if not self._es_telefono_valido(telefono_limpio):
            return Estado422("El teléfono debe contener exactamente 10 dígitos numéricos")

        respuesta_email = self.usuario_dao.obtener_usuario_por_email(email_limpio)
        if isinstance(respuesta_email, Estado200):
            return Estado422("El correo electrónico ya está registrado")
        if isinstance(respuesta_email, Respuesta) and not isinstance(
            respuesta_email, Estado404
        ):
            return respuesta_email

        respuesta_telefono = self.usuario_dao.obtener_usuario_por_telefono(
            telefono_limpio
        )
        if isinstance(respuesta_telefono, Estado200):
            return Estado422("El teléfono ya está registrado")
        if isinstance(respuesta_telefono, Respuesta) and not isinstance(
            respuesta_telefono, Estado404
        ):
            return respuesta_telefono

        try:
            id_usuario = self._generar_id_unico(nombre_limpio, apellidos_limpios)
        except RuntimeError:
            return Estado500()

        nuevo_usuario = Usuario(
            id_usuario=id_usuario,
            nombre=nombre_limpio,
            apellidos=apellidos_limpios,
            email=email_limpio,
            telefono=telefono_limpio,
            fecha_registro=date.today().isoformat(),
            activo=True,
        )

        return self.usuario_dao.crear_usuario(nuevo_usuario)

    def obtener_usuario_por_id(self, id_usuario: str) -> Respuesta:
        """Obtiene un usuario buscando por su ID"""
        id_limpio = id_usuario.strip()

        if not id_limpio:
            return Estado422("El ID de usuario no puede estar vacío")

        return self.usuario_dao.obtener_usuario_por_id(id_limpio)

    def obtener_usuario_por_email(self, email: str) -> Respuesta:
        """Obtiene un usuario buscando por su correo electrónico"""
        email_limpio = email.strip().lower()

        if not email_limpio:
            return Estado422("El correo electrónico no puede estar vacío")
        if not self._es_email_valido(email_limpio):
            return Estado422("El formato del correo electrónico no es válido")

        return self.usuario_dao.obtener_usuario_por_email(email_limpio)

    def obtener_usuario_por_telefono(self, telefono: str) -> Respuesta:
        """Obtiene un usuario buscando por su número telefónico"""
        telefono_limpio = self._normalizar_telefono(telefono)

        if not telefono_limpio:
            return Estado422("El teléfono no puede estar vacío")
        if not self._es_telefono_valido(telefono_limpio):
            return Estado422("El teléfono debe contener exactamente 10 dígitos numéricos")

        return self.usuario_dao.obtener_usuario_por_telefono(telefono_limpio)

    def obtener_usuarios(self, solo_activos: bool = False) -> Respuesta:
        """Obtiene todos los usuarios registrados o solo los activos"""
        return self.usuario_dao.obtener_todos_los_usuarios(solo_activos=solo_activos)

    def actualizar_usuario(
        self,
        id_usuario: str,
        nombre: str,
        apellidos: str,
        email: str,
        telefono: str,
    ) -> Respuesta:
        """Valida los datos y actualiza la información de un usuario existente"""
        id_limpio = id_usuario.strip()
        nombre_limpio = nombre.strip()
        apellidos_limpios = apellidos.strip()
        email_limpio = email.strip().lower()
        telefono_limpio = self._normalizar_telefono(telefono)

        if not id_limpio:
            return Estado422("El ID de usuario no puede estar vacío")
        if not nombre_limpio:
            return Estado422("El nombre no puede estar vacío")
        if not apellidos_limpios:
            return Estado422("Los apellidos no pueden estar vacíos")
        if not email_limpio:
            return Estado422("El correo electrónico no puede estar vacío")
        if not telefono_limpio:
            return Estado422("El teléfono no puede estar vacío")

        if not self._es_email_valido(email_limpio):
            return Estado422("El formato del correo electrónico no es válido")
        if not self._es_telefono_valido(telefono_limpio):
            return Estado422("El teléfono debe contener exactamente 10 dígitos numéricos")

        respuesta_existente = self.usuario_dao.obtener_usuario_por_id(id_limpio)
        if not isinstance(respuesta_existente, Estado200):
            return respuesta_existente

        usuario_actual: Usuario = respuesta_existente.otd

        if email_limpio != usuario_actual.email:
            respuesta_email = self.usuario_dao.obtener_usuario_por_email(email_limpio)
            if isinstance(respuesta_email, Estado200):
                return Estado422("El correo electrónico ya está registrado")
            if isinstance(respuesta_email, Respuesta) and not isinstance(
                respuesta_email, Estado404
            ):
                return respuesta_email

        if telefono_limpio != usuario_actual.telefono:
            respuesta_telefono = self.usuario_dao.obtener_usuario_por_telefono(
                telefono_limpio
            )
            if isinstance(respuesta_telefono, Estado200):
                return Estado422("El teléfono ya está registrado")
            if isinstance(respuesta_telefono, Respuesta) and not isinstance(
                respuesta_telefono, Estado404
            ):
                return respuesta_telefono

        usuario_actualizado = Usuario(
            id_usuario=id_limpio,
            nombre=nombre_limpio,
            apellidos=apellidos_limpios,
            email=email_limpio,
            telefono=telefono_limpio,
            fecha_registro=usuario_actual.fecha_registro,
            activo=usuario_actual.activo,
        )

        return self.usuario_dao.actualizar_usuario(usuario_actualizado)

    def activar_usuario(self, id_usuario: str) -> Respuesta:
        """Activa la cuenta de un usuario"""
        id_limpio = id_usuario.strip()

        if not id_limpio:
            return Estado422("El ID de usuario no puede estar vacío")

        return self.usuario_dao.actualizar_estado_usuario(id_limpio, True)

    def desactivar_usuario(self, id_usuario: str) -> Respuesta:
        """Desactiva la cuenta de un usuario"""
        id_limpio = id_usuario.strip()

        if not id_limpio:
            return Estado422("El ID de usuario no puede estar vacío")

        return self.usuario_dao.actualizar_estado_usuario(id_limpio, False)
