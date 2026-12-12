"""Batería de tests para la clase AdministradorDAO"""

import sqlite3
import types
import pytest

from data.administrador_dao import AdministradorDAO
from data.database import Database
from models.administrador import Administrador
from models.respuestas import (
    Estado200,
    Estado201,
    Estado204,
    Estado400,
    Estado404,
    Estado422,
    Estado500,
)


@pytest.fixture
def administrador_dao(db_prueba):
    return AdministradorDAO(db_prueba)


@pytest.fixture
def admin_secundario() -> Administrador:
    return Administrador(
        id_administrador="456",
        nombre="maria",
        apellidos="lopez",
        email="maria@gmail.com",
        hash_contrasena="456qwe",
        hash_pin="zxcvbn",
        imagen_perfil=b"imagen_secundaria",
        sesion_activa=False,
    )


@pytest.fixture
def admin_registrado_admin_dao(administrador_dao, admin_prueba):
    administrador_dao.crear_admin(admin_prueba)
    return administrador_dao


@pytest.fixture
def dao_sin_tablas(tmp_path) -> AdministradorDAO:
    db_sin_inicializar = Database(db_path=tmp_path / "sin_tablas.db")
    return AdministradorDAO(db_sin_inicializar)


def _crear_operational_error(mensaje: str, codigo: int) -> sqlite3.OperationalError:
    error = sqlite3.OperationalError(mensaje)
    error.sqlite_errorcode = codigo
    return error


# ============================================================================
# Propiedad campos_tabla
# ============================================================================


def test_campos_tabla_retorna_mapeo_inmutable(administrador_dao):
    campos = administrador_dao.campos_tabla
    assert isinstance(campos, types.MappingProxyType)
    assert campos == Database.CAMPOS_TABLA_ADMINISTRADORES
    with pytest.raises(TypeError):
        campos["nuevo_campo"] = "valor"


# ============================================================================
# crear_admin
# ============================================================================


def test_crear_admin_exitoso(administrador_dao, admin_prueba):
    respuesta = administrador_dao.crear_admin(admin_prueba)
    assert isinstance(respuesta, Estado201)
    assert respuesta.exito_peticion is True

    consulta = administrador_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd == admin_prueba


