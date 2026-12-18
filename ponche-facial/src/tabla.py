"""Tabla de solo lectura."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QAbstractItemView, QHeaderView, QTableWidget, QTableWidgetItem

from src.estilo import Estilo


class Tabla(QTableWidget):
    """Muestra filas de texto y recuerda el dato de cada una."""

    def __init__(self, columnas: tuple[str, ...], ancha: int) -> None:
        """Recibe los títulos y la columna que ocupa el espacio sobrante."""
        super().__init__()
        self._datos: list[object] = []
        self.verticalHeader().hide()
        self.verticalHeader().setDefaultSectionSize(38)
        self.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)
        self.horizontalHeader().setHighlightSections(False)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.cambiar_columnas(columnas, ancha)

    @property
    def elegido(self) -> object | None:
        """Dato de la fila seleccionada."""
        filas = self.selectionModel().selectedRows()
        return self._datos[filas[0].row()] if filas else None

    def cambiar_columnas(self, columnas: tuple[str, ...], ancha: int) -> None:
        """Vacía la tabla y cambia sus títulos."""
        self.mostrar([])
        self.setColumnCount(len(columnas))
        self.setHorizontalHeaderLabels(columnas)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.horizontalHeader().setSectionResizeMode(ancha, QHeaderView.ResizeMode.Stretch)

    def mostrar(self, filas: list[tuple[object, tuple[str, ...], bool]]) -> None:
        """Muestra filas dadas como dato, textos y si se ven atenuadas; avisa una vez del cambio de selección."""
        self.blockSignals(True)
        self.clearSelection()
        self._datos = [dato for dato, _, _ in filas]
        self.setRowCount(len(filas))
        for numero, (_, textos, atenuada) in enumerate(filas):
            for columna, texto in enumerate(textos):
                celda = QTableWidgetItem(texto)
                celda.setForeground(Estilo.SECUNDARIO if atenuada else Estilo.TEXTO)
                self.setItem(numero, columna, celda)
        self.blockSignals(False)
        self.itemSelectionChanged.emit()
