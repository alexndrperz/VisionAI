"""Campo de fecha con calendario."""

from datetime import date

from PySide6.QtCore import QDate
from PySide6.QtGui import QPaintEvent
from PySide6.QtWidgets import QDateEdit

from src.flecha import Flecha


class CampoFecha(QDateEdit):
    """Fecha en formato día/mes/año que no admite días futuros."""

    def __init__(self, inicial: date) -> None:
        """Empieza en la fecha indicada."""
        super().__init__(QDate(inicial))
        self.setCalendarPopup(True)
        self.setDisplayFormat("dd/MM/yyyy")
        self.setMaximumDate(QDate.currentDate())

    @property
    def fecha(self) -> date:
        """Fecha elegida."""
        return self.date().toPython()

    def paintEvent(self, evento: QPaintEvent) -> None:
        """Añade la flecha al dibujo normal."""
        super().paintEvent(evento)
        Flecha.pintar(self)
