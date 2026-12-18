"""Punto de entrada del control de asistencia."""

import argparse
import sqlite3
import sys
from pathlib import Path

from PySide6.QtCore import QLocale, QStandardPaths, Qt
from PySide6.QtWidgets import QApplication, QMessageBox

from src.ajustes import Ajustes
from src.contexto import Contexto
from src.estilo import Estilo
from src.reinicio_registros import ReinicioRegistros
from src.repositorio_sqlite import RepositorioSqlite
from src.ventana_principal import VentanaPrincipal

RAIZ = Path(__file__).resolve().parent


def leer_argumentos() -> argparse.Namespace:
    """Define y lee las opciones de la línea de comandos."""
    parser = argparse.ArgumentParser(description="Control de asistencia por reconocimiento facial.")
    parser.add_argument("--resetear-registros", action="store_true",
                        help="borra todos los ponches, tras guardar una copia, y termina sin abrir la aplicación")
    return parser.parse_args()


def crear_aplicacion() -> QApplication:
    """Prepara la aplicación con su nombre, idioma y aspecto."""
    QLocale.setDefault(QLocale(QLocale.Language.Spanish))
    aplicacion = QApplication(sys.argv[:1])
    aplicacion.setApplicationName("ControlAsistencia")
    aplicacion.setStyle("Fusion")
    aplicacion.styleHints().setColorScheme(Qt.ColorScheme.Light)
    aplicacion.setStyleSheet(Estilo.HOJA)
    return aplicacion


def crear_contexto(carpeta: Path) -> Contexto:
    """Abre los datos; para usar otra base de datos, cambia aquí el repositorio."""
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta_ajustes = carpeta / "ajustes.json"
    ajustes = Ajustes.cargar(ruta_ajustes)
    return Contexto(RepositorioSqlite(carpeta / "asistencia.db"), ajustes, ruta_ajustes, RAIZ / "modelos")


def resetear(contexto: Contexto, carpeta: Path) -> int:
    """Borra los ponches y devuelve el código de salida; 1 si se canceló o falló."""
    try:
        return 0 if ReinicioRegistros(contexto, carpeta).ejecutar() else 1
    except (OSError, sqlite3.Error) as error:
        QMessageBox.critical(None, ReinicioRegistros.TITULO, f"No se borró ningún ponche.\n\nDetalle. {error}")
        return 1
    finally:
        contexto.cerrar()


def abrir_ventana(aplicacion: QApplication, contexto: Contexto) -> int:
    """Muestra la aplicación hasta que se cierra."""
    ventana = VentanaPrincipal(contexto)
    ventana.show()
    if contexto.ajustes.camara_al_abrir:
        ventana.paginas["Ponche"].alternar()
    return aplicacion.exec()


def main() -> int:
    """Ejecuta la acción pedida y devuelve el código de salida."""
    args = leer_argumentos()
    aplicacion = crear_aplicacion()
    carpeta = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    try:
        contexto = crear_contexto(carpeta)
    except (OSError, ValueError, sqlite3.Error) as error:
        mensaje = f"No se pudieron abrir los datos de {carpeta}.\nRestaura una copia o avisa a soporte.\n\nDetalle. {error}"
        QMessageBox.critical(None, VentanaPrincipal.NOMBRE, mensaje)
        return 1
    return resetear(contexto, carpeta) if args.resetear_registros else abrir_ventana(aplicacion, contexto)


if __name__ == "__main__":
    sys.exit(main())
