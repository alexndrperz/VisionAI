"""Coordinación de los hilos de cámara y de análisis."""

import numpy as np
from PySide6.QtCore import QObject, Signal

from src.analizador import Analizador
from src.hilo_analisis import HiloAnalisis
from src.hilo_video import HiloVideo
from src.lectura import Lectura


class ControladorCamara(QObject):
    """Ofrece a la interfaz los fotogramas y las lecturas de una sola cámara."""

    cuadro = Signal(object)
    lecturas = Signal(object)
    fallo = Signal(str)

    def __init__(self, analizador: Analizador) -> None:
        """Empieza con la cámara apagada."""
        super().__init__()
        self._analizador, self._turno = analizador, 0
        self._video: HiloVideo | None = None
        self._analisis: HiloAnalisis | None = None

    @property
    def activo(self) -> bool:
        """Indica si la cámara está encendida."""
        return self._video is not None

    def iniciar(self, fuente: int | str) -> None:
        """Enciende una cámara (número) o reproduce un video (ruta)."""
        self.detener()
        self._analisis = HiloAnalisis(self._analizador, self._turno)
        self._analisis.lecturas_listas.connect(self._al_analizar)
        self._video = HiloVideo(fuente, self._turno)
        self._video.cuadro_listo.connect(self._al_leer)
        self._video.fallo.connect(self._al_fallar)
        self._analisis.start()
        self._video.start()

    def detener(self) -> None:
        """Apaga la cámara e invalida los avisos que queden en camino."""
        self._turno += 1
        for hilo in (self._video, self._analisis):
            if hilo is not None:
                hilo.detener()
        self._video = self._analisis = None

    def _al_leer(self, turno: int, cuadro: np.ndarray) -> None:
        """Reparte un fotograma a la pantalla y al análisis."""
        if turno == self._turno:
            self._analisis.proponer(cuadro)
            self.cuadro.emit(cuadro)

    def _al_analizar(self, turno: int, lecturas: list[Lectura]) -> None:
        """Entrega las lecturas vigentes."""
        if turno == self._turno:
            self.lecturas.emit(lecturas)

    def _al_fallar(self, turno: int, mensaje: str) -> None:
        """Avisa de que la cámara no funciona."""
        if turno == self._turno:
            self.detener()
            self.fallo.emit(mensaje)
