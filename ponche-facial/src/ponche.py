"""Registro de una entrada o una salida."""

from dataclasses import dataclass
from datetime import datetime

from src.empleado import Empleado


@dataclass(frozen=True)
class Ponche:
    """Marca de un empleado; nunca se borra, solo se anula."""

    ENTRADA = "Entrada"
    SALIDA = "Salida"

    numero: int | None
    empleado: Empleado
    momento: datetime
    tipo: str
    origen: str
    nota: str = ""
    anulado: bool = False
