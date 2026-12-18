"""Captura guiada del rostro de un empleado."""

import numpy as np

from src.lectura import Lectura


class RegistroRostro:
    """Reúne tres huellas de frente y una girando un poco hacia cada lado."""

    ANCHO_MINIMO = 130
    PARECIDO_MINIMO = 0.4
    ETAPAS = (
        ("Mira de frente a la cámara", -0.12, 0.12),
        ("Mantén la mirada al frente", -0.12, 0.12),
        ("Un momento más, sin moverte", -0.12, 0.12),
        ("Gira un poco hacia tu izquierda", -0.34, -0.15),
        ("Gira un poco hacia tu derecha", 0.15, 0.34),
    )

    def __init__(self, pausa: float = 0.6) -> None:
        """La pausa, en segundos, evita capturar dos veces el mismo gesto."""
        self._pausa, self._ultima = pausa, 0.0
        self.huellas: list[np.ndarray] = []
        self.reconocidos: set[int] = set()

    @property
    def completo(self) -> bool:
        """Indica si ya están todas las huellas."""
        return len(self.huellas) == len(self.ETAPAS)

    def procesar(self, lecturas: list[Lectura], ahora: float) -> str:
        """Captura si el gesto es el pedido y devuelve la instrucción que hay que mostrar."""
        if self.completo:
            return "Rostro capturado"
        if not lecturas:
            return "No se ve ningún rostro"
        if len(lecturas) > 1:
            return "Debe haber una sola persona frente a la cámara"
        lectura = lecturas[0]
        if lectura.rostro.ancho < self.ANCHO_MINIMO:
            return "Acércate un poco más"
        instruccion, minimo, maximo = self.ETAPAS[len(self.huellas)]
        if minimo <= lectura.rostro.giro <= maximo and ahora - self._ultima >= self._pausa:
            if self.huellas and float(self.huellas[0] @ lectura.huella) < self.PARECIDO_MINIMO:
                return "Debe ser siempre la misma persona, con buena luz"
            self._guardar(lectura, ahora)
        return "Rostro capturado" if self.completo else instruccion

    def _guardar(self, lectura: Lectura, ahora: float) -> None:
        """Añade la huella y anota si ya pertenecía a otro empleado."""
        self.huellas.append(lectura.huella)
        self._ultima = ahora
        if lectura.empleado_id is not None:
            self.reconocidos.add(lectura.empleado_id)
