"""Informe de una sesión en PDF."""

from pathlib import Path

from PySide6.QtCore import QMarginsF, QRectF, Qt
from PySide6.QtGui import QPageSize, QPainter, QPdfWriter

from src.estilo import Estilo
from src.graficas import Graficas
from src.sesion import Sesion


class InformePdf:
    """Compone una página A4 de 595 por 842 puntos."""

    MARGEN = 50
    ANCHO = 595 - 2 * MARGEN
    NOTA = (
        "Los valores son estimaciones automáticas de la expresión facial visible. No equivalen a lo que la persona "
        "siente ni constituyen un diagnóstico, y no deben ser la única base de una decisión sobre ella."
    )

    def exportar(self, sesion: Sesion, organizacion: str, ruta: Path) -> None:
        """Escribe el informe o lanza OSError si no se puede guardar."""
        documento = QPdfWriter(str(ruta))
        documento.setTitle("Informe de expresiones faciales")
        documento.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        documento.setPageMargins(QMarginsF(0, 0, 0, 0))
        documento.setResolution(144)
        pintor = QPainter()
        if not pintor.begin(documento):
            raise OSError(f"No se pudo escribir {ruta}")
        pintor.scale(2, 2)
        self._pintar_cabecera(pintor, organizacion)
        self._pintar_datos(pintor, sesion)
        self._pintar_graficas(pintor, sesion)
        self._escribir(pintor, 770, 40, self.NOTA, 9, Estilo.SECUNDARIO)
        pintor.end()

    def _escribir(self, pintor: QPainter, arriba: float, alto: float, texto: str, tamano: int, color=Estilo.TEXTO,
                  destacado: bool = False) -> None:
        """Escribe un texto a todo el ancho."""
        pintor.setFont(Estilo.fuente(tamano, destacado))
        pintor.setPen(color)
        pintor.drawText(QRectF(self.MARGEN, arriba, self.ANCHO, alto), Qt.TextFlag.TextWordWrap, texto)

    def _pintar_cabecera(self, pintor: QPainter, organizacion: str) -> None:
        """Escribe la organización y el título."""
        self._escribir(pintor, 48, 18, organizacion, 12, Estilo.SECUNDARIO)
        self._escribir(pintor, 66, 34, "Informe de expresiones faciales", 22, destacado=True)
        pintor.fillRect(QRectF(self.MARGEN, 106, self.ANCHO, 1), Estilo.BORDE)

    def _pintar_datos(self, pintor: QPainter, sesion: Sesion) -> None:
        """Escribe la ficha de la sesión en dos columnas."""
        datos = (
            ("Fecha", sesion.inicio.strftime("%d/%m/%Y %H:%M")),
            ("Origen", sesion.fuente),
            ("Duración", Sesion.formatear_duracion(sesion.duracion)),
            ("Máximo de rostros a la vez", str(sesion.rostros_maximos)),
            ("Tiempo con rostros", f"{round(sesion.presencia * 100)} %"),
            ("Expresión predominante", f"{sesion.predominante} ({round(float(sesion.promedio.max()) * 100)} %)"),
        )
        for numero, (nombre, valor) in enumerate(datos):
            renglon = QRectF(self.MARGEN, 122 + numero * 21, self.ANCHO, 21)
            pintor.setFont(Estilo.fuente(12))
            pintor.setPen(Estilo.SECUNDARIO)
            pintor.drawText(renglon, Qt.AlignmentFlag.AlignVCenter, nombre)
            pintor.setPen(Estilo.TEXTO)
            pintor.drawText(renglon.adjusted(180, 0, 0, 0), Qt.AlignmentFlag.AlignVCenter, valor)

    def _pintar_graficas(self, pintor: QPainter, sesion: Sesion) -> None:
        """Dibuja el promedio y la evolución."""
        self._escribir(pintor, 276, 20, "Promedio de la sesión", 14, destacado=True)
        Graficas.barras(pintor, QRectF(self.MARGEN, 302, self.ANCHO, 190), sesion.promedio)
        self._escribir(pintor, 520, 20, "Evolución", 14, destacado=True)
        self._escribir(pintor, 540, 18, "Más oscuro indica mayor probabilidad.", 11, Estilo.SECUNDARIO)
        columnas = Graficas.agrupar(sesion.segundos, sesion.probabilidades, 0.0, max(sesion.duracion, 0.1))
        zona = QRectF(self.MARGEN, 564, self.ANCHO, 180)
        Graficas.mapa(pintor, zona, columnas, Graficas.etiquetas_sesion(sesion))
