"""Zona que muestra la cámara, la foto o el video."""

import numpy as np
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QImage, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import QWidget

from src.estilo import Estilo
from src.resultado import Resultado


class VistaImagen(QWidget):
    """Pinta la imagen con sus rostros y acepta archivos soltados."""

    archivo_soltado = Signal(str)
    INVITACION = "Inicia la cámara, abre un archivo o arrastra aquí una foto o un video."

    def __init__(self) -> None:
        """Empieza sin imagen."""
        super().__init__()
        self.setAcceptDrops(True)
        self.setMinimumSize(420, 260)
        self._imagen: QImage | None = None
        self._resultados: list[Resultado] = []
        self._mensaje = self.INVITACION

    @property
    def hay_imagen(self) -> bool:
        """Indica si se está mostrando una imagen."""
        return self._imagen is not None

    def mostrar(self, cuadro: np.ndarray) -> None:
        """Muestra una imagen BGR."""
        alto, ancho = cuadro.shape[:2]
        datos = np.ascontiguousarray(cuadro)
        self._imagen = QImage(datos.data, ancho, alto, 3 * ancho, QImage.Format.Format_BGR888).copy()
        self.update()

    def senalar(self, resultados: list[Resultado]) -> None:
        """Cambia los rostros señalados sobre la imagen."""
        self._resultados = resultados
        self.update()

    def avisar(self, mensaje: str) -> None:
        """Quita la imagen y muestra un mensaje."""
        self._imagen, self._resultados, self._mensaje = None, [], mensaje
        self.update()

    def exportar(self) -> QImage:
        """Devuelve la imagen a su tamaño original con los rostros señalados."""
        copia = self._imagen.convertToFormat(QImage.Format.Format_RGB32)
        pintor = QPainter(copia)
        self._pintar_rostros(pintor, QRectF(copia.rect()), 1.0)
        pintor.end()
        return copia

    def dragEnterEvent(self, evento: QDragEnterEvent) -> None:
        """Acepta solo archivos."""
        if evento.mimeData().hasUrls():
            evento.acceptProposedAction()

    def dropEvent(self, evento: QDropEvent) -> None:
        """Avisa del primer archivo soltado."""
        self.archivo_soltado.emit(evento.mimeData().urls()[0].toLocalFile())

    def paintEvent(self, _: QPaintEvent) -> None:
        """Dibuja la imagen o el mensaje."""
        pintor = QPainter(self)
        pintor.fillRect(self.rect(), Estilo.TEXTO)
        if self._imagen is None:
            self._pintar_mensaje(pintor)
        else:
            self._pintar_imagen(pintor, self._imagen)
        pintor.end()

    def _pintar_mensaje(self, pintor: QPainter) -> None:
        """Escribe la invitación o el último aviso."""
        pintor.setPen(Estilo.BORDE)
        pintor.setFont(Estilo.fuente(16))
        zona = self.rect().adjusted(40, 40, -40, -40)
        pintor.drawText(zona, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self._mensaje)

    def _pintar_imagen(self, pintor: QPainter, imagen: QImage) -> None:
        """Muestra la imagen entera, centrada, con sus rostros."""
        escala = min(self.width() / imagen.width(), self.height() / imagen.height())
        zona = QRectF(0, 0, imagen.width() * escala, imagen.height() * escala)
        zona.moveCenter(QRectF(self.rect()).center())
        pintor.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        pintor.drawImage(zona, imagen)
        self._pintar_rostros(pintor, zona, escala)

    def _pintar_rostros(self, pintor: QPainter, zona: QRectF, escala: float) -> None:
        """Señala todos los rostros dentro de la zona de la imagen."""
        for resultado in self._resultados:
            rostro = resultado.rostro
            izquierda, arriba = zona.left() + rostro.izquierda * escala, zona.top() + rostro.arriba * escala
            marco = QRectF(izquierda, arriba, rostro.ancho * escala, rostro.alto * escala)
            pintor.setPen(QPen(Estilo.PANEL, 2))
            pintor.drawRect(marco)
            self._etiquetar(pintor, marco, zona.top(), f"{resultado.emocion} {round(resultado.confianza * 100)} %")

    @staticmethod
    def _etiquetar(pintor: QPainter, marco: QRectF, limite: float, texto: str) -> None:
        """Escribe la emoción sobre el marco, o dentro si no cabe encima."""
        pintor.setFont(Estilo.fuente(14, destacada=True))
        ancho = pintor.fontMetrics().horizontalAdvance(texto) + 16
        arriba = marco.top() - 25 if marco.top() - 25 >= limite else marco.top()
        etiqueta = QRectF(marco.left() - 1, arriba, ancho, 25)
        pintor.fillRect(etiqueta, Estilo.PANEL)
        pintor.setPen(Estilo.TEXTO)
        pintor.drawText(etiqueta, Qt.AlignmentFlag.AlignCenter, texto)
