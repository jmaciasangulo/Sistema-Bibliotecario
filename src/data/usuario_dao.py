"""Módulo que aloja la clase UsuarioDAO"""

import sqlite3
import types
from contextlib import closing

from core.decoradores import inmutable
from data.database import Database
from models.respuestas import (
    Estado200,
    Estado201,
    Estado204,
    Estado400,
    Estado404,
    Estado422,
    Estado500,
    Respuesta,
)
from models.usuario import Usuario


@inmutable("db")
class UsuarioDAO:
    """Clase UsuarioDAO, encargada de acceder a la base de datos (tabla Usuarios)"""

    def __init__(self, db: Database):
        self.db = db

    @property
    def campos_tabla(self) -> types.MappingProxyType:
        return self.db.CAMPOS_TABLA_USUARIOS

    @staticmethod
    def _fila_a_usuario(fila: sqlite3.Row) -> Usuario:
        """Método privado para instanciar objeto Usuario con registro SQL"""
        return Usuario(
            fila["id_usuario"],
            fila["nombre"],
            fila["apellidos"],
            fila["email"],
            fila["telefono"],
            fila["fecha_registro"],
            bool(fila["activo"]),
        )

    def _manejar_error_integridad(self, excepcion_sqlite: sqlite3.IntegrityError) -> Respuesta:
        """Método privado que maneja las excepciones de integridad al realizar una operación"""

        mensaje_error = str(excepcion_sqlite)

        match excepcion_sqlite.sqlite_errorcode:

            # case SQLITE_CONSTRAINT_UNIQUE | SQLITE_CONSTRAINT_PRIMARYKEY
            case 2067 | 1555:

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_USUARIOS}.{clave}" in mensaje_error:
                        mensaje = f"El dato {valor} proporcionado ya existe"
                        return Estado422(mensaje)

                return Estado422("ALGUN DATO PROPORCIONADO YA EXISTE")

            # case SQLITE_CONSTRAINT_NOTNULL:
            case 1299:

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_USUARIOS}.{clave}" in mensaje_error:
                        mensaje = f"No se ha proporcionado '{valor}'"
                        return Estado422(mensaje)

                return Estado422("NO SE HA PROPORCIONADO ALGUN DATO")

            # case SQLITE_CONSTRAINT_CHECK
            case 275:

                for clave, valor in self.campos_tabla.items():

                    if f"{clave}" in mensaje_error:
                        mensaje = f"Dato '{valor}' proporcionado invalido. Valor de dato invalido"
                        return Estado422(mensaje)

                mensaje = "ALGUN DATO PROPORCIONADO ES INVALIDO. Valor de dato invalido"
                return Estado422(mensaje)

            # case SQLITE_CONSTRAINT_DATATYPE
            case 3091:

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_USUARIOS}.{clave}" in mensaje_error:
                        mensaje = f"Dato '{valor}' proporcionado invalido. Tipo de dato invalido"
                        return Estado422(mensaje)

                mensaje = "ALGUN DATO PROPORCIONADO ES INVALIDO. Tipo de dato invalido"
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

    def crear_usuario(self, usuario: Usuario) -> Respuesta:
        """Método público. Registra a un nuevo usuario en la base de datos"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        INSERT INTO {self.db.TABLA_USUARIOS} (
                            id_usuario, nombre, apellidos, email,
                            telefono, fecha_registro, activo
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            usuario.id_usuario,
                            usuario.nombre,
                            usuario.apellidos,
                            usuario.email,
                            usuario.telefono,
                            usuario.fecha_registro,
                            usuario.activo,
                        ),
                    )

                    return Estado201()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_usuario_por_id(self, id_usuario: str) -> Respuesta:
        """Método público para obtener datos de usuario en objeto Usuario.
        Se busca por su ID."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                cursor.execute(
                    f"""
                    SELECT *
                    FROM {self.db.TABLA_USUARIOS}
                    WHERE id_usuario = ?
                    """,
                    (id_usuario,),
                )

                fila = cursor.fetchone()

                if fila is None:
                    return Estado404("No se encontró el usuario")
                else:
                    return Estado200(self._fila_a_usuario(fila))

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_usuario_por_email(self, email: str) -> Respuesta:
        """Método público para obtener datos de usuario en objeto Usuario.
        Se busca por su Email."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                cursor.execute(
                    f"""
                    SELECT *
                    FROM {self.db.TABLA_USUARIOS}
                    WHERE email = ?
                    """,
                    (email,),
                )

                fila = cursor.fetchone()

                if fila is None:
                    return Estado404("No se encontró el usuario")
                else:
                    return Estado200(self._fila_a_usuario(fila))

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_usuario_por_telefono(self, telefono: str) -> Respuesta:
        """Método público para obtener datos de usuario en objeto Usuario.
        Se busca por su Teléfono."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                cursor.execute(
                    f"""
                    SELECT *
                    FROM {self.db.TABLA_USUARIOS}
                    WHERE telefono = ?
                    """,
                    (telefono,),
                )

                fila = cursor.fetchone()

                if fila is None:
                    return Estado404("No se encontró el usuario")
                else:
                    return Estado200(self._fila_a_usuario(fila))

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_todos_los_usuarios(self, solo_activos: bool = False) -> Respuesta:
        """Método público para obtener todos los usuarios registrados (o solo los activos)"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                consulta = f"SELECT * FROM {self.db.TABLA_USUARIOS}"
                if solo_activos:
                    consulta += " WHERE activo = 1"

                cursor.execute(consulta)
                filas = cursor.fetchall()

                lista_usuarios = [self._fila_a_usuario(fila) for fila in filas]

                if not lista_usuarios:
                    mensaje = (
                        "No se encontraron usuarios activos"
                        if solo_activos
                        else "No se encontraron usuarios"
                    )
                    return Estado404(mensaje)
                else:
                    return Estado200(lista_usuarios)

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def actualizar_usuario(self, usuario: Usuario) -> Respuesta:
        """Método público para actualizar los datos editables de un usuario."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        UPDATE {self.db.TABLA_USUARIOS}
                        SET nombre = ?, apellidos = ?, email = ?, telefono = ?
                        WHERE id_usuario = ?
                        """,
                        (
                            usuario.nombre,
                            usuario.apellidos,
                            usuario.email,
                            usuario.telefono,
                            usuario.id_usuario,
                        ),
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de usuario")
                    else:
                        return Estado204()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def actualizar_estado_usuario(self, id_usuario: str, activo: bool) -> Respuesta:
        """Método público para activar o desactivar un usuario."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        UPDATE {self.db.TABLA_USUARIOS}
                        SET activo = ?
                        WHERE id_usuario = ?
                        """,
                        (int(activo), id_usuario),
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de usuario")
                    else:
                        return Estado204()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)
