"""Clasificación de la expresión facial con una red EfficientNet."""

import os
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

from src.rostro import Rostro


class ClasificadorEmociones:
    """Estima la probabilidad de cada emoción en un rostro."""

    # El orden es el de las salidas del modelo.
    EMOCIONES = ("Enojo", "Desprecio", "Asco", "Miedo", "Felicidad", "Neutral", "Tristeza", "Sorpresa")
    MEDIA = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    DESVIACION = np.array([0.229, 0.224, 0.225], dtype=np.float32)

    def __init__(self, ruta_modelo: Path) -> None:
        """Carga el modelo y lee de él el tamaño de entrada."""
        self._sesion = ort.InferenceSession(
            ruta_modelo.read_bytes(), self._opciones(), providers=["CPUExecutionProvider"]
        )
        entrada = self._sesion.get_inputs()[0]
        self._nombre_entrada = entrada.name
        self._lado = entrada.shape[2]

    @staticmethod
    def _opciones() -> ort.SessionOptions:
        """Evita que la red acapare la CPU que necesita la ventana."""
        opciones = ort.SessionOptions()
        opciones.intra_op_num_threads = min(4, os.cpu_count() or 1)
        opciones.add_session_config_entry("session.intra_op.allow_spinning", "0")
        return opciones

    def clasificar(self, imagen: np.ndarray, rostros: list[Rostro]) -> np.ndarray:
        """Devuelve una fila de probabilidades por rostro, en el orden de EMOCIONES."""
        if not rostros:
            return np.empty((0, len(self.EMOCIONES)))
        entrada = np.stack([self._preparar(imagen, rostro) for rostro in rostros])
        return self._softmax(self._sesion.run(None, {self._nombre_entrada: entrada})[0])

    def _preparar(self, imagen: np.ndarray, rostro: Rostro) -> np.ndarray:
        """Recorta, escala y normaliza un rostro como espera la red."""
        filas, columnas = slice(rostro.arriba, rostro.abajo), slice(rostro.izquierda, rostro.derecha)
        recorte = imagen[filas, columnas]
        rgb = cv2.cvtColor(cv2.resize(recorte, (self._lado, self._lado)), cv2.COLOR_BGR2RGB)
        normalizada = (rgb.astype(np.float32) / 255.0 - self.MEDIA) / self.DESVIACION
        return normalizada.transpose(2, 0, 1)

    @staticmethod
    def _softmax(valores: np.ndarray) -> np.ndarray:
        """Convierte las salidas de la red en probabilidades."""
        exponentes = np.exp(valores - valores.max(axis=1, keepdims=True))
        return exponentes / exponentes.sum(axis=1, keepdims=True)
