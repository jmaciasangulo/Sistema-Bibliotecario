"""Batería de tests para la clase AdministradorService"""

from pathlib import Path
import re
import secrets

import bcrypt
import pytest

from data.administrador_dao import AdministradorDAO
from models.administrador import Administrador
from models.respuestas import (
    Estado200,
    Estado201,
    Estado204,
    Estado401,
    Estado404,
    Estado422,
    Estado500,
)
from services.administrador_service import (
    DEFAULT_IMAGEN_PERFIL_PATH,
    LONGITUD_MINIMA_CONTRASENA,
    AdministradorService,
)

_BCRYPT_GENSALT_ORIGINAL = bcrypt.gensalt


@pytest.fixture(autouse=True)
def bcrypt_rapido(monkeypatch: pytest.MonkeyPatch) -> None:
    """Usa rounds=4 en pruebas para acelerar bcrypt manteniendo hashing real"""
    monkeypatch.setattr(bcrypt, "gensalt", lambda: _BCRYPT_GENSALT_ORIGINAL(rounds=4))


@pytest.fixture
def avatar_prueba(tmp_path: Path) -> Path:
    avatar = tmp_path / "avatar.png"
    avatar.write_bytes(b"\x89PNG\r\n\x1a\nimagen_default")
    return avatar


@pytest.fixture
def administrador_service(
    administrador_dao: AdministradorDAO,
    avatar_prueba: Path,
) -> AdministradorService:
    return AdministradorService(
        administrador_dao=administrador_dao,
        ruta_imagen_perfil=avatar_prueba,
    )


@pytest.fixture
def datos_registro_validos() -> dict[str, str]:
    return {
        "nombre": "Ana Sofia",
        "apellidos": "Gomez Perez",
        "email": "ana.gomez@biblioteca.edu.mx",
        "contrasena": "Password123!",
        "confirmar_contrasena": "Password123!",
        "pin": "4821",
    }


@pytest.fixture
def admin_registrado(
    administrador_service: AdministradorService,
    administrador_dao: AdministradorDAO,
    datos_registro_validos: dict[str, str],
) -> tuple[Administrador, dict[str, str]]:
    administrador_service.registrar_administrador(**datos_registro_validos)
    consulta = administrador_dao.obtener_admin_por_email(datos_registro_validos["email"])
    return consulta.otd, datos_registro_validos


# ============================================================================
# Inicialización e inmutabilidad
# ============================================================================


def test_inicializacion_e_inmutabilidad(
    administrador_dao: AdministradorDAO,
    avatar_prueba: Path,
):
    servicio_default = AdministradorService(administrador_dao=administrador_dao)
    assert servicio_default.ruta_imagen_perfil == DEFAULT_IMAGEN_PERFIL_PATH

    servicio_str = AdministradorService(
        administrador_dao=administrador_dao,
        ruta_imagen_perfil=str(avatar_prueba),
    )
    assert isinstance(servicio_str.ruta_imagen_perfil, Path)
    assert servicio_str.ruta_imagen_perfil == avatar_prueba

    with pytest.raises(AttributeError):
        servicio_str.ruta_imagen_perfil = DEFAULT_IMAGEN_PERFIL_PATH
    with pytest.raises(AttributeError):
        del servicio_str.administrador_dao


# ============================================================================
# registrar_administrador
# ============================================================================


def test_registrar_administrador_exitoso_normaliza_y_hashea(
    administrador_service: AdministradorService,
    administrador_dao: AdministradorDAO,
    avatar_prueba: Path,
):
    respuesta = administrador_service.registrar_administrador(
        nombre="  Juan Carlos  ",
        apellidos="  Pérez López  ",
        email="  JUAN.PEREZ@Biblioteca.EDU  ",
        contrasena="ClaveSegura123",
        confirmar_contrasena="ClaveSegura123",
        pin="0429",
    )

    assert isinstance(respuesta, Estado201)

    admin = administrador_dao.obtener_admin_por_email("juan.perez@biblioteca.edu").otd

    assert re.fullmatch(r"AD_JCPL_\d{4}", admin.id_administrador)
    assert admin.nombre == "Juan Carlos"
    assert admin.apellidos == "Pérez López"
    assert admin.email == "juan.perez@biblioteca.edu"
    assert admin.hash_contrasena != "ClaveSegura123"
    assert bcrypt.checkpw(b"ClaveSegura123", admin.hash_contrasena.encode("utf-8"))
    assert admin.hash_pin != "0429"
    assert bcrypt.checkpw(b"0429", admin.hash_pin.encode("utf-8"))
    assert admin.imagen_perfil == avatar_prueba.read_bytes()
    assert admin.sesion_activa is True


