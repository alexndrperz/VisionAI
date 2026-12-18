"""Exportación de tablas a CSV."""

import csv
from pathlib import Path


class ExportadorCsv:
    """Escribe un archivo que Excel abre con los acentos correctos."""

    @classmethod
    def exportar(cls, columnas: tuple[str, ...], filas: list[list[str]], ruta: Path) -> None:
        """Guarda los títulos y las filas."""
        with ruta.open("w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(columnas)
            escritor.writerows([[cls._proteger(texto) for texto in fila] for fila in filas])

    @staticmethod
    def _proteger(texto: str) -> str:
        """Evita que Excel ejecute como fórmula un texto escrito por alguien."""
        return f"'{texto}" if len(texto) > 1 and texto[0] in "=+-@" else texto
