"""Informe de horas en PDF."""

from datetime import timedelta
from pathlib import Path

from PySide6.QtCore import QMarginsF, QRectF, Qt
from PySide6.QtGui import QColor, QPageSize, QPainter, QPdfWriter

from src.estilo import Estilo
from src.jornada import Jornada


class InformePdf:
    """Compone páginas A4 de 595 por 842 puntos con las horas de cada empleado."""

    MARGEN, ANCHO, FINAL, RENGLON = 50, 495, 780, 20
    COLUMNAS = ((0, "Fecha"), (110, "Entrada"), (200, "Salida"), (290, "Horas"), (390, "Estado"))

    def __init__(self, organizacion: str, periodo: str) -> None:
        """Recibe los textos de la cabecera."""
        self._organizacion, self._periodo = organizacion, periodo
        self._vertical, self._pagina = 0.0, 1

    def exportar(self, jornadas: list[Jornada], ruta: Path) -> None:
        """Escribe el informe o lanza OSError si no se puede guardar."""
        self._documento = QPdfWriter(str(ruta))
        self._documento.setTitle("Informe de asistencia")
        self._documento.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        self._documento.setPageMargins(QMarginsF(0, 0, 0, 0))
        self._documento.setResolution(144)
        self._pintor = QPainter()
        if not self._pintor.begin(self._documento):
            raise OSError(f"No se pudo escribir {ruta}")
        self._pintor.scale(2, 2)
        self._pintar_cabecera(jornadas)
        for grupo in self._agrupar(jornadas):
            self._pintar_empleado(grupo)
        self._pintar_pie()
        self._pintor.end()

    @staticmethod
    def _agrupar(jornadas: list[Jornada]) -> list[list[Jornada]]:
        """Separa las jornadas por empleado, en orden alfabético."""
        grupos: dict[int, list[Jornada]] = {}
        for jornada in jornadas:
            grupos.setdefault(jornada.empleado.numero, []).append(jornada)
        return sorted(grupos.values(), key=lambda grupo: grupo[0].empleado.nombre.casefold())

    def _escribir(self, texto: str, izquierda: float = 0, tamano: int = 11, color: QColor = Estilo.TEXTO,
                  destacado: bool = False, alineacion: Qt.AlignmentFlag = Qt.AlignmentFlag.AlignLeft) -> None:
        """Escribe en el renglón actual."""
        self._pintor.setFont(Estilo.fuente(tamano, destacado))
        self._pintor.setPen(color)
        zona = QRectF(self.MARGEN + izquierda, self._vertical, self.ANCHO - izquierda, tamano * 1.6)
        self._pintor.drawText(zona, alineacion | Qt.AlignmentFlag.AlignVCenter, texto)

    def _linea(self) -> None:
        """Dibuja una separación en el renglón actual."""
        self._pintor.fillRect(QRectF(self.MARGEN, self._vertical, self.ANCHO, 1), Estilo.BORDE)

    def _pintar_cabecera(self, jornadas: list[Jornada]) -> None:
        """Escribe la organización, el título, el período y los totales."""
        self._vertical = 46
        self._escribir(self._organizacion, tamano=12, color=Estilo.SECUNDARIO)
        self._vertical = 64
        self._escribir("Informe de asistencia", tamano=22, destacado=True)
        self._vertical = 104
        total = Jornada.formatear(sum((una.horas for una in jornadas), timedelta()))
        self._escribir(self._periodo, tamano=12, color=Estilo.SECUNDARIO)
        self._escribir(f"Total {total}", tamano=12, destacado=True, alineacion=Qt.AlignmentFlag.AlignRight)
        self._vertical = 130
        self._linea()
        self._vertical = 146

    def _reservar(self, alto: float) -> bool:
        """Pasa a otra página si no cabe lo siguiente; indica si cambió."""
        if self._vertical + alto <= self.FINAL:
            return False
        self._pintar_pie()
        self._documento.newPage()
        self._pagina += 1
        self._vertical = 50
        return True

    def _pintar_empleado(self, jornadas: list[Jornada]) -> None:
        """Escribe el total de un empleado y sus jornadas."""
        self._reservar(90)
        empleado = jornadas[0].empleado
        total = Jornada.formatear(sum((una.horas for una in jornadas), timedelta()))
        self._escribir(f"{empleado.nombre} ({empleado.codigo})", tamano=14, destacado=True)
        self._escribir(total, tamano=14, destacado=True, alineacion=Qt.AlignmentFlag.AlignRight)
        self._vertical += 22
        self._escribir(empleado.departamento, color=Estilo.SECUNDARIO)
        self._vertical += 20
        self._pintar_titulos()
        for jornada in jornadas:
            if self._reservar(self.RENGLON):
                self._escribir(f"{empleado.nombre} (continuación)", tamano=14, destacado=True)
                self._vertical += 26
                self._pintar_titulos()
            self._pintar_jornada(jornada)
        self._vertical += 18

    def _pintar_titulos(self) -> None:
        """Escribe los nombres de las columnas."""
        for izquierda, titulo in self.COLUMNAS:
            self._escribir(titulo, izquierda, color=Estilo.SECUNDARIO)
        self._vertical += self.RENGLON
        self._linea()
        self._vertical += 3

    def _pintar_jornada(self, jornada: Jornada) -> None:
        """Escribe una jornada."""
        entrada, salida = (f"{uno:%H:%M}" if uno else "-" for uno in (jornada.entrada, jornada.salida))
        horas = Jornada.formatear(jornada.horas) if jornada.entrada and jornada.salida else "-"
        textos = (f"{jornada.inicio:%d/%m/%Y}", entrada, salida, horas, jornada.estado)
        for (izquierda, _), texto in zip(self.COLUMNAS, textos):
            self._escribir(texto, izquierda)
        self._vertical += self.RENGLON

    def _pintar_pie(self) -> None:
        """Escribe el número de página."""
        self._vertical = 802
        self._escribir(f"Página {self._pagina}", tamano=10, color=Estilo.SECUNDARIO, alineacion=Qt.AlignmentFlag.AlignRight)
