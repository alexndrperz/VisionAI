"""Pruebas del solapamiento y del suavizado temporal."""

import unittest

import numpy as np

from src.resultado import Resultado
from src.rostro import Rostro
from src.suavizador import Suavizador


def crear(izquierda: int, emocion: int) -> Resultado:
    """Crea un resultado de 100 por 100 con una emoción segura."""
    return Resultado(Rostro(izquierda, 0, 100, 100), np.eye(8)[emocion])


class TestSuavizador(unittest.TestCase):
    """Comprueba el seguimiento de rostros entre fotogramas."""

    def test_solapamiento(self) -> None:
        """El mismo rostro da 1, separados da 0 y desplazado a la mitad da 1/3."""
        base = Rostro(0, 0, 100, 100)
        self.assertEqual(base.solapamiento(base), 1)
        self.assertEqual(base.solapamiento(Rostro(200, 200, 100, 100)), 0)
        self.assertAlmostEqual(base.solapamiento(Rostro(50, 0, 100, 100)), 1 / 3)

    def test_un_fotograma_aislado_no_cambia_la_emocion(self) -> None:
        """Un error puntual se absorbe, pero un cambio sostenido se refleja."""
        suavizador = Suavizador()
        suavizador.suavizar([crear(0, 4)])
        self.assertEqual(suavizador.suavizar([crear(2, 0)])[0].emocion, "Felicidad")
        self.assertEqual(suavizador.suavizar([crear(2, 0)])[0].emocion, "Enojo")

    def test_no_mezcla_personas_distintas(self) -> None:
        """Dos rostros separados conservan su emoción aunque cambie el orden."""
        suavizador = Suavizador()
        suavizador.suavizar([crear(0, 4), crear(500, 6)])
        finales = suavizador.suavizar([crear(500, 6), crear(0, 4)])
        self.assertEqual([final.emocion for final in finales], ["Tristeza", "Felicidad"])
        self.assertAlmostEqual(finales[0].confianza, 1)


if __name__ == "__main__":
    unittest.main()
