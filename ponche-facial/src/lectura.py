"""Lo que se sabe de un rostro en un fotograma."""

from dataclasses import dataclass

import numpy as np

from src.rostro import Rostro


@dataclass(frozen=True)
class Lectura:
    """Rostro con su huella y el empleado al que corresponde, si se reconoce."""

    rostro: Rostro
    huella: np.ndarray
    empleado_id: int | None
