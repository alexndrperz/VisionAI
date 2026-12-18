"""Detección de rostros con la red YuNet de OpenCV."""

from pathlib import Path

import cv2
import numpy as np

from src.rostro import Rostro


class DetectorRostros:
    """Localiza los rostros de una imagen."""

    LADO_MAXIMO = 640
    CONFIANZA = 0.8

    def __init__(self, ruta_modelo: Path) -> None:
        """Carga el modelo desde memoria, para admitir rutas con acentos."""
        modelo, vacio = np.fromfile(ruta_modelo, dtype=np.uint8), np.empty(0, dtype=np.uint8)
        self._red = cv2.FaceDetectorYN.create("onnx", modelo, vacio, (320, 320), self.CONFIANZA)

    def detectar(self, imagen: np.ndarray) -> list[Rostro]:
        """Devuelve los rostros de una imagen BGR, del más grande al más pequeño."""
        escala = min(1.0, self.LADO_MAXIMO / max(imagen.shape[:2]))
        reducida = imagen if escala == 1.0 else cv2.resize(imagen, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA)
        self._red.setInputSize((reducida.shape[1], reducida.shape[0]))
        _, filas = self._red.detect(reducida)
        if filas is None:
            return []
        filas[:, :14] /= escala
        return sorted((Rostro(fila.copy()) for fila in filas), key=lambda rostro: -rostro.area)
