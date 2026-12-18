"""Detección de rostros con la red YuNet de OpenCV."""

from pathlib import Path

import cv2
import numpy as np

from src.rostro import Rostro


class DetectorRostros:
    """Localiza los rostros de una imagen."""

    LADO_MAXIMO = 640

    def __init__(self, ruta_modelo: Path, confianza: float = 0.7) -> None:
        """Carga el modelo desde memoria, para admitir rutas con acentos."""
        modelo = np.fromfile(ruta_modelo, dtype=np.uint8)
        vacio = np.empty(0, dtype=np.uint8)
        self._red = cv2.FaceDetectorYN.create("onnx", modelo, vacio, (320, 320), confianza)

    def ajustar_confianza(self, confianza: float) -> None:
        """Cambia la seguridad mínima, entre 0 y 1, para aceptar un rostro."""
        self._red.setScoreThreshold(confianza)

    def detectar(self, imagen: np.ndarray) -> list[Rostro]:
        """Devuelve los rostros encontrados en una imagen BGR."""
        alto, ancho = imagen.shape[:2]
        escala = min(1.0, self.LADO_MAXIMO / max(alto, ancho))
        reducida = self._reducir(imagen, escala)
        self._red.setInputSize((reducida.shape[1], reducida.shape[0]))
        _, filas = self._red.detect(reducida)
        if filas is None:
            return []
        candidatos = [self._a_rostro(fila, escala, ancho, alto) for fila in filas]
        return [rostro for rostro in candidatos if rostro.ancho > 0 and rostro.alto > 0]

    @staticmethod
    def _reducir(imagen: np.ndarray, escala: float) -> np.ndarray:
        """Reduce la imagen para acelerar la detección."""
        if escala == 1.0:
            return imagen
        return cv2.resize(imagen, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA)

    @staticmethod
    def _a_rostro(fila: np.ndarray, escala: float, ancho: int, alto: int) -> Rostro:
        """Convierte una detección a píxeles originales, sin salirse de la imagen."""
        izquierda, arriba, ancho_rostro, alto_rostro = (float(valor) / escala for valor in fila[:4])
        derecha = min(ancho, int(izquierda + ancho_rostro))
        abajo = min(alto, int(arriba + alto_rostro))
        izquierda, arriba = max(0, int(izquierda)), max(0, int(arriba))
        return Rostro(izquierda, arriba, derecha - izquierda, abajo - arriba)
