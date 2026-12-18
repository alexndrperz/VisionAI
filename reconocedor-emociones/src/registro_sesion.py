"""Acumulación de mediciones mientras dura una sesión."""

import time
from datetime import datetime

import numpy as np

from src.clasificador_emociones import ClasificadorEmociones
from src.resultado import Resultado
from src.sesion import Sesion


class RegistroSesion:
    """Guarda en memoria hasta cinco mediciones por segundo."""

    INTERVALO = 0.2

    def __init__(self, fuente: str) -> None:
        """Empieza a contar el tiempo."""
        self._fuente, self._inicio = fuente, datetime.now()
        self._reloj = time.perf_counter()
        self._rostros_maximos = 0
        self._segundos: list[float] = []
        self._filas: list[np.ndarray] = []

    @property
    def transcurrido(self) -> float:
        """Segundos desde que empezó la sesión."""
        return time.perf_counter() - self._reloj

    @staticmethod
    def promediar(resultados: list[Resultado]) -> np.ndarray:
        """Promedia los rostros de un instante; NaN si no hay ninguno."""
        if not resultados:
            return np.full(len(ClasificadorEmociones.EMOCIONES), np.nan)
        return np.mean([resultado.probabilidades for resultado in resultados], axis=0)

    def agregar(self, resultados: list[Resultado]) -> None:
        """Añade una medición si ya pasó el intervalo."""
        self._rostros_maximos = max(self._rostros_maximos, len(resultados))
        ahora = self.transcurrido
        if self._segundos and ahora - self._segundos[-1] < self.INTERVALO:
            return
        self._segundos.append(ahora)
        self._filas.append(self.promediar(resultados))

    def ultimos(self, segundos: float) -> tuple[np.ndarray, np.ndarray]:
        """Devuelve las mediciones recientes."""
        cantidad = int(segundos / self.INTERVALO) + 1
        return np.array(self._segundos[-cantidad:]), self._matriz(self._filas[-cantidad:])

    def cerrar(self) -> Sesion:
        """Entrega la sesión completa."""
        return Sesion(self._inicio, self._fuente, self._rostros_maximos, np.array(self._segundos), self._matriz(self._filas))

    @staticmethod
    def _matriz(filas: list[np.ndarray]) -> np.ndarray:
        """Une las filas, también cuando no hay ninguna."""
        return np.array(filas).reshape(-1, len(ClasificadorEmociones.EMOCIONES))
