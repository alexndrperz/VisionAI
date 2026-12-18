"""Lectura y escritura de imágenes en rutas con acentos."""

from pathlib import Path

import cv2
import numpy as np


class ArchivoImagen:
    """Lee y guarda imágenes; cv2.imread falla en Windows con rutas no ASCII."""

    @staticmethod
    def leer(ruta: Path) -> np.ndarray:
        """Lee una imagen a color o lanza ValueError si no es válida."""
        if not ruta.is_file():
            raise ValueError(f"No existe el archivo {ruta}")
        datos = np.fromfile(ruta, dtype=np.uint8)
        imagen = cv2.imdecode(datos, cv2.IMREAD_COLOR) if datos.size else None
        if imagen is None:
            raise ValueError(f"El archivo no es una imagen válida, {ruta}")
        return imagen

    @staticmethod
    def guardar(ruta: Path, imagen: np.ndarray) -> None:
        """Guarda la imagen y crea la carpeta si hace falta."""
        ruta.parent.mkdir(parents=True, exist_ok=True)
        cv2.imencode(ruta.suffix, imagen)[1].tofile(ruta)
