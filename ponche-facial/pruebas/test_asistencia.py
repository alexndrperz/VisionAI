"""Pruebas del almacenamiento, las reglas de asistencia y la clave."""

import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from src.ajustes import Ajustes
from src.clave_administrador import ClaveAdministrador
from src.empleado import Empleado
from src.jornada import Jornada
from src.ponche import Ponche
from src.repositorio_sqlite import RepositorioSqlite
from src.servicio_asistencia import ServicioAsistencia

LUNES = datetime(2026, 1, 5, 8, 0)


class TestAsistencia(unittest.TestCase):
    """Usa una base de datos temporal con una empleada."""

    def setUp(self) -> None:
        """Crea la base de datos."""
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name)
        self.repositorio = RepositorioSqlite(self.carpeta / "datos.db")
        self.addCleanup(self.repositorio.cerrar)
        self.servicio = ServicioAsistencia(self.repositorio)
        numero = self.repositorio.guardar_empleado(Empleado(None, "E1", "Ana Núñez", "Ventas"))
        self.ana = Empleado(numero, "E1", "Ana Núñez", "Ventas")

    def ponchar(self, *horas: float) -> list[str]:
        """Poncha a las horas indicadas desde el lunes a las ocho."""
        return [self.servicio.ponchar(self.ana, LUNES + timedelta(hours=hora)).tipo for hora in horas]

    def jornadas(self) -> list[Jornada]:
        """Calcula todas las jornadas."""
        return Jornada.calcular(self.repositorio.listar_ponches(LUNES - timedelta(days=9), LUNES + timedelta(days=9)))

    def test_alterna_entrada_y_salida(self) -> None:
        """Mañana y tarde suman, y al día siguiente toca entrada."""
        self.assertEqual(self.ponchar(0, 4, 5, 9, 24), ["Entrada", "Salida", "Entrada", "Salida", "Entrada"])
        jornadas = self.jornadas()
        self.assertEqual(sum((una.horas for una in jornadas), timedelta()), timedelta(hours=8))
        self.assertEqual(jornadas[-1].estado, "Sin salida")

    def test_turno_de_noche_y_olvido(self) -> None:
        """Un turno puede pasar de medianoche; una salida olvidada no bloquea el día siguiente."""
        self.assertEqual(self.ponchar(14, 22), ["Entrada", "Salida"])
        self.assertEqual(self.ponchar(38, 62), ["Entrada", "Entrada"])
        self.assertEqual([una.estado for una in self.jornadas()], ["Completa", "Sin salida", "Sin salida"])

    def test_anular_y_restaurar(self) -> None:
        """Un ponche anulado no cuenta, pero se conserva."""
        self.ponchar(0)
        numero = self.servicio.ponchar(self.ana, LUNES + timedelta(hours=8)).numero
        self.repositorio.anular_ponche(numero, True)
        self.assertEqual(self.jornadas()[0].estado, "Sin salida")
        self.assertEqual(len(self.repositorio.listar_ponches(LUNES, LUNES + timedelta(days=1))), 2)
        self.repositorio.anular_ponche(numero, False)
        self.assertEqual(self.jornadas()[0].horas, timedelta(hours=8))

    def test_evita_repetidos(self) -> None:
        """Durante un minuto no se puede volver a ponchar."""
        self.ponchar(0)
        self.assertTrue(self.servicio.es_reciente(self.ana.numero, LUNES + timedelta(seconds=59)))
        self.assertFalse(self.servicio.es_reciente(self.ana.numero, LUNES + timedelta(seconds=60)))

    def test_correccion_manual(self) -> None:
        """Exige motivo y una hora que ya haya pasado."""
        with self.assertRaises(ValueError):
            self.servicio.ponchar_a_mano(self.ana, LUNES, Ponche.ENTRADA, "  ")
        with self.assertRaises(ValueError):
            self.servicio.ponchar_a_mano(self.ana, datetime.now() + timedelta(hours=1), Ponche.ENTRADA, "olvido")
        self.assertEqual(self.servicio.ponchar_a_mano(self.ana, LUNES, Ponche.ENTRADA, "olvido").origen, "Manual")

    def test_empleados_y_huellas(self) -> None:
        """El código es único y solo cuentan las huellas de activos."""
        with self.assertRaises(ValueError):
            self.repositorio.guardar_empleado(Empleado(None, "e1", "Otra", ""))
        huella = np.arange(128, dtype=np.float32)
        self.repositorio.guardar_huellas(self.ana.numero, [huella, huella])
        self.assertTrue(self.repositorio.listar_empleados()[0].tiene_rostro)
        np.testing.assert_array_equal(self.repositorio.listar_huellas()[1][1], huella)
        self.repositorio.guardar_empleado(Empleado(self.ana.numero, "E1", "Ana Núñez", "Ventas", activo=False))
        self.assertEqual(self.repositorio.listar_huellas(), [])

    def test_respaldo(self) -> None:
        """La copia contiene los mismos datos."""
        self.ponchar(0)
        self.repositorio.respaldar(str(self.carpeta / "copia.db"))
        copia = RepositorioSqlite(self.carpeta / "copia.db")
        self.addCleanup(copia.cerrar)
        self.assertEqual(copia.ultimo_ponche(self.ana.numero, LUNES).momento, LUNES)

    def test_clave(self) -> None:
        """No se guarda en claro y se bloquea tras varios fallos."""
        clave = ClaveAdministrador("")
        clave.crear("secreta")
        self.assertNotIn("secreta", clave.guardada)
        clave.comprobar("secreta")
        for _ in range(ClaveAdministrador.INTENTOS):
            with self.assertRaisesRegex(ValueError, "no es correcta"):
                clave.comprobar("otra")
        with self.assertRaisesRegex(ValueError, "Espera"):
            clave.comprobar("secreta")

    def test_ajustes(self) -> None:
        """Se conservan, y un archivo dañado no se ignora porque contiene la clave."""
        ruta = self.carpeta / "ajustes.json"
        Ajustes(camara=2, clave="abc").guardar(ruta)
        self.assertEqual(Ajustes.cargar(ruta), Ajustes(camara=2, clave="abc"))
        ruta.write_text("{roto", encoding="utf-8")
        with self.assertRaises(ValueError):
            Ajustes.cargar(ruta)


if __name__ == "__main__":
    unittest.main()