def test_registrar_administrador_reintenta_ante_colision_de_id(
    administrador_service: AdministradorService,
    administrador_dao: AdministradorDAO,
    admin_prueba: Administrador,
    datos_registro_validos: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
):
    admin_prueba.id_administrador = "AD_ASGP_0001"
    administrador_dao.crear_admin(admin_prueba)

    numeros = iter([1, 42])
    monkeypatch.setattr(secrets, "randbelow", lambda _n: next(numeros))

    respuesta = administrador_service.registrar_administrador(**datos_registro_validos)
    assert isinstance(respuesta, Estado201)

    admin = administrador_dao.obtener_admin_por_email(datos_registro_validos["email"]).otd
    assert admin.id_administrador == "AD_ASGP_0042"


@pytest.mark.parametrize(
    ("cambios", "detalle_esperado"),
    [
        pytest.param({"nombre": "   "}, "El nombre no puede estar vacío", id="nombre_vacio"),
        pytest.param({"apellidos": "   "}, "Los apellidos no pueden estar vacíos", id="apellidos_vacios"),
        pytest.param({"email": "   "}, "El correo electrónico no puede estar vacío", id="email_vacio"),
        pytest.param({"contrasena": "   "}, "La contraseña no puede estar vacía", id="contrasena_vacia"),
        pytest.param(
            {"confirmar_contrasena": "   "},
            "La confirmación de contraseña no puede estar vacía",
            id="confirmar_vacia",
        ),
        pytest.param({"pin": "   "}, "El PIN no puede estar vacío", id="pin_vacio"),
        pytest.param(
            {"email": "correo_invalido@dominio.a"},
            "El formato del correo electrónico no es válido",
            id="email_formato_invalido",
        ),
        pytest.param(
            {"contrasena": "1234567", "confirmar_contrasena": "1234567"},
            f"La contraseña debe tener al menos {LONGITUD_MINIMA_CONTRASENA} caracteres",
            id="contrasena_corta",
        ),
        pytest.param(
            {"contrasena": "Password123!", "confirmar_contrasena": "OtraClave123!"},
            "Las contraseñas no coinciden",
            id="contrasenas_distintas",
        ),
        pytest.param(
            {"pin": "12a"},
            "El PIN debe contener exactamente 4 dígitos numéricos",
            id="pin_invalido",
        ),
        pytest.param(
            {"pin": "١٢٣٤"},
            "El PIN debe contener exactamente 4 dígitos numéricos",
            id="pin_unicode_no_ascii",
        ),
    ],
)
def test_registrar_administrador_validaciones_422(
    administrador_service: AdministradorService,
    datos_registro_validos: dict[str, str],
    cambios: dict[str, str],
    detalle_esperado: str,
):
    respuesta = administrador_service.registrar_administrador(**{**datos_registro_validos, **cambios})

    assert isinstance(respuesta, Estado422)
    assert respuesta.detalle == detalle_esperado


def test_registrar_administrador_email_duplicado_422(
    administrador_service: AdministradorService,
    admin_registrado: tuple[Administrador, dict[str, str]],
):
    _, datos = admin_registrado
    respuesta = administrador_service.registrar_administrador(
        **{**datos, "email": f"  {datos['email'].upper()}  "}
    )

    assert isinstance(respuesta, Estado422)
    assert respuesta.detalle == "El correo electrónico ya está registrado"


