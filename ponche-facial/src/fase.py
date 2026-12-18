"""Momentos del proceso de ponche."""

from enum import Enum, auto


class Fase(Enum):
    """Situaciones por las que pasa quien va a ponchar."""

    SIN_ROSTRO = auto()
    VARIOS = auto()
    LEJOS = auto()
    IDENTIFICANDO = auto()
    DESCONOCIDO = auto()
    RECIENTE = auto()
    GIRAR = auto()
    VOLVER = auto()
    LISTO = auto()
