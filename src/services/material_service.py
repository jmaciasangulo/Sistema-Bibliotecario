"""Módulo que aloja la clase MaterialService"""

import uuid

from core.decoradores import inmutable
from data.material_dao import MaterialDAO
from models.material import Material
from models.respuestas import (
    Estado200,
    Estado422,
    Respuesta,
)

CANTIDAD_MINIMA_REGISTRO: int = 1


@inmutable("material_dao")
class MaterialService:
    """Clase MaterialService, encargada de la lógica de negocio de los materiales"""

    def __init__(self, material_dao: MaterialDAO) -> None:
        """Inicializa el servicio de materiales con sus dependencias"""
        self.material_dao = material_dao

    @staticmethod
    def _es_entero_valido(valor: object) -> bool:
        """Valida si un valor es un entero estricto (excluyendo bool)"""
        return isinstance(valor, int) and not isinstance(valor, bool)

    @staticmethod
    def _generar_id_unico() -> str:
        """Genera un identificador único UUIDv4 para el material"""
        return str(uuid.uuid4())

    def registrar_material(
        self,
        titulo: str,
        autor: str,
        tipo: str,
        cantidad_total: int,
    ) -> Respuesta:
        """Valida los datos y registra un nuevo material en la base de datos"""
        titulo_limpio = titulo.strip()
        autor_limpio = autor.strip()
        tipo_limpio = tipo.strip()

        if not titulo_limpio:
            return Estado422("El título no puede estar vacío")
        if not autor_limpio:
            return Estado422("El autor no puede estar vacío")
        if not tipo_limpio:
            return Estado422("El tipo de material no puede estar vacío")

        if not self._es_entero_valido(cantidad_total):
            return Estado422("La cantidad total debe ser un número entero")
        if cantidad_total < CANTIDAD_MINIMA_REGISTRO:
            return Estado422(
                f"La cantidad total debe ser al menos {CANTIDAD_MINIMA_REGISTRO}"
            )

        nuevo_material = Material(
            id_material=self._generar_id_unico(),
            titulo=titulo_limpio,
            autor=autor_limpio,
            tipo=tipo_limpio,
            cantidad_total=cantidad_total,
            cantidad_disponible=cantidad_total,
        )

        return self.material_dao.crear_material(nuevo_material)

    def obtener_material_por_id(self, id_material: str) -> Respuesta:
        """Obtiene un material buscando por su ID"""
        id_limpio = id_material.strip()

        if not id_limpio:
            return Estado422("El ID de material no puede estar vacío")

        return self.material_dao.obtener_material_por_id(id_limpio)

    def obtener_materiales(self, solo_disponibles: bool = False) -> Respuesta:
        """Obtiene todos los materiales registrados o solo los disponibles"""
        return self.material_dao.obtener_todos_los_materiales(
            solo_disponibles=solo_disponibles
        )

    def buscar_materiales(self, termino: str) -> Respuesta:
        """Busca materiales por coincidencia parcial en título, autor o tipo"""
        termino_limpio = termino.strip()

        if not termino_limpio:
            return Estado422("El término de búsqueda no puede estar vacío")

        return self.material_dao.buscar_materiales(termino_limpio)

    def actualizar_material(
        self,
        id_material: str,
        titulo: str,
        autor: str,
        tipo: str,
        cantidad_total: int,
        cantidad_disponible: int,
    ) -> Respuesta:
        """Valida los datos y actualiza la información de un material existente"""
        id_limpio = id_material.strip()
        titulo_limpio = titulo.strip()
        autor_limpio = autor.strip()
        tipo_limpio = tipo.strip()

        if not id_limpio:
            return Estado422("El ID de material no puede estar vacío")
        if not titulo_limpio:
            return Estado422("El título no puede estar vacío")
        if not autor_limpio:
            return Estado422("El autor no puede estar vacío")
        if not tipo_limpio:
            return Estado422("El tipo de material no puede estar vacío")

        if not self._es_entero_valido(cantidad_total):
            return Estado422("La cantidad total debe ser un número entero")
        if cantidad_total < 0:
            return Estado422("La cantidad total no puede ser negativa")

        if not self._es_entero_valido(cantidad_disponible):
            return Estado422("La cantidad disponible debe ser un número entero")
        if cantidad_disponible < 0:
            return Estado422("La cantidad disponible no puede ser negativa")
        if cantidad_disponible > cantidad_total:
            return Estado422(
                "La cantidad disponible no puede ser mayor que la cantidad total"
            )

        material_actualizado = Material(
            id_material=id_limpio,
            titulo=titulo_limpio,
            autor=autor_limpio,
            tipo=tipo_limpio,
            cantidad_total=cantidad_total,
            cantidad_disponible=cantidad_disponible,
        )

        return self.material_dao.actualizar_material(material_actualizado)

    def actualizar_cantidad_disponible(
        self,
        id_material: str,
        cantidad_disponible: int,
    ) -> Respuesta:
        """Valida y actualiza la cantidad disponible de un material"""
        id_limpio = id_material.strip()

        if not id_limpio:
            return Estado422("El ID de material no puede estar vacío")
        if not self._es_entero_valido(cantidad_disponible):
            return Estado422("La cantidad disponible debe ser un número entero")
        if cantidad_disponible < 0:
            return Estado422("La cantidad disponible no puede ser negativa")

        respuesta_existente = self.material_dao.obtener_material_por_id(id_limpio)
        if not isinstance(respuesta_existente, Estado200):
            return respuesta_existente

        material_actual: Material = respuesta_existente.otd
        if cantidad_disponible > material_actual.cantidad_total:
            return Estado422(
                "La cantidad disponible no puede ser mayor que la cantidad total"
            )

        return self.material_dao.actualizar_cantidad_disponible(
            id_limpio, cantidad_disponible
        )

    def eliminar_material(self, id_material: str) -> Respuesta:
        """Elimina un material de la base de datos"""
        id_limpio = id_material.strip()

        if not id_limpio:
            return Estado422("El ID de material no puede estar vacío")

        return self.material_dao.eliminar_material(id_limpio)
