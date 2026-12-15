"""Módulo que aloja la clase PrestamoService"""

from datetime import date, timedelta
import uuid

from core.decoradores import inmutable
from data.administrador_dao import AdministradorDAO
from data.material_dao import MaterialDAO
from data.prestamo_dao import PrestamoDAO
from data.usuario_dao import UsuarioDAO
from models.material import Material
from models.prestamo import Prestamo
from models.respuestas import (
    Estado200,
    Estado201,
    Estado204,
    Estado404,
    Estado422,
    Respuesta,
)
from models.usuario import Usuario

DIAS_PRESTAMO_DEFECTO: int = 7
DIAS_PRESTAMO_MINIMO: int = 1
MAX_PRESTAMOS_ACTIVOS_USUARIO: int = 3
ESTADOS_VALIDOS: frozenset[str] = frozenset({"activo", "devuelto", "vencido"})


@inmutable("prestamo_dao", "usuario_dao", "material_dao", "administrador_dao")
class PrestamoService:
    """Clase PrestamoService, encargada de la lógica de negocio de los préstamos"""

    def __init__(
        self,
        prestamo_dao: PrestamoDAO,
        usuario_dao: UsuarioDAO,
        material_dao: MaterialDAO,
        administrador_dao: AdministradorDAO,
    ) -> None:
        """Inicializa el servicio de préstamos con sus dependencias"""
        self.prestamo_dao = prestamo_dao
        self.usuario_dao = usuario_dao
        self.material_dao = material_dao
        self.administrador_dao = administrador_dao

    @staticmethod
    def _es_entero_valido(valor: object) -> bool:
        """Valida si un valor es un entero estricto (excluyendo bool)"""
        return isinstance(valor, int) and not isinstance(valor, bool)

    @staticmethod
    def _generar_id_unico() -> str:
        """Genera un identificador único UUIDv4 para el préstamo"""
        return str(uuid.uuid4())

    def registrar_prestamo(
        self,
        id_usuario: str,
        id_material: str,
        id_administrador: str,
        dias_prestamo: int = DIAS_PRESTAMO_DEFECTO,
    ) -> Respuesta:
        """Valida las reglas de negocio, registra un préstamo y actualiza disponibilidad"""
        id_usuario_limpio = id_usuario.strip()
        id_material_limpio = id_material.strip()
        id_admin_limpio = id_administrador.strip()

        if not id_usuario_limpio:
            return Estado422("El ID de usuario no puede estar vacío")
        if not id_material_limpio:
            return Estado422("El ID de material no puede estar vacío")
        if not id_admin_limpio:
            return Estado422("El ID de administrador no puede estar vacío")

        if not self._es_entero_valido(dias_prestamo):
            return Estado422("Los días de préstamo deben ser un número entero")
        if dias_prestamo < DIAS_PRESTAMO_MINIMO:
            return Estado422(
                f"Los días de préstamo deben ser al menos {DIAS_PRESTAMO_MINIMO}"
            )

        respuesta_admin = self.administrador_dao.obtener_admin_por_id(id_admin_limpio)
        if not isinstance(respuesta_admin, Estado200):
            return respuesta_admin

        respuesta_usuario = self.usuario_dao.obtener_usuario_por_id(id_usuario_limpio)
        if not isinstance(respuesta_usuario, Estado200):
            return respuesta_usuario

        usuario: Usuario = respuesta_usuario.otd
        if not usuario.activo:
            return Estado422(
                "El usuario está inactivo y no puede solicitar préstamos"
            )

        respuesta_material = self.material_dao.obtener_material_por_id(
            id_material_limpio
        )
        if not isinstance(respuesta_material, Estado200):
            return respuesta_material

        material: Material = respuesta_material.otd
        if material.cantidad_disponible < 1:
            return Estado422("No hay ejemplares disponibles de este material")

        respuesta_activos = self.prestamo_dao.obtener_prestamos_por_usuario(
            id_usuario_limpio, solo_activos=True
        )
        if isinstance(respuesta_activos, Estado200):
            prestamos_activos: list[Prestamo] = respuesta_activos.otd
            if len(prestamos_activos) >= MAX_PRESTAMOS_ACTIVOS_USUARIO:
                return Estado422(
                    f"El usuario ya alcanzó el límite máximo de "
                    f"{MAX_PRESTAMOS_ACTIVOS_USUARIO} préstamos activos"
                )
            if any(p.id_material == id_material_limpio for p in prestamos_activos):
                return Estado422(
                    "El usuario ya tiene un préstamo activo de este material"
                )
        elif not isinstance(respuesta_activos, Estado404):
            return respuesta_activos

        hoy = date.today()
        nuevo_prestamo = Prestamo(
            id_prestamo=self._generar_id_unico(),
            id_usuario=id_usuario_limpio,
            id_material=id_material_limpio,
            id_administrador=id_admin_limpio,
            fecha_prestamo=hoy.isoformat(),
            fecha_limite=(hoy + timedelta(days=dias_prestamo)).isoformat(),
            fecha_devolucion=None,
            estado="activo",
        )

        respuesta_creacion = self.prestamo_dao.crear_prestamo(nuevo_prestamo)
        if not isinstance(respuesta_creacion, Estado201):
            return respuesta_creacion

        respuesta_stock = self.material_dao.actualizar_cantidad_disponible(
            id_material_limpio, material.cantidad_disponible - 1
        )
        if not isinstance(respuesta_stock, Estado204):
            return respuesta_stock

        return respuesta_creacion

    def registrar_devolucion(self, id_prestamo: str) -> Respuesta:
        """Registra la devolución de un préstamo y restituye la disponibilidad del material"""
        id_limpio = id_prestamo.strip()

        if not id_limpio:
            return Estado422("El ID de préstamo no puede estar vacío")

        respuesta_prestamo = self.prestamo_dao.obtener_prestamo_por_id(id_limpio)
        if not isinstance(respuesta_prestamo, Estado200):
            return respuesta_prestamo

        prestamo: Prestamo = respuesta_prestamo.otd
        if prestamo.estado == "devuelto":
            return Estado422("El préstamo ya fue devuelto")

        respuesta_devolucion = self.prestamo_dao.registrar_devolucion(
            id_limpio, date.today().isoformat()
        )
        if not isinstance(respuesta_devolucion, Estado204):
            return respuesta_devolucion

        respuesta_material = self.material_dao.obtener_material_por_id(
            prestamo.id_material
        )
        if isinstance(respuesta_material, Estado200):
            material: Material = respuesta_material.otd
            if material.cantidad_disponible < material.cantidad_total:
                respuesta_stock = self.material_dao.actualizar_cantidad_disponible(
                    material.id_material, material.cantidad_disponible + 1
                )
                if not isinstance(respuesta_stock, Estado204):
                    return respuesta_stock

        return respuesta_devolucion

    def marcar_prestamo_vencido(self, id_prestamo: str) -> Respuesta:
        """Marca un préstamo activo como vencido"""
        id_limpio = id_prestamo.strip()

        if not id_limpio:
            return Estado422("El ID de préstamo no puede estar vacío")

        respuesta_prestamo = self.prestamo_dao.obtener_prestamo_por_id(id_limpio)
        if not isinstance(respuesta_prestamo, Estado200):
            return respuesta_prestamo

        prestamo: Prestamo = respuesta_prestamo.otd
        if prestamo.estado == "devuelto":
            return Estado422("No se puede marcar como vencido un préstamo ya devuelto")
        if prestamo.estado == "vencido":
            return Estado422("El préstamo ya está marcado como vencido")

        return self.prestamo_dao.actualizar_estado_prestamo(id_limpio, "vencido")

    def obtener_prestamo_por_id(self, id_prestamo: str) -> Respuesta:
        """Obtiene un préstamo buscando por su ID"""
        id_limpio = id_prestamo.strip()

        if not id_limpio:
            return Estado422("El ID de préstamo no puede estar vacío")

        return self.prestamo_dao.obtener_prestamo_por_id(id_limpio)

    def obtener_prestamos(self, estado: str | None = None) -> Respuesta:
        """Obtiene todos los préstamos registrados o filtrados por estado"""
        if estado is not None:
            estado_limpio = estado.strip().lower()
            if estado_limpio not in ESTADOS_VALIDOS:
                return Estado422(
                    "Estado no válido. Use 'activo', 'devuelto' o 'vencido'"
                )
            return self.prestamo_dao.obtener_todos_los_prestamos(estado=estado_limpio)

        return self.prestamo_dao.obtener_todos_los_prestamos()

    def obtener_prestamos_por_usuario(
        self, id_usuario: str, solo_activos: bool = False
    ) -> Respuesta:
        """Obtiene los préstamos registrados de un usuario"""
        id_limpio = id_usuario.strip()

        if not id_limpio:
            return Estado422("El ID de usuario no puede estar vacío")

        return self.prestamo_dao.obtener_prestamos_por_usuario(
            id_limpio, solo_activos=solo_activos
        )

    def obtener_prestamos_por_material(
        self, id_material: str, solo_activos: bool = False
    ) -> Respuesta:
        """Obtiene los préstamos registrados de un material"""
        id_limpio = id_material.strip()

        if not id_limpio:
            return Estado422("El ID de material no puede estar vacío")

        return self.prestamo_dao.obtener_prestamos_por_material(
            id_limpio, solo_activos=solo_activos
        )
