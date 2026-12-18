"""Pruebas del proceso de ponche, del registro del rostro y de la identificación."""

import unittest

import numpy as np

from src.fase import Fase
from src.flujo_ponche import FlujoPonche
from src.identificador import Identificador
from src.lectura import Lectura
from src.registro_rostro import RegistroRostro
from src.rostro import Rostro


def leer(empleado: int | None, giro: float = 0.0, ancho: float = 200, izquierda: float = 300) -> Lectura:
    """Crea una lectura con la orientación indicada."""
    centro = izquierda + ancho / 2
    ojos = (centro - 40, 200, centro + 40, 200)
    deteccion = [izquierda, 100, ancho, ancho * 1.2, *ojos, centro + giro * 80, 240, 0, 0, 0, 0, 0.9]
    return Lectura(Rostro(np.array(deteccion, dtype=np.float32)), np.eye(128, dtype=np.float32)[0], empleado)


class TestFlujo(unittest.TestCase):
    """Recorre el proceso con lecturas simuladas."""

    def setUp(self) -> None:
        """Prepara un flujo que siempre pide girar a la izquierda."""
        self.recientes: set[int] = set()
        self.flujo = FlujoPonche(self.recientes.__contains__, elegir_lado=lambda: -1)
        self.ahora = 0.0

    def pasar(self, *lecturas: Lectura, veces: int = 1, pausa: float = 0.05) -> Fase:
        """Procesa el mismo fotograma varias veces y devuelve la última fase."""
        for _ in range(veces):
            self.ahora += pausa
            paso = self.flujo.procesar(list(lecturas), self.ahora)
        return paso.fase

    def test_recorrido_completo(self) -> None:
        """Identificar, girar y volver registra una sola vez."""
        self.assertEqual(self.pasar(leer(7), veces=3), Fase.IDENTIFICANDO)
        self.assertEqual(self.pasar(leer(7)), Fase.GIRAR)
        self.assertEqual(self.pasar(leer(None, -0.5)), Fase.VOLVER)
        self.assertEqual(self.pasar(leer(7), veces=4), Fase.LISTO)
        self.assertEqual(self.pasar(leer(7)), Fase.IDENTIFICANDO)

    def test_una_foto_quieta_o_el_lado_contrario_no_ponchan(self) -> None:
        """Sin el giro pedido nunca se llega al final."""
        fases = {self.pasar(leer(7, giro)) for _ in range(300) for giro in (0.0, 0.5)}
        self.assertNotIn(Fase.VOLVER, fases)
        self.assertNotIn(Fase.LISTO, fases)

    def test_cambiar_de_persona_tras_el_giro_cancela(self) -> None:
        """Quien termina debe ser quien empezó."""
        self.pasar(leer(7), veces=4)
        self.pasar(leer(None, -0.5))
        self.assertEqual(self.pasar(leer(8)), Fase.IDENTIFICANDO)

    def test_avisos(self) -> None:
        """Cada impedimento tiene su propia fase."""
        self.assertEqual(self.pasar(leer(7, ancho=60)), Fase.LEJOS)
        self.assertEqual(self.pasar(leer(7), leer(8, izquierda=700)), Fase.VARIOS)
        self.assertEqual(self.pasar(leer(None), veces=12), Fase.DESCONOCIDO)
        self.recientes.add(7)
        self.assertEqual(self.pasar(leer(7), veces=4), Fase.RECIENTE)

    def test_perder_el_rostro(self) -> None:
        """Una pérdida breve se tolera y una larga empieza de nuevo."""
        self.pasar(leer(7), veces=4)
        self.assertEqual(self.pasar(), Fase.GIRAR)
        self.assertEqual(self.pasar(pausa=2), Fase.SIN_ROSTRO)

    def test_el_giro_tiene_plazo(self) -> None:
        """Pasado el plazo hay que identificarse otra vez."""
        self.pasar(leer(7), veces=4)
        self.assertEqual(self.pasar(leer(7), pausa=11), Fase.IDENTIFICANDO)

    def test_registro_guiado(self) -> None:
        """Solo captura cada gesto cuando corresponde."""
        registro = RegistroRostro(pausa=0)
        for giro in (0, 0.25, 0, 0, 0.25, -0.25, 0):
            registro.procesar([leer(None, giro)], 1)
        self.assertEqual(len(registro.huellas), 4)
        self.assertEqual(registro.procesar([leer(3, 0.25)], 1), "Rostro capturado")
        self.assertEqual(registro.reconocidos, {3})

    def test_identificador_prefiere_no_responder(self) -> None:
        """No identifica si el parecido es bajo o si dos personas empatan."""
        base = np.eye(128, dtype=np.float32)
        identificador = Identificador(0.45)
        self.assertIsNone(identificador.identificar(base[0]))
        identificador.cargar([(1, base[0]), (1, base[1]), (2, base[2])])
        self.assertEqual(identificador.identificar(base[1]), 1)
        self.assertIsNone(identificador.identificar(base[3]))
        self.assertIsNone(identificador.identificar((base[0] + base[2]) / np.sqrt(2)))


if __name__ == "__main__":
    unittest.main()