def test_crear_admin_sesion_inactiva(administrador_dao, admin_secundario):
    respuesta = administrador_dao.crear_admin(admin_secundario)
    assert isinstance(respuesta, Estado201)
    assert respuesta.exito_peticion is True

    consulta = administrador_dao.obtener_admin_por_id(admin_secundario.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd == admin_secundario
    assert consulta.otd.sesion_activa is False


@pytest.mark.parametrize(
    ("atributo", "nuevo_valor", "detalle_esperado"),
    [
        # Datos repetidos
        pytest.param("email", "asd", "El dato ID de Administrador proporcionado ya existe", id="ID administrador duplicado"),
        pytest.param("id_administrador", "321", "El dato Email proporcionado ya existe", id="Email administrador duplicado"),
        # Sin datos
        pytest.param("id_administrador", None, "No se ha proporcionado 'ID de Administrador'", id="ID administrador es None"),
        pytest.param("nombre", None, "No se ha proporcionado 'Nombre'", id="Nombre administrador es None"),
        pytest.param("apellidos", None, "No se ha proporcionado 'Apellidos'", id="Apellidos administrador es None"),
        pytest.param("email", None, "No se ha proporcionado 'Email'", id="Email administrador es None"),
        pytest.param("hash_contrasena", None, "No se ha proporcionado 'Hash de contraseña'", id="Hash de contraseña administrador es None"),
        pytest.param("hash_pin", None, "No se ha proporcionado 'Hash de pin'", id="Hash de pin administrador es None"),
        pytest.param("imagen_perfil", None, "No se ha proporcionado 'Imagen de perfil'", id="Imagen de perfil administrador es None"),
        pytest.param("sesion_activa", None, "No se ha proporcionado 'Sesion activa'", id="Sesion activa administrador es None"),
        # Desobedecer check
        pytest.param("id_administrador", "", "Dato 'ID de Administrador' proporcionado invalido. Valor de dato invalido", id="Value Error ID de Administrador"),
        pytest.param("id_administrador", "   ", "Dato 'ID de Administrador' proporcionado invalido. Valor de dato invalido", id="Value Error ID de Administrador espacios"),
        pytest.param("nombre", "", "Dato 'Nombre' proporcionado invalido. Valor de dato invalido", id="Value Error Nombre de Administrador"),
        pytest.param("apellidos", "", "Dato 'Apellidos' proporcionado invalido. Valor de dato invalido", id="Value Error Apellidos Administrador"),
        pytest.param("email", "", "Dato 'Email' proporcionado invalido. Valor de dato invalido", id="Value Error Email Administrador"),
        pytest.param("hash_contrasena", "", "Dato 'Hash de contraseña' proporcionado invalido. Valor de dato invalido", id="Value Error Hash_contraseña Administrador"),
        pytest.param("hash_pin", "", "Dato 'Hash de pin' proporcionado invalido. Valor de dato invalido", id="Value Error Hash_pin Administrador"),
        pytest.param("imagen_perfil", b"", "Dato 'Imagen de perfil' proporcionado invalido. Valor de dato invalido", id="Value Error Imagen de perfil Administrador"),
        pytest.param("sesion_activa", 2, "Dato 'Sesion activa' proporcionado invalido. Valor de dato invalido", id="Value Error Sesion Activa Administrador"),
        # Desobedecer type
        pytest.param("id_administrador", b"123", "Dato 'ID de Administrador' proporcionado invalido. Tipo de dato invalido", id="Type Error ID de Administrador"),
        pytest.param("nombre", b"123", "Dato 'Nombre' proporcionado invalido. Tipo de dato invalido", id="Type Error Nombre de Administrador"),
        pytest.param("apellidos", b"123", "Dato 'Apellidos' proporcionado invalido. Tipo de dato invalido", id="Type Error Apellidos Administrador"),
        pytest.param("email", b"123", "Dato 'Email' proporcionado invalido. Tipo de dato invalido", id="Type Error Email Administrador"),
        pytest.param("hash_contrasena", b"123", "Dato 'Hash de contraseña' proporcionado invalido. Tipo de dato invalido", id="Type Error Hash_contraseña Administrador"),
        pytest.param("hash_pin", b"123", "Dato 'Hash de pin' proporcionado invalido. Tipo de dato invalido", id="Type Error Hash_pin Administrador"),
        pytest.param("imagen_perfil", 123, "Dato 'Imagen de perfil' proporcionado invalido. Tipo de dato invalido", id="Type Error Imagen de perfil Administrador"),
        pytest.param("sesion_activa", "asd", "Dato 'Sesion activa' proporcionado invalido. Tipo de dato invalido", id="Type Error Sesion Activa Administrador"),
    ],
)
def test_crear_admin_errores_integridad(
    admin_registrado_admin_dao,
    admin_prueba,
    atributo,
    nuevo_valor,
    detalle_esperado,
):
    setattr(admin_prueba, atributo, nuevo_valor)

    respuesta = admin_registrado_admin_dao.crear_admin(admin_prueba)
    assert isinstance(respuesta, Estado422)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == detalle_esperado


# ============================================================================
# obtener_admin_por_id
# ============================================================================


def test_obtener_admin_por_id_exitoso(admin_registrado_admin_dao, admin_prueba):
    respuesta = admin_registrado_admin_dao.obtener_admin_por_id(admin_prueba.id_administrador)

    assert isinstance(respuesta, Estado200)
    assert respuesta.exito_peticion is True
    assert isinstance(respuesta.otd, Administrador)
    assert respuesta.otd == admin_prueba
    assert isinstance(respuesta.otd.sesion_activa, bool)
    assert respuesta.otd.sesion_activa is True


def test_obtener_admin_por_id_no_encontrado_tabla_vacia(administrador_dao):
    respuesta = administrador_dao.obtener_admin_por_id("inexistente")

    assert isinstance(respuesta, Estado404)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "No se encontró el administrador"


def test_obtener_admin_por_id_no_encontrado_con_registros(admin_registrado_admin_dao):
    respuesta = admin_registrado_admin_dao.obtener_admin_por_id("999")

    assert isinstance(respuesta, Estado404)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "No se encontró el administrador"


# ============================================================================
# obtener_admin_por_email
# ============================================================================


def test_obtener_admin_por_email_exitoso(admin_registrado_admin_dao, admin_prueba):
    respuesta = admin_registrado_admin_dao.obtener_admin_por_email(admin_prueba.email)

    assert isinstance(respuesta, Estado200)
    assert respuesta.exito_peticion is True
    assert isinstance(respuesta.otd, Administrador)
    assert respuesta.otd == admin_prueba
    assert isinstance(respuesta.otd.sesion_activa, bool)
    assert respuesta.otd.sesion_activa is True


def test_obtener_admin_por_email_no_encontrado_tabla_vacia(administrador_dao):
    respuesta = administrador_dao.obtener_admin_por_email("nadie@gmail.com")

    assert isinstance(respuesta, Estado404)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "No se encontró el administrador"


def test_obtener_admin_por_email_no_encontrado_con_registros(admin_registrado_admin_dao):
    respuesta = admin_registrado_admin_dao.obtener_admin_por_email("otro@gmail.com")

    assert isinstance(respuesta, Estado404)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "No se encontró el administrador"


# ============================================================================
# obtener_sesiones_activas
# ============================================================================


def test_obtener_sesiones_activas_exitoso_un_admin(admin_registrado_admin_dao, admin_prueba):
    respuesta = admin_registrado_admin_dao.obtener_sesiones_activas()

    assert isinstance(respuesta, Estado200)
    assert respuesta.exito_peticion is True
    assert respuesta.otd == [admin_prueba]
    assert all(isinstance(admin.sesion_activa, bool) and admin.sesion_activa for admin in respuesta.otd)


def test_obtener_sesiones_activas_multiples_filtra_inactivos(
    admin_registrado_admin_dao,
    admin_prueba,
    admin_secundario,
):
    tercer_admin = Administrador(
        id_administrador="789",
        nombre="carlos",
        apellidos="ruiz",
        email="carlos@gmail.com",
        hash_contrasena="789zxc",
        hash_pin="poiuyt",
        imagen_perfil=b"imagen_tercera",
        sesion_activa=True,
    )
    assert isinstance(admin_registrado_admin_dao.crear_admin(admin_secundario), Estado201)
    assert isinstance(admin_registrado_admin_dao.crear_admin(tercer_admin), Estado201)

    respuesta = admin_registrado_admin_dao.obtener_sesiones_activas()

    assert isinstance(respuesta, Estado200)
    assert respuesta.exito_peticion is True
    assert len(respuesta.otd) == 2
    assert respuesta.otd == [admin_prueba, tercer_admin]
    assert admin_secundario not in respuesta.otd


def test_obtener_sesiones_activas_tabla_vacia(administrador_dao):
    respuesta = administrador_dao.obtener_sesiones_activas()

    assert isinstance(respuesta, Estado404)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "No se encontraron sesiones activas"


def test_obtener_sesiones_activas_ninguna_activa(administrador_dao, admin_secundario):
    assert isinstance(administrador_dao.crear_admin(admin_secundario), Estado201)

    respuesta = administrador_dao.obtener_sesiones_activas()

    assert isinstance(respuesta, Estado404)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "No se encontraron sesiones activas"


# ============================================================================
# actualizar_email_admin
# ============================================================================


def test_actualizar_email_admin_exitoso(admin_registrado_admin_dao, admin_prueba):
    nuevo_email = "nuevo_jesus@gmail.com"
    respuesta = admin_registrado_admin_dao.actualizar_email_admin(
        admin_prueba.id_administrador,
        nuevo_email,
    )

    assert isinstance(respuesta, Estado204)
    assert respuesta.exito_peticion is True

    por_id = admin_registrado_admin_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(por_id, Estado200)
    assert por_id.otd.email == nuevo_email

    por_nuevo_email = admin_registrado_admin_dao.obtener_admin_por_email(nuevo_email)
    assert isinstance(por_nuevo_email, Estado200)
    assert por_nuevo_email.otd.id_administrador == admin_prueba.id_administrador

    por_viejo_email = admin_registrado_admin_dao.obtener_admin_por_email(admin_prueba.email)
    assert isinstance(por_viejo_email, Estado404)


def test_actualizar_email_admin_mismo_email(admin_registrado_admin_dao, admin_prueba):
    respuesta = admin_registrado_admin_dao.actualizar_email_admin(
        admin_prueba.id_administrador,
        admin_prueba.email,
    )

    assert isinstance(respuesta, Estado204)
    assert respuesta.exito_peticion is True


def test_actualizar_email_admin_no_encontrado(admin_registrado_admin_dao):
    respuesta = admin_registrado_admin_dao.actualizar_email_admin("999", "nuevo@gmail.com")

    assert isinstance(respuesta, Estado404)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "No se encontró el ID de administrador"


def test_actualizar_email_admin_duplicado(
    admin_registrado_admin_dao,
    admin_prueba,
    admin_secundario,
):
    assert isinstance(admin_registrado_admin_dao.crear_admin(admin_secundario), Estado201)

    respuesta = admin_registrado_admin_dao.actualizar_email_admin(
        admin_prueba.id_administrador,
        admin_secundario.email,
    )

    assert isinstance(respuesta, Estado422)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "El dato Email proporcionado ya existe"

    consulta = admin_registrado_admin_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd.email == admin_prueba.email


@pytest.mark.parametrize(
    ("nuevo_email", "detalle_esperado"),
    [
        pytest.param(None, "No se ha proporcionado 'Email'", id="Email es None"),
        pytest.param("", "Dato 'Email' proporcionado invalido. Valor de dato invalido", id="Email vacio"),
        pytest.param("   ", "Dato 'Email' proporcionado invalido. Valor de dato invalido", id="Email solo espacios"),
        pytest.param(b"correo@gmail.com", "Dato 'Email' proporcionado invalido. Tipo de dato invalido", id="Email es bytes"),
    ],
)
def test_actualizar_email_admin_errores_integridad(
    admin_registrado_admin_dao,
    admin_prueba,
    nuevo_email,
    detalle_esperado,
):
    respuesta = admin_registrado_admin_dao.actualizar_email_admin(
        admin_prueba.id_administrador,
        nuevo_email,
    )

    assert isinstance(respuesta, Estado422)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == detalle_esperado

    consulta = admin_registrado_admin_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd.email == admin_prueba.email


# ============================================================================
# actualizar_img_admin
# ============================================================================


def test_actualizar_img_admin_exitoso(admin_registrado_admin_dao, admin_prueba):
    nueva_img = b"\x89PNG\r\n\x1a\nnueva_imagen"
    respuesta = admin_registrado_admin_dao.actualizar_img_admin(
        admin_prueba.id_administrador,
        nueva_img,
    )

    assert isinstance(respuesta, Estado204)
    assert respuesta.exito_peticion is True

    consulta = admin_registrado_admin_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd.imagen_perfil == nueva_img


def test_actualizar_img_admin_no_encontrado(admin_registrado_admin_dao):
    respuesta = admin_registrado_admin_dao.actualizar_img_admin("999", b"nueva_imagen")

    assert isinstance(respuesta, Estado404)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "No se encontró el ID de administrador"


@pytest.mark.parametrize(
    ("nueva_img", "detalle_esperado"),
    [
        pytest.param(None, "No se ha proporcionado 'Imagen de perfil'", id="Imagen es None"),
        pytest.param(b"", "Dato 'Imagen de perfil' proporcionado invalido. Valor de dato invalido", id="Imagen bytes vacios"),
        pytest.param("imagen_texto", "Dato 'Imagen de perfil' proporcionado invalido. Tipo de dato invalido", id="Imagen es str"),
        pytest.param(123, "Dato 'Imagen de perfil' proporcionado invalido. Tipo de dato invalido", id="Imagen es int"),
    ],
)
def test_actualizar_img_admin_errores_integridad(
    admin_registrado_admin_dao,
    admin_prueba,
    nueva_img,
    detalle_esperado,
):
    respuesta = admin_registrado_admin_dao.actualizar_img_admin(
        admin_prueba.id_administrador,
        nueva_img,
    )

    assert isinstance(respuesta, Estado422)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == detalle_esperado

    consulta = admin_registrado_admin_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd.imagen_perfil == admin_prueba.imagen_perfil


# ============================================================================
# actualizar_ses_admin
# ============================================================================


def test_actualizar_ses_admin_cerrar_y_abrir_sesion(admin_registrado_admin_dao, admin_prueba):
    # Cerrar sesión activa (True -> False)
    resp_cerrar = admin_registrado_admin_dao.actualizar_ses_admin(
        admin_prueba.id_administrador,
        False,
    )
    assert isinstance(resp_cerrar, Estado204)
    assert resp_cerrar.exito_peticion is True

    consulta = admin_registrado_admin_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd.sesion_activa is False
    assert isinstance(admin_registrado_admin_dao.obtener_sesiones_activas(), Estado404)

    # Volver a abrir sesión (False -> True)
    resp_abrir = admin_registrado_admin_dao.actualizar_ses_admin(
        admin_prueba.id_administrador,
        True,
    )
    assert isinstance(resp_abrir, Estado204)
    assert resp_abrir.exito_peticion is True

    consulta = admin_registrado_admin_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd.sesion_activa is True

    sesiones = admin_registrado_admin_dao.obtener_sesiones_activas()
    assert isinstance(sesiones, Estado200)
    assert len(sesiones.otd) == 1
    assert sesiones.otd[0].id_administrador == admin_prueba.id_administrador


@pytest.mark.parametrize(
    "estado_inicial",
    [
        pytest.param(True, id="Mantener sesion activa"),
        pytest.param(False, id="Mantener sesion inactiva"),
    ],
)
def test_actualizar_ses_admin_mismo_estado(administrador_dao, admin_prueba, estado_inicial):
    admin_prueba.sesion_activa = estado_inicial
    assert isinstance(administrador_dao.crear_admin(admin_prueba), Estado201)

    respuesta = administrador_dao.actualizar_ses_admin(
        admin_prueba.id_administrador,
        estado_inicial,
    )

    assert isinstance(respuesta, Estado204)
    assert respuesta.exito_peticion is True

    consulta = administrador_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd.sesion_activa is estado_inicial


def test_actualizar_ses_admin_no_encontrado(admin_registrado_admin_dao):
    respuesta = admin_registrado_admin_dao.actualizar_ses_admin("999", True)

    assert isinstance(respuesta, Estado404)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "No se encontró el ID de administrador"


@pytest.mark.parametrize(
    "valor_invalido",
    [
        pytest.param(2, id="Entero mayor a 1"),
        pytest.param(-1, id="Entero negativo"),
    ],
)
def test_actualizar_ses_admin_valor_invalido(
    admin_registrado_admin_dao,
    admin_prueba,
    valor_invalido,
):
    respuesta = admin_registrado_admin_dao.actualizar_ses_admin(
        admin_prueba.id_administrador,
        valor_invalido,
    )

    assert isinstance(respuesta, Estado422)
    assert respuesta.exito_peticion is False
    assert respuesta.detalle == "Dato 'Sesion activa' proporcionado invalido. Valor de dato invalido"

    consulta = admin_registrado_admin_dao.obtener_admin_por_id(admin_prueba.id_administrador)
    assert isinstance(consulta, Estado200)
    assert consulta.otd.sesion_activa is True


# ============================================================================
# Manejo de errores SQLite en todos los métodos públicos (400 / 500)
# ============================================================================


INVOCACIONES_METODOS_PUBLICOS = [
    pytest.param(lambda dao, admin: dao.crear_admin(admin), id="crear_admin"),
    pytest.param(lambda dao, admin: dao.obtener_admin_por_id(admin.id_administrador), id="obtener_admin_por_id"),
    pytest.param(lambda dao, admin: dao.obtener_admin_por_email(admin.email), id="obtener_admin_por_email"),
    pytest.param(lambda dao, admin: dao.obtener_sesiones_activas(), id="obtener_sesiones_activas"),
    pytest.param(lambda dao, admin: dao.actualizar_email_admin(admin.id_administrador, "nuevo@gmail.com"), id="actualizar_email_admin"),
    pytest.param(lambda dao, admin: dao.actualizar_img_admin(admin.id_administrador, b"img"), id="actualizar_img_admin"),
    pytest.param(lambda dao, admin: dao.actualizar_ses_admin(admin.id_administrador, False), id="actualizar_ses_admin"),
]


@pytest.mark.parametrize("invocar_metodo", INVOCACIONES_METODOS_PUBLICOS)
def test_metodos_publicos_sin_tabla_retornan_estado_400(
    dao_sin_tablas,
    admin_prueba,
    invocar_metodo,
):
    respuesta = invocar_metodo(dao_sin_tablas, admin_prueba)

    assert isinstance(respuesta, Estado400)
    assert respuesta.exito_peticion is False


@pytest.mark.parametrize("invocar_metodo", INVOCACIONES_METODOS_PUBLICOS)
@pytest.mark.parametrize(
    ("excepcion", "estado_esperado"),
    [
        pytest.param(sqlite3.ProgrammingError("error de programacion"), Estado400, id="ProgrammingError -> 400"),
        pytest.param(_crear_operational_error("error sql", 1), Estado400, id="OperationalError codigo 1 -> 400"),
        pytest.param(_crear_operational_error("base bloqueada", 5), Estado500, id="OperationalError codigo 5 -> 500"),
        pytest.param(sqlite3.DatabaseError("base corrupta"), Estado500, id="DatabaseError -> 500"),
    ],
)
def test_metodos_publicos_errores_sqlite(
    administrador_dao,
    admin_prueba,
    monkeypatch,
    invocar_metodo,
    excepcion,
    estado_esperado,
):
    def fallar_conexion(_self):
        raise excepcion

    monkeypatch.setattr(Database, "abrir_conexion", fallar_conexion)

    respuesta = invocar_metodo(administrador_dao, admin_prueba)

    assert isinstance(respuesta, estado_esperado)
    assert respuesta.exito_peticion is False

