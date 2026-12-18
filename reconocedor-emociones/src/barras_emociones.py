"""Elemento de pantalla con la probabilidad de cada emoción."""

import numpy as np
from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainter, QPaintEvent
from PySide6.QtWidgets import QWidget

from src.graficas import Graficas


class BarrasEmociones(QWidget):
    """Muestra ocho barras horizontales."""

    def __init__(self) -> None:
        """Empieza sin valores."""
        super().__init__()
        self.setFixedHeight(8 * 27)
        self._valores: np.ndarray | None = None

    def mostrar(self, valores: np.ndarray | None) -> None:
        """Cambia los valores; None deja las barras vacías."""
        self._valores = valores
        self.update()

    def paintEvent(self, _: QPaintEvent) -> None:
        """Dibuja las barras."""
        pintor = QPainter(self)
        Graficas.barras(pintor, QRectF(self.rect()), self._valores)
        pintor.end()