def test_registrar_administrador_avatar_inexistente_retorna_500(
    administrador_dao: AdministradorDAO,
    tmp_path: Path,
    datos_registro_validos: dict[str, str],
):
    service = AdministradorService(
        administrador_dao=administrador_dao,
        ruta_imagen_perfil=tmp_path / "no_existe.png",
    )

    assert isinstance(service.registrar_administrador(**datos_registro_validos), Estado500)


def test_registrar_administrador_colisiones_agotadas_retorna_500(
    administrador_service: AdministradorService,
    datos_registro_validos: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(AdministradorDAO, "obtener_admin_por_id", lambda _self, _id: Estado200(None))

    assert isinstance(administrador_service.registrar_administrador(**datos_registro_validos), Estado500)


def test_registrar_administrador_propaga_error_al_consultar_email(
    administrador_service: AdministradorService,
    datos_registro_validos: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(AdministradorDAO, "obtener_admin_por_email", lambda _self, _email: Estado500())

    assert isinstance(administrador_service.registrar_administrador(**datos_registro_validos), Estado500)


# ============================================================================
# iniciar_sesion_correo
# ============================================================================


def test_iniciar_sesion_correo_exitoso_activa_sesion(
    administrador_service: AdministradorService,
    admin_registrado: tuple[Administrador, dict[str, str]],
):
    admin, datos = admin_registrado
    administrador_service.cerrar_sesion(admin.id_administrador)

    respuesta = administrador_service.iniciar_sesion_correo(
        email=f"  {datos['email'].upper()}  ",
        contrasena=datos["contrasena"],
    )

    assert isinstance(respuesta, Estado200)
    assert respuesta.otd.id_administrador == admin.id_administrador
    assert respuesta.otd.sesion_activa is True


@pytest.mark.parametrize(
    ("email", "contrasena", "detalle_esperado"),
    [
        pytest.param("   ", "Password123!", "El correo electrónico no puede estar vacío", id="email_vacio"),
        pytest.param("ana@biblioteca.edu.mx", "   ", "La contraseña no puede estar vacía", id="contrasena_vacia"),
    ],
)
def test_iniciar_sesion_correo_validaciones_422(
    administrador_service: AdministradorService,
    email: str,
    contrasena: str,
    detalle_esperado: str,
):
    respuesta = administrador_service.iniciar_sesion_correo(email, contrasena)

    assert isinstance(respuesta, Estado422)
    assert respuesta.detalle == detalle_esperado


def test_iniciar_sesion_correo_credenciales_invalidas_401(
    administrador_service: AdministradorService,
    administrador_dao: AdministradorDAO,
    admin_registrado: tuple[Administrador, dict[str, str]],
    admin_prueba: Administrador,
):
    admin, datos = admin_registrado
    administrador_service.cerrar_sesion(admin.id_administrador)

    # Correo no registrado
    resp_email = administrador_service.iniciar_sesion_correo("nadie@biblioteca.edu.mx", "Password123!")
    assert isinstance(resp_email, Estado401)
    assert resp_email.detalle == "Correo o contraseña incorrectos"

    # Contraseña incorrecta (no debe activar la sesión)
    resp_clave = administrador_service.iniciar_sesion_correo(datos["email"], "ClaveIncorrecta!")
    assert isinstance(resp_clave, Estado401)
    assert resp_clave.detalle == "Correo o contraseña incorrectos"
    assert administrador_dao.obtener_admin_por_id(admin.id_administrador).otd.sesion_activa is False

    # Hash corrupto en BD (no bcrypt)
    administrador_dao.crear_admin(admin_prueba)
    resp_corrupto = administrador_service.iniciar_sesion_correo(admin_prueba.email, "123asd")
    assert isinstance(resp_corrupto, Estado401)


@pytest.mark.parametrize(
    "metodo_dao",
    ["obtener_admin_por_email", "actualizar_ses_admin"],
)
def test_iniciar_sesion_correo_propaga_error_dao(
    administrador_service: AdministradorService,
    admin_registrado: tuple[Administrador, dict[str, str]],
    monkeypatch: pytest.MonkeyPatch,
    metodo_dao: str,
):
    _, datos = admin_registrado
    monkeypatch.setattr(AdministradorDAO, metodo_dao, lambda *_args: Estado500())

    respuesta = administrador_service.iniciar_sesion_correo(datos["email"], datos["contrasena"])

    assert isinstance(respuesta, Estado500)


# ============================================================================
# desbloquear_con_pin
# ============================================================================


def test_desbloquear_con_pin_exitoso(
    administrador_service: AdministradorService,
    admin_registrado: tuple[Administrador, dict[str, str]],
):
    admin, datos = admin_registrado

    respuesta = administrador_service.desbloquear_con_pin(
        f"  {admin.id_administrador}  ",
        datos["pin"],
    )

    assert isinstance(respuesta, Estado200)
    assert respuesta.otd == admin


@pytest.mark.parametrize(
    ("id_admin", "pin", "detalle_esperado"),
    [
        pytest.param("   ", "1234", "El ID de administrador no puede estar vacío", id="id_vacio"),
        pytest.param("AD_GP_1234", "12a", "El PIN debe contener exactamente 4 dígitos numéricos", id="pin_invalido"),
    ],
)
def test_desbloquear_con_pin_validaciones_422(
    administrador_service: AdministradorService,
    id_admin: str,
    pin: str,
    detalle_esperado: str,
):
    respuesta = administrador_service.desbloquear_con_pin(id_admin, pin)

    assert isinstance(respuesta, Estado422)
    assert respuesta.detalle == detalle_esperado


def test_desbloquear_con_pin_incorrecto_y_no_encontrado(
    administrador_service: AdministradorService,
    admin_registrado: tuple[Administrador, dict[str, str]],
):
    admin, _ = admin_registrado

    resp_incorrecto = administrador_service.desbloquear_con_pin(admin.id_administrador, "0000")
    assert isinstance(resp_incorrecto, Estado401)
    assert resp_incorrecto.detalle == "PIN incorrecto"

    resp_inexistente = administrador_service.desbloquear_con_pin("AD_XX_9999", "1234")
    assert isinstance(resp_inexistente, Estado404)


# ============================================================================
# obtener_sesiones_activadas y cerrar_sesion
# ============================================================================


def test_cerrar_sesion_exitoso(
    administrador_service: AdministradorService,
    administrador_dao: AdministradorDAO,
    admin_registrado: tuple[Administrador, dict[str, str]],
):
    admin, _ = admin_registrado

    sesiones = administrador_service.obtener_sesiones_activadas()
    assert isinstance(sesiones, Estado200)
    assert sesiones.otd == [admin]

    respuesta = administrador_service.cerrar_sesion(f"  {admin.id_administrador}  ")
    assert isinstance(respuesta, Estado204)
    assert administrador_dao.obtener_admin_por_id(admin.id_administrador).otd.sesion_activa is False


def test_cerrar_sesion_id_vacio_422(administrador_service: AdministradorService):
    respuesta = administrador_service.cerrar_sesion("   ")
    assert isinstance(respuesta, Estado422)
    assert respuesta.detalle == "El ID de administrador no puede estar vacío"


# ============================================================================
# actualizar_email
# ============================================================================


def test_actualizar_email_exitoso(
    administrador_service: AdministradorService,
    administrador_dao: AdministradorDAO,
    admin_registrado: tuple[Administrador, dict[str, str]],
):
    admin, _ = admin_registrado

    respuesta = administrador_service.actualizar_email(
        f"  {admin.id_administrador}  ",
        "  NUEVO.CORREO@Biblioteca.ORG  ",
    )

    assert isinstance(respuesta, Estado204)
    assert administrador_dao.obtener_admin_por_id(admin.id_administrador).otd.email == "nuevo.correo@biblioteca.org"


@pytest.mark.parametrize(
    ("id_admin", "nuevo_email", "detalle_esperado"),
    [
        pytest.param("   ", "nuevo@biblioteca.org", "El ID de administrador no puede estar vacío", id="id_vacio"),
        pytest.param("AD_GP_1234", "correo_invalido", "El formato del correo electrónico no es válido", id="email_invalido"),
    ],
)
def test_actualizar_email_validaciones_422(
    administrador_service: AdministradorService,
    id_admin: str,
    nuevo_email: str,
    detalle_esperado: str,
):
    respuesta = administrador_service.actualizar_email(id_admin, nuevo_email)

    assert isinstance(respuesta, Estado422)
    assert respuesta.detalle == detalle_esperado


# ============================================================================
# actualizar_imagen_perfil
# ============================================================================


@pytest.mark.parametrize(
    ("nombre_archivo", "como_str"),
    [
        pytest.param("FOTO.PNG", False, id="path_mayusculas"),
        pytest.param("foto.webp", True, id="str_webp"),
    ],
)
def test_actualizar_imagen_perfil_exitoso(
    administrador_service: AdministradorService,
    administrador_dao: AdministradorDAO,
    admin_registrado: tuple[Administrador, dict[str, str]],
    tmp_path: Path,
    nombre_archivo: str,
    como_str: bool,
):
    admin, _ = admin_registrado
    archivo = tmp_path / nombre_archivo
    contenido = b"bytes_imagen_actualizada"
    archivo.write_bytes(contenido)

    ruta = str(archivo) if como_str else archivo
    respuesta = administrador_service.actualizar_imagen_perfil(f"  {admin.id_administrador}  ", ruta)

    assert isinstance(respuesta, Estado204)
    assert administrador_dao.obtener_admin_por_id(admin.id_administrador).otd.imagen_perfil == contenido


@pytest.mark.parametrize(
    ("id_admin", "tipo_ruta", "detalle_esperado"),
    [
        pytest.param("   ", "valida", "El ID de administrador no puede estar vacío", id="id_vacio"),
        pytest.param("AD_GP_1234", "vacia", "La ruta de la imagen no puede estar vacía", id="ruta_vacia"),
        pytest.param("AD_GP_1234", "inexistente", "El archivo de imagen especificado no existe", id="archivo_inexistente"),
        pytest.param("AD_GP_1234", "directorio", "El archivo de imagen especificado no existe", id="es_directorio"),
        pytest.param(
            "AD_GP_1234",
            "extension_invalida",
            "Formato de imagen no válido. Use .png, .jpg, .jpeg o .webp",
            id="extension_invalida",
        ),
        pytest.param("AD_GP_1234", "archivo_vacio", "El archivo de imagen está vacío", id="archivo_vacio"),
    ],
)
def test_actualizar_imagen_perfil_validaciones_422(
    administrador_service: AdministradorService,
    tmp_path: Path,
    id_admin: str,
    tipo_ruta: str,
    detalle_esperado: str,
):
    if tipo_ruta == "vacia":
        ruta: Path | str = "   "
    elif tipo_ruta == "inexistente":
        ruta = tmp_path / "no_existe.png"
    elif tipo_ruta == "directorio":
        ruta = tmp_path / "carpeta.png"
        ruta.mkdir()
    elif tipo_ruta == "extension_invalida":
        ruta = tmp_path / "foto.gif"
        ruta.write_bytes(b"datos")
    elif tipo_ruta == "archivo_vacio":
        ruta = tmp_path / "vacio.png"
        ruta.write_bytes(b"")
    else:
        ruta = tmp_path / "valida.png"
        ruta.write_bytes(b"datos")

    respuesta = administrador_service.actualizar_imagen_perfil(id_admin, ruta)

    assert isinstance(respuesta, Estado422)
    assert respuesta.detalle == detalle_esperado


def test_actualizar_imagen_perfil_error_lectura_500(
    administrador_service: AdministradorService,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    archivo = tmp_path / "nueva.jpg"
    archivo.write_bytes(b"bytes_jpg")

    monkeypatch.setattr(Path, "read_bytes", lambda _self: (_ for _ in ()).throw(PermissionError("sin permiso")))
    assert isinstance(administrador_service.actualizar_imagen_perfil("AD_GP_1234", archivo), Estado500)
