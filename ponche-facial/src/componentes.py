"""Piezas comunes de las páginas."""

from collections.abc import Callable

from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class Componentes:
    """Crea elementos con el mismo aspecto en toda la aplicación."""

    @staticmethod
    def texto(contenido: str, tipo: str = "") -> QLabel:
        """Crea un texto; el tipo es un nombre de la hoja de estilos."""
        etiqueta = QLabel(contenido)
        etiqueta.setObjectName(tipo)
        return etiqueta

    @staticmethod
    def boton(contenido: str, accion: Callable[[], None], atajo: str, ayuda: str, principal: bool = False) -> QPushButton:
        """Crea un botón con su acción, su atajo y una ayuda emergente."""
        boton = QPushButton(contenido)
        boton.setObjectName("principal" if principal else "")
        boton.clicked.connect(lambda _=False: accion())
        boton.setToolTip(f"{ayuda} ({atajo})" if atajo else ayuda)
        if atajo:
            QShortcut(QKeySequence(atajo), boton, boton.click)
        return boton

    @staticmethod
    def panel(*contenido: QWidget) -> QFrame:
        """Agrupa elementos en un recuadro, de arriba abajo."""
        marco = QFrame()
        marco.setObjectName("panel")
        columna = QVBoxLayout(marco)
        columna.setContentsMargins(18, 14, 18, 14)
        columna.setSpacing(8)
        for elemento in contenido:
            columna.addWidget(elemento)
        return marco

    @classmethod
    def cabecera(cls, titulo: str, *acciones: QWidget) -> QHBoxLayout:
        """Crea la fila superior de una página, con las acciones a la derecha."""
        fila = QHBoxLayout()
        fila.setSpacing(8)
        fila.addWidget(cls.texto(titulo, "titulo"), 1)
        for accion in acciones:
            fila.addWidget(accion)
        return fila
