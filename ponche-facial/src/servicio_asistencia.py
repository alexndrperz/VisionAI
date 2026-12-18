"""Reglas de los ponches."""

from datetime import datetime, timedelta

from src.empleado import Empleado
from src.ponche import Ponche
from src.repositorio import Repositorio


class ServicioAsistencia:
    """Decide si toca entrada o salida y evita ponches repetidos."""

    TURNO_MAXIMO = timedelta(hours=16)
    ESPERA = timedelta(minutes=1)

    def __init__(self, repositorio: Repositorio) -> None:
        """Usa el almacenamiento recibido."""
        self._repositorio = repositorio

    def siguiente_tipo(self, empleado: int, momento: datetime) -> str:
        """Toca salida si hay una entrada abierta reciente; admite turnos que pasan de medianoche."""
        ultimo = self._repositorio.ultimo_ponche(empleado, momento)
        abierta = ultimo is not None and ultimo.tipo == Ponche.ENTRADA and momento - ultimo.momento <= self.TURNO_MAXIMO
        return Ponche.SALIDA if abierta else Ponche.ENTRADA

    def es_reciente(self, empleado: int, momento: datetime) -> bool:
        """Indica si el empleado acaba de ponchar."""
        ultimo = self._repositorio.ultimo_ponche(empleado, momento)
        return ultimo is not None and momento - ultimo.momento < self.ESPERA

    def ponchar(self, empleado: Empleado, momento: datetime) -> Ponche:
        """Registra el ponche que corresponde tras reconocer el rostro."""
        tipo = self.siguiente_tipo(empleado.numero, momento)
        return self._guardar(Ponche(None, empleado, momento, tipo, "Rostro"))

    def ponchar_a_mano(self, empleado: Empleado, momento: datetime, tipo: str, motivo: str) -> Ponche:
        """Registra una corrección; exige un motivo y no admite fechas futuras."""
        if not motivo.strip():
            raise ValueError("Escribe el motivo de la corrección.")
        if momento > datetime.now():
            raise ValueError("La fecha y la hora no pueden ser futuras.")
        return self._guardar(Ponche(None, empleado, momento, tipo, "Manual", motivo.strip()))

    def _guardar(self, ponche: Ponche) -> Ponche:
        """Guarda el ponche y lo devuelve con su número."""
        numero = self._repositorio.guardar_ponche(ponche)
        return Ponche(numero, ponche.empleado, ponche.momento, ponche.tipo, ponche.origen, ponche.nota)
