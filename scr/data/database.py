"""Módulo para Gestión de Conexión a la base de datos; Connection Manager"""

import sqlite3
import types
from pathlib import Path
from types import MappingProxyType
from core.decoradores import inmutable

DEFAULT_DB_PATH: Path = Path(__file__).resolve().parents[2]/ "data" / "biblioteca.db"

TABLA_ADMINISTRADORES: str = "administradores"
CAMPOS_TABLA_ADMINISTRADORES: types.MappingProxyType = MappingProxyType({
        "id_administrador": "ID de Administrador",
        "nombre": "Nombre",
        "apellidos": "Apellidos",
        "email": "Email",
        "hash_contrasena": "Hash de contraseña",
        "hash_pin": "Hash de pin",
        "imagen_perfil": "Imagen de perfil",
        "sesion_activa": "Sesion activa",
})

@inmutable("db_path")
class Database:
    """Clase Gestora de Conexión a la base de datos"""

    TABLA_ADMINISTRADORES = TABLA_ADMINISTRADORES
    CAMPOS_TABLA_ADMINISTRADORES = CAMPOS_TABLA_ADMINISTRADORES

    def __init__(self, db_path: Path | str | None = None) -> None:
        """Inicializa la conexión a la base de datos"""
        self.db_path = DEFAULT_DB_PATH if db_path is None else Path(db_path)

    def abrir_conexion(self) -> sqlite3.Connection:
        """Retorna el objeto Connection que representa la conexión de la base de datos"""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        return sqlite3.connect(self.db_path)

    def inicializar_tablas(self) -> None:
        """Crea las tablas de la base de datos de no existir"""
        with self.abrir_conexion() as conexion:
            cursor = conexion.cursor()

            cursor.execute(f'''
                CREATE TABLE IF NOT EXISTS {self.TABLA_ADMINISTRADORES} (
                    id_administrador TEXT PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    apellidos TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    hash_contrasena TEXT NOT NULL,
                    hash_pin TEXT NOT NULL,
                    imagen_perfil BLOB NOT NULL,
                    sesion_activa INTEGER NOT NULL
                )
            ''')

            conexion.commit()

if __name__ == "__main__":
    db = Database()
    db.inicializar_tablas()
    print("Base de datos inicializada correctamente.")