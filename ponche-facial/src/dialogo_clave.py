"""Ventana para crear o pedir la clave de administrador."""

from PySide6.QtWidgets import QFormLayout, QLineEdit, QWidget

from src.clave_administrador import ClaveAdministrador
from src.componentes import Componentes
from src.dialogo import Dialogo


class DialogoClave(Dialogo):
    """Pide la clave una vez, o dos si se está creando."""

    def __init__(self, padre: QWidget, clave: ClaveAdministrador, crear: bool) -> None:
        """Construye la ventana en el modo indicado."""
        super().__init__(padre, "Administración", "Crear clave" if crear else "Entrar")
        self._clave, self._crear = clave, crear
        explicacion = (
            "Crea una clave para proteger los empleados, los registros y los ajustes. Guárdala bien, no se puede recuperar."
            if crear else "Escribe la clave de administrador para continuar."
        )
        texto = Componentes.texto(explicacion)
        texto.setWordWrap(True)
        self._campo, self._repetido = self._crear_campo(), self._crear_campo()
        formulario = QFormLayout()
        formulario.setSpacing(12)
        formulario.addRow("Clave", self._campo)
        if crear:
            formulario.addRow("Repetir clave", self._repetido)
        self.cuerpo.addWidget(texto)
        self.cuerpo.addLayout(formulario)
        self._campo.setFocus()

    @staticmethod
    def _crear_campo() -> QLineEdit:
        """Crea un campo que oculta lo escrito."""
        campo = QLineEdit()
        campo.setEchoMode(QLineEdit.EchoMode.Password)
        return campo

    def confirmar(self) -> None:
        """Crea la clave o comprueba la escrita."""
        if not self._crear:
            self._clave.comprobar(self._campo.text())
            return
        if self._campo.text() != self._repetido.text():
            raise ValueError("Las dos claves no coinciden.")
        self._clave.crear(self._campo.text())
