"""Dibujo de las gráficas, igual en pantalla y en el informe."""

import numpy as np
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter

from src.clasificador_emociones import ClasificadorEmociones
from src.estilo import Estilo
from src.sesion import Sesion


class Graficas:
    """Barras de probabilidad y mapa de intensidad en el tiempo, en un solo tono."""

    ANCHO_NOMBRE = 86
    ALTO_EJE = 20
    COLUMNAS = 300
    HUECO_MAXIMO = 1.0

    @classmethod
    def barras(cls, pintor: QPainter, zona: QRectF, valores: np.ndarray | None) -> None:
        """Dibuja una barra por emoción; None las deja vacías."""
        alto = zona.height() / len(ClasificadorEmociones.EMOCIONES)
        for numero, nombre in enumerate(ClasificadorEmociones.EMOCIONES):
            renglon = QRectF(zona.left(), zona.top() + numero * alto, zona.width(), alto)
            cls._barra(pintor, renglon, nombre, None if valores is None else float(valores[numero]))

    @classmethod
    def _barra(cls, pintor: QPainter, zona: QRectF, nombre: str, valor: float | None) -> None:
        """Dibuja el nombre, la barra sobre su riel y el porcentaje."""
        ancho = zona.width() - cls.ANCHO_NOMBRE - 52
        riel = QRectF(zona.left() + cls.ANCHO_NOMBRE, zona.center().y() - 4, ancho, 8)
        pintor.setFont(Estilo.fuente(13))
        pintor.setPen(Estilo.TEXTO)
        pintor.drawText(zona, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, nombre)
        pintor.fillRect(riel, Estilo.VACIO)
        if valor is None:
            return
        if valor >= 0.005:
            pintor.fillRect(QRectF(riel.left(), riel.top(), ancho * valor, riel.height()), Estilo.ACENTO)
        pintor.drawText(zona, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"{round(valor * 100)} %")

    @classmethod
    def agrupar(cls, segundos: np.ndarray, valores: np.ndarray, desde: float, hasta: float) -> np.ndarray:
        """Promedia las mediciones por columna; NaN donde no hay datos ni rostros."""
        bordes = np.linspace(desde, hasta, cls.COLUMNAS + 1)
        finales = np.searchsorted(segundos, bordes[1:], side="right")
        inicios = np.minimum(np.searchsorted(segundos, bordes[:-1], side="right"), np.maximum(finales - 1, 0))
        con_rostro = ~np.isnan(valores)
        sumas = np.vstack([np.zeros(valores.shape[1]), np.cumsum(np.where(con_rostro, valores, 0), axis=0)])
        cuentas = np.vstack([np.zeros(valores.shape[1]), np.cumsum(con_rostro, axis=0)])
        cantidad = cuentas[finales] - cuentas[inicios]
        columnas = np.full(cantidad.shape, np.nan)
        np.divide(sumas[finales] - sumas[inicios], cantidad, out=columnas, where=cantidad > 0)
        ultimas = np.append(-np.inf, segundos)[finales]
        columnas[bordes[1:] - ultimas > max(cls.HUECO_MAXIMO, bordes[1] - bordes[0])] = np.nan
        return columnas

    @classmethod
    def mapa(cls, pintor: QPainter, zona: QRectF, columnas: np.ndarray, etiquetas: tuple[str, str]) -> None:
        """Dibuja una fila por emoción, más oscura cuanto mayor es su probabilidad."""
        util = cls.zona_mapa(zona)
        pintor.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        alto = util.height() / len(ClasificadorEmociones.EMOCIONES)
        pintor.setFont(Estilo.fuente(12))
        pintor.setPen(Estilo.TEXTO)
        for numero, nombre in enumerate(ClasificadorEmociones.EMOCIONES):
            renglon = QRectF(zona.left(), util.top() + numero * alto, zona.width(), alto)
            pintor.drawText(renglon, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, nombre)
            franja = QRectF(util.left(), renglon.top(), util.width(), alto - 2)
            pintor.drawImage(franja, cls._franja(columnas[:, numero]))
        pintor.setPen(Estilo.SECUNDARIO)
        eje = QRectF(util.left(), util.bottom() + 2, util.width(), cls.ALTO_EJE)
        pintor.drawText(eje, Qt.AlignmentFlag.AlignLeft, etiquetas[0])
        pintor.drawText(eje, Qt.AlignmentFlag.AlignRight, etiquetas[1])

    @classmethod
    def zona_mapa(cls, zona: QRectF) -> QRectF:
        """Parte de la gráfica que ocupan los datos, sin nombres ni eje."""
        return zona.adjusted(cls.ANCHO_NOMBRE, 0, 0, -cls.ALTO_EJE)

    @staticmethod
    def _franja(valores: np.ndarray) -> QImage:
        """Convierte una fila de probabilidades en píxeles, del gris vacío al acento."""
        claro = np.array(Estilo.VACIO.getRgb()[:3], dtype=float)
        oscuro = np.array(Estilo.ACENTO.getRgb()[:3], dtype=float)
        mezcla = np.nan_to_num(valores)[:, np.newaxis]
        pixeles = np.ascontiguousarray(claro + (oscuro - claro) * mezcla).astype(np.uint8)
        return QImage(pixeles.tobytes(), len(valores), 1, 3 * len(valores), QImage.Format.Format_RGB888).copy()

    @staticmethod
    def etiquetas_sesion(sesion: Sesion) -> tuple[str, str]:
        """Extremos del eje de tiempo de una sesión completa."""
        return "0:00", Sesion.formatear_duracion(sesion.duracion)
