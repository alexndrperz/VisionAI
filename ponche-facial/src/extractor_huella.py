"""Conversión de un rostro en una huella numérica con la red SFace."""

from pathlib import Path

import cv2
import numpy as np

from src.rostro import Rostro


class ExtractorHuella:
    """Calcula vectores de 128 números; los de una misma persona se parecen."""

    def __init__(self, ruta_modelo: Path) -> None:
        """Carga el modelo desde memoria, para admitir rutas con acentos."""
        modelo, vacio = np.fromfile(ruta_modelo, dtype=np.uint8), np.empty(0, dtype=np.uint8)
        self._red = cv2.FaceRecognizerSF.create("onnx", modelo, vacio)

    def extraer(self, imagen: np.ndarray, rostro: Rostro) -> np.ndarray:
        """Endereza el rostro y devuelve su huella con longitud 1."""
        alineado = self._red.alignCrop(imagen, rostro.deteccion)
        huella = self._red.feature(alineado)[0].astype(np.float32)
        return huella / np.linalg.norm(huella)
