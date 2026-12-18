"""Base de las ventanas de diálogo."""

from PySide6.QtWidgets import QDialog, QHBoxLayout, QVBoxLayout, QWidget

from src.componentes import Componentes


class Dialogo(QDialog):
    """Ventana con contenido, un renglón para errores y los botones Cancelar y aceptar."""

    def __init__(self, padre: QWidget, titulo: str, accion: str) -> None:
        """Recibe el título y el texto del botón principal."""
        super().__init__(padre)
        self.setWindowTitle(titulo)
        self.setMinimumWidth(440)
        self.cuerpo = QVBoxLayout()
        self.cuerpo.setSpacing(12)
        self._error = Componentes.texto("", "error")
        self._error.setWordWrap(True)
        self.boton = Componentes.boton(accion, self._intentar, "", accion, principal=True)
        self.boton.setDefault(True)
        cancelar = Componentes.boton("Cancelar", self.reject, "", "Cierra sin guardar (Esc)")
        cancelar.setAutoDefault(False)
        pie = QHBoxLayout()
        pie.setSpacing(8)
        pie.addStretch(1)
        pie.addWidget(cancelar)
        pie.addWidget(self.boton)
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 20, 24, 20)
        columna.setSpacing(14)
        columna.addLayout(self.cuerpo, 1)
        columna.addWidget(self._error)
        columna.addLayout(pie)

    def confirmar(self) -> None:
        """Valida y guarda; lanza ValueError con la explicación si algo falta."""

    def avisar(self, mensaje: str) -> None:
        """Muestra un error sin cerrar la ventana."""
        self._error.setText(mensaje)

    def _intentar(self) -> None:
        """Cierra solo si todo es correcto."""
        try:
            self.confirmar()
        except ValueError as error:
            self.avisar(str(error))
        else:
            self.accept()
