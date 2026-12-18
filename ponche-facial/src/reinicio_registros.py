"""Borrado de todos los ponches."""

from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import QMessageBox

from src.contexto import Contexto
from src.dialogo_clave import DialogoClave


class ReinicioRegistros:
    """Pide confirmación y clave, guarda una copia y borra los ponches."""

    TITULO = "Resetear registros"

    def __init__(self, contexto: Contexto, carpeta: Path) -> None:
        """Recibe los datos y la carpeta donde se guardan las copias."""
        self._contexto, self._carpeta = contexto, carpeta / "respaldos"

    def ejecutar(self) -> bool:
        """Hace todo el proceso; indica si se borraron los ponches."""
        if not self._confirmar() or not self._autorizar():
            return False
        cantidad, copia = self.borrar()
        QMessageBox.information(None, self.TITULO, f"Ponches borrados, {cantidad}.\n\nLa copia anterior está en\n{copia}")
        return True

    def borrar(self) -> tuple[int, Path]:
        """Guarda la copia y solo después borra; devuelve la cantidad y la ruta de la copia."""
        self._carpeta.mkdir(parents=True, exist_ok=True)
        marca = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        copia = self._carpeta / f"asistencia_{marca}.db"
        self._contexto.repositorio.respaldar(str(copia))
        return self._contexto.repositorio.borrar_ponches(), copia

    def _confirmar(self) -> bool:
        """Explica qué se borra; cancelar es la opción por defecto."""
        pregunta = "Se borrarán todos los ponches. Los empleados, sus rostros y los ajustes se conservan.\n\nAntes se guardará una copia."
        dialogo = QMessageBox(QMessageBox.Icon.Warning, self.TITULO, pregunta)
        aceptar = dialogo.addButton("Borrar ponches", QMessageBox.ButtonRole.DestructiveRole)
        dialogo.setDefaultButton(dialogo.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole))
        dialogo.exec()
        return dialogo.clickedButton() is aceptar

    def _autorizar(self) -> bool:
        """Pide la clave de administrador si ya se creó una."""
        clave = self._contexto.clave
        return not clave.existe or bool(DialogoClave(None, clave, crear=False).exec())
