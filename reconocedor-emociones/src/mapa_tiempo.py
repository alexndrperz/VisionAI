"""Elemento de pantalla con la evolución de las emociones."""

import numpy as np
from PySide6.QtCore import QPoint, QRectF
from PySide6.QtGui import QMouseEvent, QPainter, QPaintEvent
from PySide6.QtWidgets import QToolTip, QWidget

from src.clasificador_emociones import ClasificadorEmociones
from src.graficas import Graficas
from src.sesion import Sesion


class MapaTiempo(QWidget):
    """Muestra el mapa de intensidad y explica el punto bajo el ratón."""

    def __init__(self) -> None:
        """Empieza vacío."""
        super().__init__()
        self.setFixedHeight(8 * 18 + Graficas.ALTO_EJE)
        self.setMouseTracking(True)
        self.limpiar()

    def limpiar(self) -> None:
        """Quita los datos."""
        self._columnas = np.full((Graficas.COLUMNAS, len(ClasificadorEmociones.EMOCIONES)), np.nan)
        self._etiquetas, self._desde, self._hasta = ("", ""), 0.0, 0.0
        self.update()

    def mostrar_reciente(self, segundos: np.ndarray, valores: np.ndarray, ahora: float, ventana: float) -> None:
        """Muestra los últimos segundos de una sesión en curso."""
        self._desde, self._hasta = ahora - ventana, ahora
        self._columnas = Graficas.agrupar(segundos, valores, self._desde, self._hasta)
        self._etiquetas = (f"Hace {ventana:.0f} s", "Ahora")
        self.update()

    def mostrar_sesion(self, sesion: Sesion) -> None:
        """Muestra una sesión completa."""
        self._desde, self._hasta = 0.0, max(sesion.duracion, 0.1)
        self._columnas = Graficas.agrupar(sesion.segundos, sesion.probabilidades, self._desde, self._hasta)
        self._etiquetas = Graficas.etiquetas_sesion(sesion)
        self.update()

    def describir(self, punto: QPoint) -> str:
        """Describe la emoción y el instante de un punto, o devuelve un texto vacío."""
        util = Graficas.zona_mapa(QRectF(self.rect()))
        if not util.contains(punto.toPointF()) or self._hasta <= 0:
            return ""
        avance = (punto.x() - util.left()) / util.width()
        columna = min(int(avance * Graficas.COLUMNAS), Graficas.COLUMNAS - 1)
        fila = min(int((punto.y() - util.top()) / util.height() * 8), 7)
        valor, segundo = self._columnas[columna, fila], self._desde + avance * (self._hasta - self._desde)
        if np.isnan(valor) or segundo < 0:
            return "Sin rostros"
        instante = Sesion.formatear_duracion(segundo)
        return f"{ClasificadorEmociones.EMOCIONES[fila]} {round(valor * 100)} % en {instante}"

    def mouseMoveEvent(self, evento: QMouseEvent) -> None:
        """Muestra el detalle junto al ratón."""
        QToolTip.showText(evento.globalPosition().toPoint(), self.describir(evento.position().toPoint()), self)

    def paintEvent(self, _: QPaintEvent) -> None:
        """Dibuja el mapa."""
        pintor = QPainter(self)
        Graficas.mapa(pintor, QRectF(self.rect()), self._columnas, self._etiquetas)
        pintor.end()
