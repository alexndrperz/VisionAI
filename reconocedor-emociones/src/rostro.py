"""Dato básico: la posición de un rostro en la imagen."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Rostro:
    """Rectángulo que ocupa un rostro, en píxeles."""

    izquierda: int
    arriba: int
    ancho: int
    alto: int

    @property
    def derecha(self) -> int:
        """Coordenada horizontal del borde derecho."""
        return self.izquierda + self.ancho

    @property
    def abajo(self) -> int:
        """Coordenada vertical del borde inferior."""
        return self.arriba + self.alto

    @property
    def area(self) -> int:
        """Superficie del rectángulo."""
        return self.ancho * self.alto

    def solapamiento(self, otro: "Rostro") -> float:
        """Devuelve la intersección sobre la unión (0 a 1) con otro rostro."""
        ancho = min(self.derecha, otro.derecha) - max(self.izquierda, otro.izquierda)
        alto = min(self.abajo, otro.abajo) - max(self.arriba, otro.arriba)
        comun = max(0, ancho) * max(0, alto)
        union = self.area + otro.area - comun
        return comun / union if union else 0.0
