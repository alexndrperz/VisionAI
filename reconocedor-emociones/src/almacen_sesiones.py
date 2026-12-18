"""Historial de sesiones en una base de datos local."""

import sqlite3
from datetime import datetime
from pathlib import Path

import numpy as np

from src.clasificador_emociones import ClasificadorEmociones
from src.sesion import Sesion


class AlmacenSesiones:
    """Guarda solo mediciones, nunca imágenes."""

    def __init__(self, ruta: Path) -> None:
        """Abre la base de datos y la crea si no existe."""
        self._conexion = sqlite3.connect(ruta)
        with self._conexion:
            self._conexion.execute(
                "CREATE TABLE IF NOT EXISTS sesiones (id INTEGER PRIMARY KEY, inicio TEXT, fuente TEXT,"
                " rostros INTEGER, duracion REAL, predominante TEXT, segundos BLOB, probabilidades BLOB)"
            )

    def guardar(self, sesion: Sesion) -> int:
        """Añade una sesión y devuelve su número."""
        fila = (
            sesion.inicio.isoformat(), sesion.fuente, sesion.rostros_maximos, sesion.duracion, sesion.predominante,
            sesion.segundos.astype(np.float32).tobytes(), sesion.probabilidades.astype(np.float32).tobytes(),
        )
        with self._conexion:
            return self._conexion.execute("INSERT INTO sesiones VALUES (NULL, ?, ?, ?, ?, ?, ?, ?)", fila).lastrowid

    def listar(self) -> list[tuple]:
        """Devuelve número, inicio, fuente, duración, predominante y rostros, de la más reciente a la más antigua."""
        consulta = "SELECT id, inicio, fuente, duracion, predominante, rostros FROM sesiones ORDER BY inicio DESC"
        return [(fila[0], datetime.fromisoformat(fila[1]), *fila[2:]) for fila in self._conexion.execute(consulta)]

    def leer(self, numero: int) -> Sesion:
        """Recupera una sesión completa."""
        consulta = "SELECT inicio, fuente, rostros, segundos, probabilidades FROM sesiones WHERE id = ?"
        inicio, fuente, rostros, segundos, valores = self._conexion.execute(consulta, (numero,)).fetchone()
        matriz = np.frombuffer(valores, np.float32).reshape(-1, len(ClasificadorEmociones.EMOCIONES))
        return Sesion(datetime.fromisoformat(inicio), fuente, rostros, np.frombuffer(segundos, np.float32), matriz)

    def eliminar(self, numero: int) -> None:
        """Borra una sesión."""
        with self._conexion:
            self._conexion.execute("DELETE FROM sesiones WHERE id = ?", (numero,))

    def vaciar(self) -> None:
        """Borra todo el historial."""
        with self._conexion:
            self._conexion.execute("DELETE FROM sesiones")

    def cerrar(self) -> None:
        """Cierra la base de datos."""
        self._conexion.close()
