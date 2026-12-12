"""Módulo que aloja la clase AdministradorDAO"""

import sqlite3
import types

from data.database import Database
from models.administrador import Administrador
from core.decoradores import inmutable
from contextlib import closing
from models.respuestas import Respuesta, Estado500, Estado422, Estado404, Estado400, Estado204, Estado201, Estado200

@inmutable("db")
class AdministradorDAO:
    """Clase AdministradorDAO, encargada de acceder a la base de datos (tabla Administradores)"""

    def __init__(self, db: Database):
        self.db = db

    @property
    def campos_tabla(self)-> types.MappingProxyType:
        return self.db.CAMPOS_TABLA_ADMINISTRADORES

    @staticmethod
    def _fila_a_administrador(fila: sqlite3.Row) -> Administrador:
        """Método privado para instanciar objeto Administrador con registro SQL"""
        return Administrador(
            fila["id_administrador"], fila["nombre"], fila["apellidos"],
            fila["email"], fila["hash_contrasena"], fila["hash_pin"],
            fila["imagen_perfil"], bool(fila["sesion_activa"])
            )

    def _manejar_error_integridad(self, excepcion_sqlite: sqlite3.IntegrityError) -> Respuesta:
        """Método privado que maneja las excepciones al realizar una operacion"""

        mensaje_error = str(excepcion_sqlite)

        match excepcion_sqlite.sqlite_errorcode:

            #case SQLITE_CONSTRAINT_UNIQUE | SQLITE_CONSTRAINT_PRIMARYKEY
            case 2067 | 1555 :

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_ADMINISTRADORES}.{clave}" in mensaje_error:
                        mensaje = f"El dato {valor} proporcionado ya existe"
                        return Estado422(mensaje)

                return Estado422("ALGUN DATO PROPORCIONADO YA EXISTE")

            #case SQLITE_CONSTRAINT_NOTNULL:
            case 1299:

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_ADMINISTRADORES}.{clave}" in mensaje_error:
                        mensaje = f"No se ha proporcionado '{valor}'"
                        return Estado422(mensaje)

                return Estado422("NO SE HA PROPORCIONADO ALGUN DATO")

            #case "SQLITE_CONSTRAINT_CHECK"
            case 275:

                for clave, valor in self.campos_tabla.items():

                    if f"{clave}" in mensaje_error:

                        mensaje = f"Dato '{valor}' proporcionado invalido. Valor de dato invalido"

                        return Estado422(mensaje)

                mensaje = f"ALGUN DATO PROPORCIONADO ES INVALIDO. Valor de dato invalido"

                return Estado422(mensaje)

            #case SQLITE_CONSTRAINT_DATATYPE
            case 3091:

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_ADMINISTRADORES}.{clave}" in mensaje_error:

                        mensaje = f"Dato '{valor}' proporcionado invalido. Tipo de dato invalido"

                        return Estado422(mensaje)

                mensaje = f"ALGUN DATO PROPORCIONADO ES INVALIDO. Tipo de dato invalido"

                return Estado422(mensaje)

            case _:
                return Estado422("ALGUN ERROR DE INTEGRIDAD DE DATOS")

    def _manejar_error_sqlite(self, excepcion: sqlite3.Error) -> Respuesta:
        """Método privado para retornar una respuesta con base a un error de SQLite"""

        match excepcion:

            case sqlite3.IntegrityError() as error:
                return self._manejar_error_integridad(error)

            case sqlite3.OperationalError() as error:
                if error.sqlite_errorcode == 1:
                    return Estado400()
                else:
                    return Estado500()

            case sqlite3.ProgrammingError():
                return Estado400()

            case _:
                return Estado500()

    def crear_admin(self, admin: Administrador) -> Respuesta:
        """Método público. Registra a un nuevo administrador en la base de datos"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        INSERT INTO {self.db.TABLA_ADMINISTRADORES} (
                            id_administrador, nombre ,apellidos, email,
                            hash_contrasena, hash_pin, imagen_perfil,
                            sesion_activa
                            )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                        admin.id_administrador, admin.nombre,
                        admin.apellidos, admin.email, admin.hash_contrasena,
                        admin.hash_pin, admin.imagen_perfil, admin.sesion_activa
                        )
                    )

                    return Estado201()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_admin_por_id(self, id_administrador: str) -> Respuesta:
        """Método público para obtener datos de administrador en objeto Administrador.
        Se busca por su ID."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                cursor.execute(
                    f"""
                    SELECT *
                    FROM {self.db.TABLA_ADMINISTRADORES}
                    WHERE id_administrador = ?
                    """,

                    (id_administrador, )
                )

                fila = cursor.fetchone()

                if fila is None:
                    return Estado404("No se encontró el administrador")
                else:
                    return Estado200(self._fila_a_administrador(fila))

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_admin_por_email(self, email: str) -> Respuesta:
        """Método público para obtener datos de administrador en objeto Administrador.
        Se busca por su Email."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                cursor.execute(
                    f"""
                    SELECT *
                    FROM {self.db.TABLA_ADMINISTRADORES}
                    WHERE email = ?
                    """,

                    (email, )
                )

                fila = cursor.fetchone()

                if fila is None:
                    return Estado404("No se encontró el administrador")
                else:
                    return Estado200(self._fila_a_administrador(fila))

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_sesiones_activas(self)-> Respuesta:
        """Método público para obtener los datos de todos los administradores con la sesión abierta en el programa"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                cursor.execute(
                    f"""
                    SELECT *
                    FROM {self.db.TABLA_ADMINISTRADORES}
                    WHERE sesion_activa = 1
                    """
                )

                filas = cursor.fetchall()

                lista_administradores = [self._fila_a_administrador(fila) for fila in filas]

                if not lista_administradores:
                    return Estado404("No se encontraron sesiones activas")
                else:
                    return Estado200(lista_administradores)

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def actualizar_email_admin(self, id_administrador: str, email: str) -> Respuesta:
        """Método público para cambiar el Email de un administrador."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        UPDATE {self.db.TABLA_ADMINISTRADORES}
                        SET email = ?
                        WHERE id_administrador = ?
                        """,
                        (email, id_administrador)
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de administrador")
                    else:
                        return Estado204()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def actualizar_img_admin(self, id_administrador: str, img_perf: bytes) -> Respuesta:
        """Método público para cambiar la imagen de perfil de un administrador"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        UPDATE {self.db.TABLA_ADMINISTRADORES}
                        SET imagen_perfil = ?
                        WHERE id_administrador = ?
                        """,
                        (img_perf, id_administrador)
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de administrador")
                    else:
                        return Estado204()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def actualizar_ses_admin(self, id_administrador: str, acti_sesion: bool) -> Respuesta:
        """Método público para ABRIR/CERRAR la sesión de un administrador."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        UPDATE {self.db.TABLA_ADMINISTRADORES}
                        SET sesion_activa = ?
                        WHERE id_administrador = ?
                        """,
                        (int(acti_sesion), id_administrador)
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de administrador")
                    else:
                        return Estado204()
        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)
