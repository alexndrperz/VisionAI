"""Pruebas del comando que resetea los registros."""

import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

import main
from src.empleado import Empleado
from src.ponche import Ponche
from src.repositorio_sqlite import RepositorioSqlite

SIEMPRE = datetime(2000, 1, 1), datetime(2100, 1, 1)


class TestReinicio(unittest.TestCase):
    """Usa una carpeta temporal, nunca los datos reales."""

    @classmethod
    def setUpClass(cls) -> None:
        """Crea la aplicación que necesitan las ventanas."""
        cls.aplicacion = QApplication.instance() or main.crear_aplicacion()

    def setUp(self) -> None:
        """Prepara un empleado con rostro, dos ponches y una clave."""
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name)
        self.contexto = main.crear_contexto(self.carpeta)
        datos = self.contexto.repositorio
        ana = Empleado(datos.guardar_empleado(Empleado(None, "1", "Ana", "")), "1", "Ana", "")
        datos.guardar_huellas(ana.numero, [np.ones(128, np.float32)])
        for hora, tipo in ((8, "Entrada"), (16, "Salida")):
            datos.guardar_ponche(Ponche(None, ana, datetime(2026, 1, 5, hora), tipo, "Rostro", anulado=hora == 16))
        self.contexto.clave.crear("1234")

    def ejecutar(self, confirmar: bool, clave: str = "") -> int:
        """Ejecuta el comando respondiendo a sus ventanas."""

        def responder_clave() -> None:
            """Escribe la clave y cancela si la rechaza."""
            dialogo = QApplication.activeModalWidget()
            dialogo._campo.setText(clave)
            dialogo.boton.click()
            if dialogo.isVisible():
                dialogo.reject()

        def responder() -> None:
            """Pulsa el botón de la confirmación."""
            botones = {boton.text(): boton for boton in QApplication.activeModalWidget().buttons()}
            if confirmar:
                QTimer.singleShot(200, responder_clave)
            botones["Borrar ponches" if confirmar else "Cancelar"].click()

        QTimer.singleShot(200, responder)
        with patch("src.reinicio_registros.QMessageBox.information"), patch("main.QMessageBox.critical"):
            return main.resetear(self.contexto, self.carpeta)

    def contar(self, ruta: Path) -> tuple[int, int, int]:
        """Cuenta empleados, huellas y ponches de una base de datos."""
        datos = RepositorioSqlite(ruta)
        try:
            return len(datos.listar_empleados()), len(datos.listar_huellas()), len(datos.listar_ponches(*SIEMPRE))
        finally:
            datos.cerrar()

    def test_borra_solo_ponches_y_deja_copia(self) -> None:
        """Con la clave correcta borra todo, incluso lo anulado, y la copia conserva lo anterior."""
        self.assertEqual(self.ejecutar(True, "1234"), 0)
        self.assertEqual(self.contar(self.carpeta / "asistencia.db"), (1, 1, 0))
        copias = list((self.carpeta / "respaldos").glob("*.db"))
        self.assertEqual([self.contar(copia) for copia in copias], [(1, 1, 2)])

    def test_cancelar_o_fallar_la_clave_no_borra(self) -> None:
        """Sin confirmación no cambia nada."""
        self.assertEqual(self.ejecutar(False), 1)
        self.contexto = main.crear_contexto(self.carpeta)
        self.contexto.clave.crear("1234")
        self.assertEqual(self.ejecutar(True, "9999"), 1)
        self.assertEqual(self.contar(self.carpeta / "asistencia.db"), (1, 1, 2))

    def test_si_la_copia_falla_no_borra(self) -> None:
        """La copia es requisito para borrar."""
        with patch.object(RepositorioSqlite, "respaldar", side_effect=sqlite3.OperationalError("disco lleno")):
            self.assertEqual(self.ejecutar(True, "1234"), 1)
        self.assertEqual(self.contar(self.carpeta / "asistencia.db"), (1, 1, 2))


if __name__ == "__main__":
    unittest.main()
