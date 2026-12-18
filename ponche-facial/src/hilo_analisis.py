"""Análisis en segundo plano del fotograma más reciente."""

from threading import Condition

import numpy as np
from PySide6.QtCore import QThread, Signal

from src.analizador import Analizador


class HiloAnalisis(QThread):
    """Analiza lo último que llega y descarta lo atrasado, para no acumular retraso."""

    lecturas_listas = Signal(int, object)  # turno, lecturas

    def __init__(self, analizador: Analizador, turno: int) -> None:
        """El turno permite descartar resultados de una cámara ya cerrada."""
        super().__init__()
        self._analizador, self._turno = analizador, turno
        self._aviso = Condition()
        self._pendiente: np.ndarray | None = None
        self._activo = True

    def proponer(self, cuadro: np.ndarray) -> None:
        """Deja un fotograma para analizar, en lugar del que estuviera esperando."""
        with self._aviso:
            self._pendiente = cuadro
            self._aviso.notify()

    def detener(self) -> None:
        """Termina el hilo y espera a que suelte el analizador."""
        with self._aviso:
            self._activo = False
            self._aviso.notify()
        self.wait()

    def run(self) -> None:
        """Analiza fotogramas hasta que se detiene."""
        while (cuadro := self._esperar()) is not None:
            self.lecturas_listas.emit(self._turno, self._analizador.analizar(cuadro))

    def _esperar(self) -> np.ndarray | None:
        """Espera un fotograma; devuelve None cuando hay que terminar."""
        with self._aviso:
            self._aviso.wait_for(lambda: self._pendiente is not None or not self._activo)
            cuadro, self._pendiente = self._pendiente, None
            return cuadro if self._activo else None
