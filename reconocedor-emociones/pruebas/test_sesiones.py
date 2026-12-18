"""Pruebas de las sesiones, su almacenamiento y sus gráficas."""

import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

import numpy as np

from src.ajustes import Ajustes
from src.almacen_sesiones import AlmacenSesiones
from src.exportador_csv import ExportadorCsv
from src.graficas import Graficas
from src.sesion import Sesion


def crear_sesion() -> Sesion:
    """Crea 4 segundos de felicidad, 4 sin rostro y 2 de tristeza."""
    segundos = np.arange(50) * 0.2
    valores = np.full((50, 8), np.nan)
    valores[:20], valores[40:] = np.eye(8)[4], np.eye(8)[6]
    return Sesion(datetime(2026, 1, 2, 3, 4), "prueba", 2, segundos, valores)


class TestSesiones(unittest.TestCase):
    """Comprueba que las mediciones se resumen y conservan bien."""

    def setUp(self) -> None:
        """Prepara una carpeta temporal y una sesión."""
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta, self.sesion = Path(temporal.name), crear_sesion()

    def test_el_resumen_ignora_los_huecos(self) -> None:
        """Los instantes sin rostro no cuentan en el promedio."""
        self.assertEqual(self.sesion.predominante, "Felicidad")
        self.assertAlmostEqual(self.sesion.promedio[4], 2 / 3)
        self.assertAlmostEqual(self.sesion.presencia, 0.6)

    def test_guardar_leer_y_eliminar(self) -> None:
        """Una sesión se recupera igual y desaparece al eliminarla."""
        almacen = AlmacenSesiones(self.carpeta / "historial.db")
        self.addCleanup(almacen.cerrar)
        numero = almacen.guardar(self.sesion)
        leida = almacen.leer(numero)
        np.testing.assert_allclose(leida.probabilidades, self.sesion.probabilidades)
        self.assertEqual((leida.inicio, leida.fuente), (self.sesion.inicio, self.sesion.fuente))
        self.assertEqual(almacen.listar()[0][4], "Felicidad")
        almacen.eliminar(numero)
        self.assertEqual(almacen.listar(), [])

    def test_el_mapa_respeta_los_tiempos_y_los_huecos(self) -> None:
        """Cada tramo del mapa muestra lo que ocurrió en ese momento."""
        columnas = Graficas.agrupar(self.sesion.segundos, self.sesion.probabilidades, 0, 10)
        self.assertEqual((columnas[60, 4], columnas[280, 6]), (1, 1))
        self.assertTrue(np.isnan(columnas[180]).all())
        recientes = Graficas.agrupar(self.sesion.segundos, self.sesion.probabilidades, -50, 10)
        self.assertTrue(np.isnan(recientes[:245]).all())
        self.assertEqual(recientes[260, 4], 1)

    def test_el_csv_tiene_una_fila_por_medicion(self) -> None:
        """Los huecos quedan como celdas vacías."""
        ruta = self.carpeta / "datos.csv"
        ExportadorCsv.exportar(self.sesion, ruta)
        with ruta.open(encoding="utf-8-sig", newline="") as archivo:
            filas = list(csv.reader(archivo))
        self.assertEqual(len(filas), 51)
        self.assertEqual((filas[1][5], filas[30][5]), ("1.0000", ""))

    def test_los_ajustes_resisten_un_archivo_danado(self) -> None:
        """Los ajustes se conservan; un archivo roto vuelve a los de fábrica."""
        ruta = self.carpeta / "ajustes.json"
        Ajustes(camara=2, organizacion="Ñandú").guardar(ruta)
        self.assertEqual(Ajustes.cargar(ruta), Ajustes(camara=2, organizacion="Ñandú"))
        ruta.write_text("{roto", encoding="utf-8")
        self.assertEqual(Ajustes.cargar(ruta), Ajustes())


if __name__ == "__main__":
    unittest.main()
