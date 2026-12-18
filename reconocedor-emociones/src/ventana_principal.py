"""Ventana de la aplicación."""

from pathlib import Path

from PySide6.QtGui import QCloseEvent, QKeySequence, QShortcut
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget

from src.ajustes import Ajustes
from src.almacen_sesiones import AlmacenSesiones
from src.analizador import Analizador
from src.controlador_analisis import ControladorAnalisis
from src.pagina_ajustes import PaginaAjustes
from src.pagina_ayuda import PaginaAyuda
from src.pagina_en_vivo import PaginaEnVivo
from src.pagina_historial import PaginaHistorial


class VentanaPrincipal(QMainWindow):
    """Reúne las páginas y el menú lateral."""

    NOMBRE = "Analizador de expresiones"

    def __init__(self, analizador: Analizador, carpeta_datos: Path) -> None:
        """Abre los datos guardados y construye la ventana."""
        super().__init__()
        carpeta_datos.mkdir(parents=True, exist_ok=True)
        ruta_ajustes = carpeta_datos / "ajustes.json"
        ajustes = Ajustes.cargar(ruta_ajustes)
        self._almacen = AlmacenSesiones(carpeta_datos / "historial.db")
        self.en_vivo = PaginaEnVivo(ControladorAnalisis(analizador), self._almacen, ajustes)
        self.historial = PaginaHistorial(self._almacen, ajustes)
        self.en_vivo.sesion_guardada.connect(self.historial.recargar)
        self._paginas, self._grupo = QStackedWidget(), QButtonGroup(self)
        self._construir({
            "Análisis en vivo": self.en_vivo,
            "Historial": self.historial,
            "Ajustes": PaginaAjustes(ajustes, ruta_ajustes),
            "Ayuda": PaginaAyuda(),
        })

    def _construir(self, paginas: dict[str, QWidget]) -> None:
        """Coloca el menú y las páginas."""
        self.setWindowTitle(self.NOMBRE)
        self.resize(1280, 800)
        menu = QFrame()
        menu.setObjectName("menu")
        menu.setFixedWidth(210)
        columna = QVBoxLayout(menu)
        columna.setContentsMargins(12, 22, 12, 16)
        columna.setSpacing(4)
        nombre = QLabel(self.NOMBRE)
        nombre.setWordWrap(True)
        nombre.setContentsMargins(12, 0, 0, 18)
        columna.addWidget(nombre)
        for numero, (titulo, pagina) in enumerate(paginas.items()):
            self._paginas.addWidget(pagina)
            columna.addWidget(self._crear_enlace(numero, titulo))
        columna.addStretch(1)
        QShortcut(QKeySequence("F1"), self, lambda: self.ir_a(len(paginas) - 1))
        centro = QWidget()
        fila = QHBoxLayout(centro)
        fila.setContentsMargins(0, 0, 0, 0)
        fila.setSpacing(0)
        fila.addWidget(menu)
        fila.addWidget(self._paginas, 1)
        self.setCentralWidget(centro)
        self.ir_a(0)

    def _crear_enlace(self, numero: int, titulo: str) -> QPushButton:
        """Crea una entrada del menú con su atajo."""
        enlace = QPushButton(titulo)
        enlace.setCheckable(True)
        enlace.setToolTip(f"Ctrl+{numero + 1}")
        enlace.clicked.connect(lambda _=False: self.ir_a(numero))
        QShortcut(QKeySequence(f"Ctrl+{numero + 1}"), self, lambda: self.ir_a(numero))
        self._grupo.addButton(enlace, numero)
        return enlace

    def ir_a(self, numero: int) -> None:
        """Muestra una página y marca su entrada en el menú."""
        self._grupo.button(numero).setChecked(True)
        self._grupo.button(numero).setFocus()
        self._paginas.setCurrentIndex(numero)

    def closeEvent(self, evento: QCloseEvent) -> None:
        """Guarda la sesión en curso y libera la cámara antes de cerrar."""
        self.en_vivo.detener()
        self._almacen.cerrar()
        evento.accept()
