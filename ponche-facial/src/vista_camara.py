"""Zona que muestra la cámara."""

import numpy as np
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import QWidget

from src.estilo import Estilo
from src.lectura import Lectura


class VistaCamara(QWidget):
    """Pinta la imagen y señala los rostros."""

    def __init__(self, mensaje: str) -> None:
        """Empieza sin imagen, con un mensaje."""
        super().__init__()
        self.setMinimumSize(420, 240)
        self._imagen: QImage | None = None
        self._lecturas: list[Lectura] = []
        self._mensaje = mensaje

    def mostrar(self, cuadro: np.ndarray) -> None:
        """Muestra una imagen BGR."""
        alto, ancho = cuadro.shape[:2]
        datos = np.ascontiguousarray(cuadro)
        self._imagen = QImage(datos.data, ancho, alto, 3 * ancho, QImage.Format.Format_BGR888).copy()
        self.update()

    def senalar(self, lecturas: list[Lectura]) -> None:
        """Cambia los rostros señalados."""
        self._lecturas = lecturas
        self.update()

    def avisar(self, mensaje: str) -> None:
        """Quita la imagen y muestra un mensaje."""
        self._imagen, self._lecturas, self._mensaje = None, [], mensaje
        self.update()

    def paintEvent(self, _: QPaintEvent) -> None:
        """Dibuja la imagen o el mensaje."""
        pintor = QPainter(self)
        pintor.fillRect(self.rect(), Estilo.TEXTO)
        if self._imagen is None:
            pintor.setPen(Estilo.BORDE)
            pintor.setFont(Estilo.fuente(16))
            zona = self.rect().adjusted(40, 20, -40, -20)
            pintor.drawText(zona, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self._mensaje)
        else:
            self._pintar_imagen(pintor, self._imagen)
        pintor.end()

    def _pintar_imagen(self, pintor: QPainter, imagen: QImage) -> None:
        """Muestra la imagen entera, centrada, con sus rostros."""
        escala = min(self.width() / imagen.width(), self.height() / imagen.height())
        zona = QRectF(0, 0, imagen.width() * escala, imagen.height() * escala)
        zona.moveCenter(QRectF(self.rect()).center())
        pintor.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        pintor.drawImage(zona, imagen)
        pintor.setPen(QPen(Estilo.PANEL, 2))
        for lectura in self._lecturas:
            izquierda, arriba, ancho, alto = (valor * escala for valor in lectura.rostro.recuadro)
            pintor.drawRect(QRectF(zona.left() + izquierda, zona.top() + arriba, ancho, alto))
