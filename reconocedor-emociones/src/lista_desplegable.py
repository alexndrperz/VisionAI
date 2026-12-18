"""Lista desplegable con el aspecto de la aplicación."""

from PySide6.QtCore import QPointF
from PySide6.QtGui import QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import QComboBox

from src.estilo import Estilo


class ListaDesplegable(QComboBox):
    """Dibuja su propia flecha, que la hoja de estilos no puede pintar."""

    def paintEvent(self, evento: QPaintEvent) -> None:
        """Añade la flecha al dibujo normal."""
        super().paintEvent(evento)
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        pintor.setPen(QPen(Estilo.SECUNDARIO, 1.6))
        centro = QPointF(self.width() - 17, self.height() / 2)
        pintor.drawPolyline([centro + QPointF(-4, -2), centro + QPointF(0, 2), centro + QPointF(4, -2)])
        pintor.end()
