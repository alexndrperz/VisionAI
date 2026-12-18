"""Lista desplegable con el aspecto de la aplicación."""

from PySide6.QtGui import QPaintEvent
from PySide6.QtWidgets import QComboBox

from src.flecha import Flecha


class ListaDesplegable(QComboBox):
    """Desplegable que dibuja su propia flecha."""

    def paintEvent(self, evento: QPaintEvent) -> None:
        """Añade la flecha al dibujo normal."""
        super().paintEvent(evento)
        Flecha.pintar(self)
