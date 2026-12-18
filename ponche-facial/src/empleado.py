"""Datos de un empleado."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Empleado:
    """Persona que puede ponchar; el número es None hasta que se guarda."""

    numero: int | None
    codigo: str
    nombre: str
    departamento: str
    activo: bool = True
    tiene_rostro: bool = False
