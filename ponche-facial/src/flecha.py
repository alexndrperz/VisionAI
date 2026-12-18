"""Flecha de los campos desplegables."""

from PySide6.QtCore import QPointF
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QWidget

from src.estilo import Estilo


class Flecha:
    """Dibuja la flecha que la hoja de estilos no puede pintar."""

    @staticmethod
    def pintar(campo: QWidget) -> None:
        """Pinta la flecha en el extremo derecho de un campo."""
        pintor = QPainter(campo)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        pintor.setPen(QPen(Estilo.SECUNDARIO, 1.6))
        centro = QPointF(campo.width() - 17, campo.height() / 2)
        pintor.drawPolyline([centro + QPointF(-4, -2), centro + QPointF(0, 2), centro + QPointF(4, -2)])
        pintor.end()
