"""Rostro localizado en una imagen."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Rostro:
    """Detección de YuNet, en píxeles: recuadro, cinco puntos (ojos, nariz y boca) y seguridad."""

    deteccion: np.ndarray

    @property
    def recuadro(self) -> tuple[float, float, float, float]:
        """Izquierda, arriba, ancho y alto."""
        return tuple(float(valor) for valor in self.deteccion[:4])

    @property
    def ancho(self) -> float:
        """Ancho del rostro."""
        return float(self.deteccion[2])

    @property
    def area(self) -> float:
        """Superficie del recuadro."""
        return float(self.deteccion[2] * self.deteccion[3])

    @property
    def giro(self) -> float:
        """Orientación: cerca de 0 de frente, negativa hacia la izquierda de la imagen y positiva hacia la derecha."""
        ojo_a, ojo_b, nariz = self.deteccion[4:10].reshape(3, 2)
        eje = ojo_b - ojo_a
        return float(np.dot(nariz - (ojo_a + ojo_b) / 2, eje) / max(float(np.dot(eje, eje)), 1.0))

    def solapamiento(self, otro: "Rostro") -> float:
        """Devuelve la intersección sobre la unión (0 a 1) con otro rostro."""
        izquierda, arriba, ancho, alto = self.recuadro
        otra_izquierda, otro_arriba, otro_ancho, otro_alto = otro.recuadro
        comun_ancho = min(izquierda + ancho, otra_izquierda + otro_ancho) - max(izquierda, otra_izquierda)
        comun_alto = min(arriba + alto, otro_arriba + otro_alto) - max(arriba, otro_arriba)
        comun = max(0.0, comun_ancho) * max(0.0, comun_alto)
        return comun / (self.area + otro.area - comun)
