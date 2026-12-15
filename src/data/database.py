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

TABLA_USUARIOS: str = "usuarios"
CAMPOS_TABLA_USUARIOS: types.MappingProxyType = MappingProxyType({
        "id_usuario": "ID de Usuario",
        "nombre": "Nombre",
        "apellidos": "Apellidos",
        "email": "Email",
        "telefono": "Teléfono",
        "fecha_registro": "Fecha de registro",
        "activo": "Activo",
})

TABLA_MATERIALES: str = "materiales"
CAMPOS_TABLA_MATERIALES: types.MappingProxyType = MappingProxyType({
        "id_material": "ID de Material",
        "titulo": "Título",
        "autor": "Autor",
        "tipo": "Tipo",
        "cantidad_total": "Cantidad total",
        "cantidad_disponible": "Cantidad disponible",
})

TABLA_PRESTAMOS: str = "prestamos"
CAMPOS_TABLA_PRESTAMOS: types.MappingProxyType = MappingProxyType({
        "id_prestamo": "ID de Préstamo",
        "id_usuario": "ID de Usuario",
        "id_material": "ID de Material",
        "id_administrador": "ID de Administrador",
        "fecha_prestamo": "Fecha de préstamo",
        "fecha_limite": "Fecha límite",
        "fecha_devolucion": "Fecha de devolución",
        "estado": "Estado",
})

@inmutable("db_path")
class Database:
    """Clase Gestora de Conexión a la base de datos"""

    TABLA_ADMINISTRADORES = TABLA_ADMINISTRADORES
    CAMPOS_TABLA_ADMINISTRADORES = CAMPOS_TABLA_ADMINISTRADORES
    TABLA_USUARIOS = TABLA_USUARIOS
    CAMPOS_TABLA_USUARIOS = CAMPOS_TABLA_USUARIOS
    TABLA_MATERIALES = TABLA_MATERIALES
    CAMPOS_TABLA_MATERIALES = CAMPOS_TABLA_MATERIALES
    TABLA_PRESTAMOS = TABLA_PRESTAMOS
    CAMPOS_TABLA_PRESTAMOS = CAMPOS_TABLA_PRESTAMOS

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
                    id_administrador TEXT PRIMARY KEY NOT NULL
                        CHECK (length(trim(id_administrador)) > 0),
                    nombre TEXT NOT NULL
                        CHECK (length(trim(nombre)) > 0),
                    apellidos TEXT NOT NULL
                        CHECK (length(trim(apellidos)) > 0),
                    email TEXT NOT NULL UNIQUE
                        CHECK (length(trim(email)) > 0),
                    hash_contrasena TEXT NOT NULL
                        CHECK (length(trim(hash_contrasena)) > 0),
                    hash_pin TEXT NOT NULL
                        CHECK (length(trim(hash_pin)) > 0),
                    imagen_perfil BLOB NOT NULL
                        CHECK (length(imagen_perfil) > 0),
                    sesion_activa INTEGER NOT NULL
                        CHECK (sesion_activa in (0, 1))
                ) STRICT
            ''')

            cursor.execute(f'''
                CREATE TABLE IF NOT EXISTS {self.TABLA_USUARIOS} (
                    id_usuario TEXT PRIMARY KEY NOT NULL
                        CHECK (length(trim(id_usuario)) > 0),
                    nombre TEXT NOT NULL
                        CHECK (length(trim(nombre)) > 0),
                    apellidos TEXT NOT NULL
                        CHECK (length(trim(apellidos)) > 0),
                    email TEXT NOT NULL UNIQUE
                        CHECK (length(trim(email)) > 0),
                    telefono TEXT NOT NULL UNIQUE
                        CHECK (length(trim(telefono)) > 0),
                    fecha_registro TEXT NOT NULL
                        CHECK (length(trim(fecha_registro)) > 0),
                    activo INTEGER NOT NULL
                        CHECK (activo in (0, 1))
                ) STRICT
            ''')

            cursor.execute(f'''
                CREATE TABLE IF NOT EXISTS {self.TABLA_MATERIALES} (
                    id_material TEXT PRIMARY KEY NOT NULL
                        CHECK (length(trim(id_material)) > 0),
                    titulo TEXT NOT NULL
                        CHECK (length(trim(titulo)) > 0),
                    autor TEXT NOT NULL
                        CHECK (length(trim(autor)) > 0),
                    tipo TEXT NOT NULL
                        CHECK (length(trim(tipo)) > 0),
                    cantidad_total INTEGER NOT NULL
                        CHECK (cantidad_total >= 0),
                    cantidad_disponible INTEGER NOT NULL
                        CHECK (cantidad_disponible >= 0 AND cantidad_disponible <= cantidad_total)
                ) STRICT
            ''')

            cursor.execute(f'''
                CREATE TABLE IF NOT EXISTS {self.TABLA_PRESTAMOS} (
                    id_prestamo TEXT PRIMARY KEY NOT NULL
                        CHECK (length(trim(id_prestamo)) > 0),
                    id_usuario TEXT NOT NULL
                        CHECK (length(trim(id_usuario)) > 0),
                    id_material TEXT NOT NULL
                        CHECK (length(trim(id_material)) > 0),
                    id_administrador TEXT NOT NULL
                        CHECK (length(trim(id_administrador)) > 0),
                    fecha_prestamo TEXT NOT NULL
                        CHECK (length(trim(fecha_prestamo)) > 0),
                    fecha_limite TEXT NOT NULL
                        CHECK (length(trim(fecha_limite)) > 0),
                    fecha_devolucion TEXT
                        CHECK (fecha_devolucion IS NULL OR length(trim(fecha_devolucion)) > 0),
                    estado TEXT NOT NULL
                        CHECK (estado in ('activo', 'devuelto', 'vencido')),
                    FOREIGN KEY (id_usuario) REFERENCES {self.TABLA_USUARIOS} (id_usuario),
                    FOREIGN KEY (id_material) REFERENCES {self.TABLA_MATERIALES} (id_material),
                    FOREIGN KEY (id_administrador) REFERENCES {self.TABLA_ADMINISTRADORES} (id_administrador)
                ) STRICT
            ''')

            conexion.commit()

if __name__ == "__main__":
    db = Database()
    db.inicializar_tablas()
    print("Base de datos inicializada correctamente.")