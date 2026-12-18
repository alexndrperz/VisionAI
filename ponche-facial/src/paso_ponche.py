"""Situación del proceso de ponche en un instante."""

from dataclasses import dataclass

from src.fase import Fase


@dataclass(frozen=True)
class PasoPonche:
    """Fase actual, con el empleado y el lado hacia el que debe girar (-1 izquierda, 1 derecha)."""

    fase: Fase
    empleado_id: int | None = None
    lado: int = 0
