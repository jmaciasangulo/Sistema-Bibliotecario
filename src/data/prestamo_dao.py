"""Módulo que aloja la clase PrestamoDAO"""

import sqlite3
import types
from contextlib import closing

from core.decoradores import inmutable
from data.database import Database
from models.prestamo import Prestamo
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


@inmutable("db")
class PrestamoDAO:
    """Clase PrestamoDAO, encargada de acceder a la base de datos (tabla Préstamos)"""

    def __init__(self, db: Database):
        self.db = db

    @property
    def campos_tabla(self) -> types.MappingProxyType:
        return self.db.CAMPOS_TABLA_PRESTAMOS

    @staticmethod
    def _fila_a_prestamo(fila: sqlite3.Row) -> Prestamo:
        """Método privado para instanciar objeto Prestamo con registro SQL"""
        return Prestamo(
            fila["id_prestamo"],
            fila["id_usuario"],
            fila["id_material"],
            fila["id_administrador"],
            fila["fecha_prestamo"],
            fila["fecha_limite"],
            fila["fecha_devolucion"],
            fila["estado"],
        )

    def _manejar_error_integridad(self, excepcion_sqlite: sqlite3.IntegrityError) -> Respuesta:
        """Método privado que maneja las excepciones de integridad al realizar una operación"""

        mensaje_error = str(excepcion_sqlite)

        match excepcion_sqlite.sqlite_errorcode:

            # case SQLITE_CONSTRAINT_UNIQUE | SQLITE_CONSTRAINT_PRIMARYKEY
            case 2067 | 1555:

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_PRESTAMOS}.{clave}" in mensaje_error:
                        mensaje = f"El dato {valor} proporcionado ya existe"
                        return Estado422(mensaje)

                return Estado422("ALGUN DATO PROPORCIONADO YA EXISTE")

            # case SQLITE_CONSTRAINT_NOTNULL:
            case 1299:

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_PRESTAMOS}.{clave}" in mensaje_error:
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

                    if f"{self.db.TABLA_PRESTAMOS}.{clave}" in mensaje_error:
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

    def crear_prestamo(self, prestamo: Prestamo) -> Respuesta:
        """Método público. Registra un nuevo préstamo en la base de datos"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        INSERT INTO {self.db.TABLA_PRESTAMOS} (
                            id_prestamo, id_usuario, id_material, id_administrador,
                            fecha_prestamo, fecha_limite, fecha_devolucion, estado
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            prestamo.id_prestamo,
                            prestamo.id_usuario,
                            prestamo.id_material,
                            prestamo.id_administrador,
                            prestamo.fecha_prestamo,
                            prestamo.fecha_limite,
                            prestamo.fecha_devolucion,
                            prestamo.estado,
                        ),
                    )

                    return Estado201()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_prestamo_por_id(self, id_prestamo: str) -> Respuesta:
        """Método público para obtener datos de préstamo en objeto Prestamo.
        Se busca por su ID."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                cursor.execute(
                    f"""
                    SELECT *
                    FROM {self.db.TABLA_PRESTAMOS}
                    WHERE id_prestamo = ?
                    """,
                    (id_prestamo,),
                )

                fila = cursor.fetchone()

                if fila is None:
                    return Estado404("No se encontró el préstamo")
                else:
                    return Estado200(self._fila_a_prestamo(fila))

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_todos_los_prestamos(self, estado: str | None = None) -> Respuesta:
        """Método público para obtener todos los préstamos registrados (o filtrados por estado)"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                if estado is None:
                    cursor.execute(f"SELECT * FROM {self.db.TABLA_PRESTAMOS}")
                else:
                    cursor.execute(
                        f"""
                        SELECT *
                        FROM {self.db.TABLA_PRESTAMOS}
                        WHERE estado = ?
                        """,
                        (estado,),
                    )

                filas = cursor.fetchall()
                lista_prestamos = [self._fila_a_prestamo(fila) for fila in filas]

                if not lista_prestamos:
                    mensaje = (
                        f"No se encontraron préstamos con estado '{estado}'"
                        if estado is not None
                        else "No se encontraron préstamos"
                    )
                    return Estado404(mensaje)
                else:
                    return Estado200(lista_prestamos)

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_prestamos_por_usuario(
        self, id_usuario: str, solo_activos: bool = False
    ) -> Respuesta:
        """Método público para obtener los préstamos de un usuario"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                consulta = f"""
                    SELECT *
                    FROM {self.db.TABLA_PRESTAMOS}
                    WHERE id_usuario = ?
                """
                if solo_activos:
                    consulta += " AND estado = 'activo'"

                cursor.execute(consulta, (id_usuario,))
                filas = cursor.fetchall()
                lista_prestamos = [self._fila_a_prestamo(fila) for fila in filas]

                if not lista_prestamos:
                    mensaje = (
                        "No se encontraron préstamos activos para el usuario"
                        if solo_activos
                        else "No se encontraron préstamos para el usuario"
                    )
                    return Estado404(mensaje)
                else:
                    return Estado200(lista_prestamos)

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_prestamos_por_material(
        self, id_material: str, solo_activos: bool = False
    ) -> Respuesta:
        """Método público para obtener los préstamos de un material"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                consulta = f"""
                    SELECT *
                    FROM {self.db.TABLA_PRESTAMOS}
                    WHERE id_material = ?
                """
                if solo_activos:
                    consulta += " AND estado = 'activo'"

                cursor.execute(consulta, (id_material,))
                filas = cursor.fetchall()
                lista_prestamos = [self._fila_a_prestamo(fila) for fila in filas]

                if not lista_prestamos:
                    mensaje = (
                        "No se encontraron préstamos activos para el material"
                        if solo_activos
                        else "No se encontraron préstamos para el material"
                    )
                    return Estado404(mensaje)
                else:
                    return Estado200(lista_prestamos)

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def registrar_devolucion(self, id_prestamo: str, fecha_devolucion: str) -> Respuesta:
        """Método público para registrar la devolución de un préstamo."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        UPDATE {self.db.TABLA_PRESTAMOS}
                        SET fecha_devolucion = ?, estado = 'devuelto'
                        WHERE id_prestamo = ?
                        """,
                        (fecha_devolucion, id_prestamo),
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de préstamo")
                    else:
                        return Estado204()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def actualizar_estado_prestamo(self, id_prestamo: str, estado: str) -> Respuesta:
        """Método público para actualizar el estado de un préstamo."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        UPDATE {self.db.TABLA_PRESTAMOS}
                        SET estado = ?
                        WHERE id_prestamo = ?
                        """,
                        (estado, id_prestamo),
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de préstamo")
                    else:
                        return Estado204()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)
