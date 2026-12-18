"""Une la detección, la huella y la identificación."""

from pathlib import Path

import numpy as np

from src.detector_rostros import DetectorRostros
from src.extractor_huella import ExtractorHuella
from src.identificador import Identificador
from src.lectura import Lectura


class Analizador:
    """Lee los rostros más cercanos de una imagen."""

    ROSTROS_MAXIMOS = 2

    def __init__(self, carpeta_modelos: Path, identificador: Identificador) -> None:
        """Carga los modelos."""
        self._detector = DetectorRostros(carpeta_modelos / "detector_rostros.onnx")
        self._extractor = ExtractorHuella(carpeta_modelos / "reconocedor_rostros.onnx")
        self._identificador = identificador

    def analizar(self, imagen: np.ndarray) -> list[Lectura]:
        """Devuelve las lecturas, empezando por el rostro más grande."""
        lecturas = []
        for rostro in self._detector.detectar(imagen)[: self.ROSTROS_MAXIMOS]:
            huella = self._extractor.extraer(imagen, rostro)
            lecturas.append(Lectura(rostro, huella, self._identificador.identificar(huella)))
        return lecturas
