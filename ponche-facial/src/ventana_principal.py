"""Ventana de la aplicación."""

from PySide6.QtGui import QCloseEvent, QKeySequence, QShortcut
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget

from src.contexto import Contexto
from src.dialogo_clave import DialogoClave
from src.pagina_ajustes import PaginaAjustes
from src.pagina_ayuda import PaginaAyuda
from src.pagina_empleados import PaginaEmpleados
from src.pagina_ponche import PaginaPonche
from src.pagina_registros import PaginaRegistros


class VentanaPrincipal(QMainWindow):
    """Reúne las páginas y protege las de administración."""

    NOMBRE = "Control de asistencia"
    PROTEGIDAS = ("Empleados", "Registros", "Ajustes")

    def __init__(self, contexto: Contexto) -> None:
        """Construye la ventana en la página de ponche."""
        super().__init__()
        self._contexto, self._desbloqueada = contexto, False
        self._vistas, self._grupo = QStackedWidget(), QButtonGroup(self)
        self.paginas = {
            "Ponche": PaginaPonche(contexto),
            "Empleados": PaginaEmpleados(contexto),
            "Registros": PaginaRegistros(contexto),
            "Ajustes": PaginaAjustes(contexto),
            "Ayuda": PaginaAyuda(),
        }
        self._construir()

    def _construir(self) -> None:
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
        nombre.setContentsMargins(12, 0, 0, 18)
        columna.addWidget(nombre)
        for numero, titulo in enumerate(self.paginas):
            self._vistas.addWidget(self.paginas[titulo])
            columna.addWidget(self._crear_enlace(numero, titulo))
        columna.addStretch(1)
        QShortcut(QKeySequence("F1"), self, lambda: self.ir_a("Ayuda"))
        centro = QWidget()
        fila = QHBoxLayout(centro)
        fila.setContentsMargins(0, 0, 0, 0)
        fila.setSpacing(0)
        fila.addWidget(menu)
        fila.addWidget(self._vistas, 1)
        self.setCentralWidget(centro)
        self._marcar("Ponche")

    def _crear_enlace(self, numero: int, titulo: str) -> QPushButton:
        """Crea una entrada del menú con su atajo."""
        enlace = QPushButton(titulo)
        enlace.setCheckable(True)
        protegida = ", requiere clave" if titulo in self.PROTEGIDAS else ""
        enlace.setToolTip(f"Ctrl+{numero + 1}{protegida}")
        enlace.clicked.connect(lambda _=False: self.ir_a(titulo))
        QShortcut(QKeySequence(f"Ctrl+{numero + 1}"), self, lambda: self.ir_a(titulo))
        self._grupo.addButton(enlace, numero)
        return enlace

    def ir_a(self, titulo: str) -> None:
        """Cambia de página; pide la clave si está protegida y la vuelve a exigir al regresar a Ponche."""
        destino, actual = self.paginas[titulo], self._vistas.currentWidget()
        if destino is actual or (titulo in self.PROTEGIDAS and not self._autorizar()):
            self._marcar(next(nombre for nombre, pagina in self.paginas.items() if pagina is actual))
            return
        if titulo == "Ponche":
            self._desbloqueada = False
        actual.salir()
        self._vistas.setCurrentWidget(destino)
        self._marcar(titulo)
        destino.entrar()

    def _autorizar(self) -> bool:
        """Pide la clave, o crearla la primera vez."""
        if self._desbloqueada:
            return True
        crear = not self._contexto.clave.existe
        self._desbloqueada = bool(DialogoClave(self, self._contexto.clave, crear).exec())
        if self._desbloqueada and crear:
            self._contexto.guardar_ajustes()
        return self._desbloqueada

    def _marcar(self, titulo: str) -> None:
        """Señala la página actual en el menú."""
        boton = self._grupo.button(list(self.paginas).index(titulo))
        boton.setChecked(True)
        boton.setFocus()

    def closeEvent(self, evento: QCloseEvent) -> None:
        """Guarda lo pendiente, apaga la cámara y cierra los datos."""
        self._vistas.currentWidget().salir()
        self._contexto.cerrar()
        evento.accept()
