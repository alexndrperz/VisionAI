"""Coordinación de los hilos de video y de análisis."""

import numpy as np
from PySide6.QtCore import QObject, Signal

from src.ajustes import Ajustes
from src.analizador import Analizador
from src.hilo_analisis import HiloAnalisis
from src.hilo_video import HiloVideo
from src.resultado import Resultado


class ControladorAnalisis(QObject):
    """Ofrece a la interfaz una única fuente de imágenes y resultados."""

    cuadro = Signal(object)
    resultados = Signal(object)
    termino = Signal()
    fallo = Signal(str)

    def __init__(self, analizador: Analizador) -> None:
        """Empieza sin ninguna fuente abierta."""
        super().__init__()
        self._analizador, self._turno = analizador, 0
        self._video: HiloVideo | None = None
        self._analisis: HiloAnalisis | None = None

    @property
    def activo(self) -> bool:
        """Indica si hay una cámara o un video en marcha."""
        return self._video is not None

    def iniciar(self, fuente: int | str, ajustes: Ajustes) -> None:
        """Abre una cámara (número) o un video (ruta)."""
        self.detener()
        self._analizador.ajustar_sensibilidad(ajustes.sensibilidad / 100)
        self._analisis = HiloAnalisis(self._analizador, self._turno, ajustes.peso_nuevo)
        self._analisis.resultados_listos.connect(self._al_analizar)
        self._video = HiloVideo(fuente, self._turno)
        self._video.cuadro_listo.connect(self._al_leer)
        self._video.termino.connect(self._al_terminar)
        self._video.fallo.connect(self._al_fallar)
        self._analisis.start()
        self._video.start()

    def detener(self) -> None:
        """Cierra la fuente e invalida los avisos que queden en camino."""
        self._turno += 1
        for hilo in (self._video, self._analisis):
            if hilo is not None:
                hilo.detener()
        self._video = self._analisis = None

    def analizar_foto(self, imagen: np.ndarray, ajustes: Ajustes) -> list[Resultado]:
        """Analiza una imagen suelta."""
        self.detener()
        self._analizador.ajustar_sensibilidad(ajustes.sensibilidad / 100)
        return self._analizador.analizar(imagen)

    def _al_leer(self, turno: int, cuadro: np.ndarray) -> None:
        """Reparte un fotograma a la pantalla y al análisis."""
        if turno == self._turno:
            self._analisis.proponer(cuadro)
            self.cuadro.emit(cuadro)

    def _al_analizar(self, turno: int, resultados: list[Resultado]) -> None:
        """Entrega los resultados vigentes."""
        if turno == self._turno:
            self.resultados.emit(resultados)

    def _al_terminar(self, turno: int) -> None:
        """Avisa de que el video llegó al final."""
        if turno == self._turno:
            self.detener()
            self.termino.emit()

    def _al_fallar(self, turno: int, mensaje: str) -> None:
        """Avisa de que la fuente no funciona."""
        if turno == self._turno:
            self.detener()
            self.fallo.emit(mensaje)
