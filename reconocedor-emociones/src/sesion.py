"""Mediciones de una sesión de análisis."""

from dataclasses import dataclass
from datetime import datetime

import numpy as np

from src.clasificador_emociones import ClasificadorEmociones


@dataclass(frozen=True)
class Sesion:
    """Promedio de los rostros en cada instante; una fila NaN indica que no había ninguno."""

    inicio: datetime
    fuente: str
    rostros_maximos: int
    segundos: np.ndarray
    probabilidades: np.ndarray

    @property
    def hay_rostros(self) -> bool:
        """Indica si se midió algún rostro."""
        return bool(self._con_rostro.any())

    @property
    def duracion(self) -> float:
        """Segundos transcurridos hasta la última medición."""
        return float(self.segundos[-1]) if len(self.segundos) else 0.0

    @property
    def promedio(self) -> np.ndarray:
        """Probabilidad media de cada emoción mientras hubo rostros."""
        return self.probabilidades[self._con_rostro].mean(axis=0)

    @property
    def predominante(self) -> str:
        """Emoción con mayor probabilidad media."""
        return ClasificadorEmociones.EMOCIONES[int(self.promedio.argmax())]

    @property
    def presencia(self) -> float:
        """Fracción de las mediciones en que había algún rostro."""
        return float(self._con_rostro.mean())

    @property
    def _con_rostro(self) -> np.ndarray:
        """Marca las mediciones que tienen rostro."""
        return ~np.isnan(self.probabilidades[:, 0])

    @staticmethod
    def formatear_duracion(segundos: float) -> str:
        """Escribe una duración como horas, minutos y segundos."""
        minutos, resto = divmod(int(segundos), 60)
        horas, minutos = divmod(minutos, 60)
        return f"{horas}:{minutos:02}:{resto:02}" if horas else f"{minutos}:{resto:02}"
