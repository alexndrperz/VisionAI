"""Exportación de una sesión a CSV."""

import csv
from pathlib import Path

import numpy as np

from src.clasificador_emociones import ClasificadorEmociones
from src.sesion import Sesion


class ExportadorCsv:
    """Escribe una fila por medición, lista para Excel."""

    @staticmethod
    def exportar(sesion: Sesion, ruta: Path) -> None:
        """Guarda la sesión; las celdas quedan vacías donde no hubo rostros."""
        with ruta.open("w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["Segundo", *ClasificadorEmociones.EMOCIONES])
            for segundo, fila in zip(sesion.segundos, sesion.probabilidades):
                valores = ["" if np.isnan(valor) else f"{valor:.4f}" for valor in fila]
                escritor.writerow([f"{segundo:.2f}", *valores])
