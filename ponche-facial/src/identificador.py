"""Búsqueda del empleado al que pertenece una huella."""

import numpy as np


class Identificador:
    """Compara una huella con las registradas; ante la duda, no identifica."""

    VENTAJA = 0.05

    def __init__(self, umbral: float) -> None:
        """El umbral es el parecido mínimo, entre 0 y 1."""
        self.umbral = umbral
        self._datos: tuple[np.ndarray, np.ndarray] | None = None

    def cargar(self, huellas: list[tuple[int, np.ndarray]]) -> None:
        """Sustituye las huellas conocidas, dadas como pares de empleado y vector."""
        if not huellas:
            self._datos = None
            return
        self._datos = np.array([empleado for empleado, _ in huellas]), np.stack([vector for _, vector in huellas])

    def identificar(self, huella: np.ndarray) -> int | None:
        """Devuelve el empleado si el parecido es suficiente y claramente mayor que con cualquier otro."""
        datos = self._datos
        if datos is None:
            return None
        empleados, vectores = datos
        parecidos = vectores @ huella
        mejor = int(parecidos.argmax())
        otros = parecidos[empleados != empleados[mejor]]
        segundo = float(otros.max()) if len(otros) else -1.0
        if parecidos[mejor] < self.umbral or parecidos[mejor] - segundo < self.VENTAJA:
            return None
        return int(empleados[mejor])
