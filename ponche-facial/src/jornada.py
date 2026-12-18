"""Tramos trabajados a partir de los ponches."""

from dataclasses import dataclass
from datetime import datetime, timedelta

from src.empleado import Empleado
from src.ponche import Ponche


@dataclass(frozen=True)
class Jornada:
    """Tramo entre una entrada y su salida; si falta una de las dos, queda incompleto."""

    TURNO_MAXIMO = timedelta(hours=16)

    empleado: Empleado
    entrada: datetime | None
    salida: datetime | None

    @property
    def inicio(self) -> datetime:
        """Momento con el que se ordena y se asigna a un día."""
        return self.entrada or self.salida

    @property
    def horas(self) -> timedelta:
        """Tiempo trabajado; cero si está incompleta."""
        return self.salida - self.entrada if self.entrada and self.salida else timedelta()

    @property
    def estado(self) -> str:
        """Describe si falta algún ponche."""
        if self.entrada and self.salida:
            return "Completa"
        if self.entrada is None:
            return "Sin entrada"
        return "En curso" if datetime.now() - self.entrada <= self.TURNO_MAXIMO else "Sin salida"

    @classmethod
    def calcular(cls, ponches: list[Ponche]) -> list["Jornada"]:
        """Empareja los ponches válidos de cada empleado."""
        por_empleado: dict[int, list[Ponche]] = {}
        for ponche in sorted((uno for uno in ponches if not uno.anulado), key=lambda uno: uno.momento):
            por_empleado.setdefault(ponche.empleado.numero, []).append(ponche)
        jornadas = [jornada for grupo in por_empleado.values() for jornada in cls._emparejar(grupo)]
        return sorted(jornadas, key=lambda jornada: (jornada.inicio, jornada.empleado.nombre))

    @classmethod
    def _emparejar(cls, ponches: list[Ponche]) -> list["Jornada"]:
        """Une cada entrada con la salida siguiente, si cabe en un turno."""
        jornadas, abierta = [], None
        for ponche in ponches:
            if abierta and (ponche.tipo == Ponche.ENTRADA or ponche.momento - abierta.momento > cls.TURNO_MAXIMO):
                jornadas.append(cls(abierta.empleado, abierta.momento, None))
                abierta = None
            if ponche.tipo == Ponche.ENTRADA:
                abierta = ponche
            else:
                jornadas.append(cls(ponche.empleado, abierta.momento if abierta else None, ponche.momento))
                abierta = None
        if abierta:
            jornadas.append(cls(abierta.empleado, abierta.momento, None))
        return jornadas

    @staticmethod
    def formatear(tiempo: timedelta) -> str:
        """Escribe un tiempo como horas y minutos."""
        minutos = int(tiempo.total_seconds()) // 60
        return f"{minutos // 60} h {minutos % 60:02} min"
