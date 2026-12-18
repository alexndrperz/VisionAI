"""Resultado del análisis de un rostro."""

from dataclasses import dataclass

import numpy as np

from src.clasificador_emociones import ClasificadorEmociones
from src.rostro import Rostro


@dataclass(frozen=True)
class Resultado:
    """Un rostro junto a la probabilidad de cada emoción."""

    rostro: Rostro
    probabilidades: np.ndarray

    @property
    def emocion(self) -> str:
        """Nombre de la emoción más probable."""
        return ClasificadorEmociones.EMOCIONES[int(self.probabilidades.argmax())]

    @property
    def confianza(self) -> float:
        """Probabilidad de la emoción dominante."""
        return float(self.probabilidades.max())
