"""Punto de entrada del analizador de expresiones faciales."""

import sys
from pathlib import Path

from PySide6.QtCore import QStandardPaths, Qt
from PySide6.QtWidgets import QApplication

from src.analizador import Analizador
from src.estilo import Estilo
from src.ventana_principal import VentanaPrincipal

RAIZ = Path(__file__).resolve().parent


def crear_aplicacion() -> QApplication:
    """Prepara la aplicación con su nombre y su aspecto."""
    aplicacion = QApplication(sys.argv)
    aplicacion.setApplicationName("AnalizadorExpresiones")
    aplicacion.setStyle("Fusion")
    aplicacion.styleHints().setColorScheme(Qt.ColorScheme.Light)
    aplicacion.setStyleSheet(Estilo.HOJA)
    return aplicacion


def main() -> int:
    """Abre la ventana y devuelve el código de salida."""
    aplicacion = crear_aplicacion()
    datos = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    ventana = VentanaPrincipal(Analizador(RAIZ / "modelos"), datos)
    ventana.show()
    return aplicacion.exec()


if __name__ == "__main__":
    sys.exit(main())
