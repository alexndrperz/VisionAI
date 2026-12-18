"""Aspecto visual de la aplicación."""

from PySide6.QtGui import QColor, QFont


class Estilo:
    """Colores neutros, un único acento y hoja de estilos."""

    TEXTO = QColor("#1c2430")
    SECUNDARIO = QColor("#5b6573")
    BORDE = QColor("#dde1e7")
    PANEL = QColor("#ffffff")
    VACIO = QColor("#eef1f5")
    ACENTO = QColor("#1f4f8f")

    HOJA = """
        * { font-family: "Segoe UI"; font-size: 14px; color: #1c2430; }
        QMainWindow, QDialog, QMessageBox, QStackedWidget, QWidget#pagina { background: #f5f6f8; }
        QFrame#panel { background: white; border: 1px solid #dde1e7; border-radius: 6px; }
        QLabel { background: transparent; border: none; }
        QLabel#titulo { font-size: 22px; font-weight: 600; }
        QLabel#seccion { font-weight: 600; }
        QLabel#secundario { color: #5b6573; }
        QLabel#error { color: #a32020; }
        QLabel#reloj { font-size: 52px; font-weight: 600; }
        QLabel#valor { font-size: 28px; font-weight: 600; }

        QFrame#menu { background: #1c2430; border: none; }
        QFrame#menu QLabel { color: white; font-size: 15px; font-weight: 600; }
        QFrame#menu QPushButton { background: transparent; color: #c5ccd6; border: none; border-radius: 4px;
                                  text-align: left; padding: 0 12px; min-height: 38px; }
        QFrame#menu QPushButton:hover { background: #2a3443; color: white; }
        QFrame#menu QPushButton:checked { background: #34435a; color: white; font-weight: 600; }
        QFrame#menu QPushButton:focus { border: 1px solid #8fa3bd; }
        QFrame#menu QPushButton:checked:focus { border: none; }

        QPushButton { background: white; border: 1px solid #c3c9d2; border-radius: 4px; padding: 0 16px; min-height: 34px; }
        QPushButton:hover { background: #eef1f5; }
        QPushButton:focus { border: 1px solid #1f4f8f; }
        QPushButton:disabled { color: #9aa3af; border-color: #dde1e7; }
        QPushButton#principal { background: #1f4f8f; border-color: #1f4f8f; color: white; font-weight: 600; }
        QPushButton#principal:hover { background: #183f73; }
        QPushButton#principal:disabled { background: #c3c9d2; border-color: #c3c9d2; color: white; }

        QTableWidget { background: white; border: 1px solid #dde1e7; border-radius: 6px; gridline-color: transparent;
                       selection-background-color: #e3ebf5; selection-color: #1c2430; outline: none; }
        QTableWidget::item { padding: 6px 7px; border-bottom: 1px solid #eef1f5; }
        QHeaderView::section { background: white; color: #5b6573; border: none; border-bottom: 1px solid #dde1e7;
                               padding: 8px 10px; text-align: left; }
        QLineEdit, QComboBox, QDateEdit, QTimeEdit { background: white; border: 1px solid #c3c9d2; border-radius: 4px;
                                         padding: 0 8px; min-height: 32px; }
        QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus { border-color: #1f4f8f; }
        QComboBox::drop-down, QDateEdit::drop-down { border: none; width: 28px; }
        QComboBox QAbstractItemView { background: white; selection-background-color: #e3ebf5; selection-color: #1c2430; }
        QProgressBar { background: #dde1e7; border: none; border-radius: 3px; max-height: 6px; min-height: 6px; }
        QProgressBar::chunk { background: #1f4f8f; border-radius: 3px; }
        QScrollBar:vertical { background: transparent; width: 10px; margin: 0; }
        QScrollBar::handle:vertical { background: #c3c9d2; border-radius: 5px; min-height: 40px; }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
        QToolTip { background: #1c2430; color: white; border: none; padding: 5px; }
    """

    @staticmethod
    def fuente(pixeles: int, destacada: bool = False) -> QFont:
        """Crea la letra para los textos que se dibujan a mano."""
        letra = QFont("Segoe UI")
        letra.setPixelSize(pixeles)
        letra.setWeight(QFont.Weight.DemiBold if destacada else QFont.Weight.Normal)
        return letra
