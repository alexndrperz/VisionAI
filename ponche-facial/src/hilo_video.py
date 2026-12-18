"""Lectura de video sin congelar la ventana."""

import time

import cv2
from PySide6.QtCore import QThread, Signal


class HiloVideo(QThread):
    """Lee la cámara (número) o un video (ruta) en segundo plano."""

    cuadro_listo = Signal(int, object)  # turno, imagen
    termino = Signal(int)  # turno
    fallo = Signal(int, str)  # turno, mensaje

    def __init__(self, fuente: int | str, turno: int) -> None:
        """El turno permite descartar avisos de una fuente ya cerrada."""
        super().__init__()
        self._fuente, self._turno = fuente, turno
        self._es_camara = isinstance(fuente, int)

    def detener(self) -> None:
        """Termina el hilo y espera a que libere la fuente."""
        self.requestInterruption()
        self.wait()

    def run(self) -> None:
        """Abre la fuente, la recorre y la libera siempre."""
        captura = self._abrir()
        try:
            if self._recorrer(captura):
                self.termino.emit(self._turno)
            else:
                self.fallo.emit(self._turno, self._explicar_fallo())
        finally:
            captura.release()

    def _abrir(self) -> cv2.VideoCapture:
        """Abre la fuente; a la cámara le pide 720p con poco retraso."""
        if not self._es_camara:
            return cv2.VideoCapture(self._fuente)
        captura = cv2.VideoCapture(self._fuente, cv2.CAP_DSHOW)
        captura.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter.fourcc(*"MJPG"))
        captura.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        captura.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        captura.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        return captura

    def _recorrer(self, captura: cv2.VideoCapture) -> bool:
        """Emite cada fotograma; False si no hubo ninguno o se cortó la cámara."""
        hubo_cuadros, siguiente = False, time.perf_counter()
        duracion = 0.0 if self._es_camara else 1 / (captura.get(cv2.CAP_PROP_FPS) or 30)
        while not self.isInterruptionRequested():
            leido, cuadro = captura.read()
            if not leido:
                return hubo_cuadros and not self._es_camara
            hubo_cuadros = True
            self.cuadro_listo.emit(self._turno, cv2.flip(cuadro, 1) if self._es_camara else cuadro)
            siguiente = max(siguiente + duracion, time.perf_counter() - duracion)
            time.sleep(max(0.0, siguiente - time.perf_counter()))
        return True

    def _explicar_fallo(self) -> str:
        """Describe el problema y cómo resolverlo."""
        if self._es_camara:
            return "No se pudo usar la cámara.\nRevisa que esté conectada y que otro programa no la esté usando."
        return "No se pudo abrir ese archivo.\nPrueba con una foto o un video."
