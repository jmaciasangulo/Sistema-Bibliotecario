"""Módulo que aloja la clase MaterialDAO"""

import sqlite3
import types
from contextlib import closing

from core.decoradores import inmutable
from data.database import Database
from models.material import Material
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
class MaterialDAO:
    """Clase MaterialDAO, encargada de acceder a la base de datos (tabla Materiales)"""

    def __init__(self, db: Database):
        self.db = db

    @property
    def campos_tabla(self) -> types.MappingProxyType:
        return self.db.CAMPOS_TABLA_MATERIALES

    @staticmethod
    def _fila_a_material(fila: sqlite3.Row) -> Material:
        """Método privado para instanciar objeto Material con registro SQL"""
        return Material(
            fila["id_material"],
            fila["titulo"],
            fila["autor"],
            fila["tipo"],
            fila["cantidad_total"],
            fila["cantidad_disponible"],
        )

    def _manejar_error_integridad(self, excepcion_sqlite: sqlite3.IntegrityError) -> Respuesta:
        """Método privado que maneja las excepciones de integridad al realizar una operación"""

        mensaje_error = str(excepcion_sqlite)

        match excepcion_sqlite.sqlite_errorcode:

            # case SQLITE_CONSTRAINT_UNIQUE | SQLITE_CONSTRAINT_PRIMARYKEY
            case 2067 | 1555:

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_MATERIALES}.{clave}" in mensaje_error:
                        mensaje = f"El dato {valor} proporcionado ya existe"
                        return Estado422(mensaje)

                return Estado422("ALGUN DATO PROPORCIONADO YA EXISTE")

            # case SQLITE_CONSTRAINT_NOTNULL:
            case 1299:

                for clave, valor in self.campos_tabla.items():

                    if f"{self.db.TABLA_MATERIALES}.{clave}" in mensaje_error:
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

                    if f"{self.db.TABLA_MATERIALES}.{clave}" in mensaje_error:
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

    def crear_material(self, material: Material) -> Respuesta:
        """Método público. Registra un nuevo material en la base de datos"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        INSERT INTO {self.db.TABLA_MATERIALES} (
                            id_material, titulo, autor, tipo,
                            cantidad_total, cantidad_disponible
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            material.id_material,
                            material.titulo,
                            material.autor,
                            material.tipo,
                            material.cantidad_total,
                            material.cantidad_disponible,
                        ),
                    )

                    return Estado201()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_material_por_id(self, id_material: str) -> Respuesta:
        """Método público para obtener datos de material en objeto Material.
        Se busca por su ID."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                cursor.execute(
                    f"""
                    SELECT *
                    FROM {self.db.TABLA_MATERIALES}
                    WHERE id_material = ?
                    """,
                    (id_material,),
                )

                fila = cursor.fetchone()

                if fila is None:
                    return Estado404("No se encontró el material")
                else:
                    return Estado200(self._fila_a_material(fila))

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def obtener_todos_los_materiales(self, solo_disponibles: bool = False) -> Respuesta:
        """Método público para obtener todos los materiales registrados (o solo los disponibles)"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                consulta = f"SELECT * FROM {self.db.TABLA_MATERIALES}"
                if solo_disponibles:
                    consulta += " WHERE cantidad_disponible > 0"

                cursor.execute(consulta)
                filas = cursor.fetchall()

                lista_materiales = [self._fila_a_material(fila) for fila in filas]

                if not lista_materiales:
                    mensaje = (
                        "No se encontraron materiales disponibles"
                        if solo_disponibles
                        else "No se encontraron materiales"
                    )
                    return Estado404(mensaje)
                else:
                    return Estado200(lista_materiales)

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def buscar_materiales(self, termino: str) -> Respuesta:
        """Método público para buscar materiales por coincidencia parcial en título, autor o tipo"""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                conexion.row_factory = sqlite3.Row
                cursor = conexion.cursor()

                patron = f"%{termino}%"
                cursor.execute(
                    f"""
                    SELECT *
                    FROM {self.db.TABLA_MATERIALES}
                    WHERE titulo LIKE ? OR autor LIKE ? OR tipo LIKE ?
                    """,
                    (patron, patron, patron),
                )

                filas = cursor.fetchall()
                lista_materiales = [self._fila_a_material(fila) for fila in filas]

                if not lista_materiales:
                    return Estado404("No se encontraron materiales")
                else:
                    return Estado200(lista_materiales)

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def actualizar_material(self, material: Material) -> Respuesta:
        """Método público para actualizar los datos de un material."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        UPDATE {self.db.TABLA_MATERIALES}
                        SET titulo = ?, autor = ?, tipo = ?,
                            cantidad_total = ?, cantidad_disponible = ?
                        WHERE id_material = ?
                        """,
                        (
                            material.titulo,
                            material.autor,
                            material.tipo,
                            material.cantidad_total,
                            material.cantidad_disponible,
                            material.id_material,
                        ),
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de material")
                    else:
                        return Estado204()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def actualizar_cantidad_disponible(
        self, id_material: str, cantidad_disponible: int
    ) -> Respuesta:
        """Método público para actualizar la cantidad disponible de un material."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        UPDATE {self.db.TABLA_MATERIALES}
                        SET cantidad_disponible = ?
                        WHERE id_material = ?
                        """,
                        (cantidad_disponible, id_material),
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de material")
                    else:
                        return Estado204()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)

    def eliminar_material(self, id_material: str) -> Respuesta:
        """Método público para eliminar un material de la base de datos."""

        try:
            with closing(self.db.abrir_conexion()) as conexion:
                with conexion:
                    cursor = conexion.cursor()

                    cursor.execute(
                        f"""
                        DELETE FROM {self.db.TABLA_MATERIALES}
                        WHERE id_material = ?
                        """,
                        (id_material,),
                    )

                    if cursor.rowcount == 0:
                        return Estado404("No se encontró el ID de material")
                    else:
                        return Estado204()

        except sqlite3.Error as error:
            return self._manejar_error_sqlite(error)
