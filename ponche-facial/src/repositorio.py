"""Contrato de almacenamiento."""

from abc import ABC, abstractmethod
from datetime import datetime

import numpy as np

from src.empleado import Empleado
from src.ponche import Ponche


class Repositorio(ABC):
    """Todo lo que el sistema pide a la base de datos; para cambiarla basta con otra implementación."""

    @abstractmethod
    def guardar_empleado(self, empleado: Empleado) -> int:
        """Crea o actualiza un empleado y devuelve su número; ValueError si el código ya existe."""

    @abstractmethod
    def listar_empleados(self) -> list[Empleado]:
        """Devuelve todos los empleados por nombre."""

    @abstractmethod
    def guardar_huellas(self, empleado: int, huellas: list[np.ndarray]) -> None:
        """Sustituye las huellas de un empleado; una lista vacía las borra."""

    @abstractmethod
    def listar_huellas(self) -> list[tuple[int, np.ndarray]]:
        """Devuelve las huellas de los empleados activos."""

    @abstractmethod
    def guardar_ponche(self, ponche: Ponche) -> int:
        """Añade un ponche y devuelve su número."""

    @abstractmethod
    def anular_ponche(self, numero: int, anulado: bool) -> None:
        """Anula o restaura un ponche."""

    @abstractmethod
    def listar_ponches(self, desde: datetime, hasta: datetime) -> list[Ponche]:
        """Devuelve los ponches con desde <= momento < hasta, del más antiguo al más reciente."""

    @abstractmethod
    def ultimo_ponche(self, empleado: int, hasta: datetime) -> Ponche | None:
        """Devuelve el último ponche válido de un empleado hasta un momento, incluido."""

    @abstractmethod
    def borrar_ponches(self) -> int:
        """Borra todos los ponches, también los anulados, y devuelve cuántos había."""

    @abstractmethod
    def respaldar(self, ruta: str) -> None:
        """Guarda una copia completa de los datos."""

    @abstractmethod
    def cerrar(self) -> None:
        """Libera la conexión."""
