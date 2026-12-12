"""Módulo que aloja fixtures generales para pruebas"""

import pytest
from pathlib import Path
from data.administrador_dao import AdministradorDAO
from data.database import Database
from models.administrador import Administrador

@pytest.fixture
def db_prueba(tmp_path: Path) -> Database:

    test_db_path = tmp_path / "test_biblioteca.db"

    test_db = Database(db_path=test_db_path)
    test_db.inicializar_tablas()

    return test_db

@pytest.fixture
def admin_prueba() -> Administrador:

    return Administrador(id_administrador="123",
                         nombre="jesus",
                         apellidos="macias",
                         email="jesus@gmail.com",
                         hash_contrasena="123asd",
                         hash_pin="qwerty",
                         imagen_perfil=b"imagen_prueba",
                         sesion_activa= True)

@pytest.fixture
def administrador_dao(db_prueba):
    return AdministradorDAO(db_prueba)
