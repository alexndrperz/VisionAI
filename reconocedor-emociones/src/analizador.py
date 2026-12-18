"""Une la detección de rostros con la clasificación de emociones."""

from pathlib import Path

import numpy as np

from src.clasificador_emociones import ClasificadorEmociones
from src.detector_rostros import DetectorRostros
from src.resultado import Resultado


class Analizador:
    """Analiza las emociones de todos los rostros de una imagen."""

    def __init__(self, carpeta_modelos: Path) -> None:
        """Carga el detector y el clasificador."""
        self._detector = DetectorRostros(carpeta_modelos / "detector_rostros.onnx")
        self._clasificador = ClasificadorEmociones(carpeta_modelos / "emociones.onnx")

    def ajustar_sensibilidad(self, confianza: float) -> None:
        """Cambia la seguridad mínima para aceptar un rostro."""
        self._detector.ajustar_confianza(confianza)

    def analizar(self, imagen: np.ndarray) -> list[Resultado]:
        """Devuelve un resultado por cada rostro encontrado."""
        rostros = self._detector.detectar(imagen)
        probabilidades = self._clasificador.clasificar(imagen, rostros)
        return [Resultado(rostro, fila) for rostro, fila in zip(rostros, probabilidades)]
