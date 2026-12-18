"""Almacenamiento en SQLite."""

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

import numpy as np

from src.empleado import Empleado
from src.ponche import Ponche
from src.repositorio import Repositorio


class RepositorioSqlite(Repositorio):
    """Guarda los datos en un archivo local."""

    ESQUEMA = """
        CREATE TABLE IF NOT EXISTS empleados (
            id INTEGER PRIMARY KEY, codigo TEXT NOT NULL UNIQUE COLLATE NOCASE, nombre TEXT NOT NULL,
            departamento TEXT NOT NULL, activo INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS huellas (
            id INTEGER PRIMARY KEY, empleado_id INTEGER NOT NULL REFERENCES empleados(id), vector BLOB NOT NULL);
        CREATE TABLE IF NOT EXISTS ponches (
            id INTEGER PRIMARY KEY, empleado_id INTEGER NOT NULL REFERENCES empleados(id), momento TEXT NOT NULL,
            tipo TEXT NOT NULL CHECK (tipo IN ('Entrada', 'Salida')), origen TEXT NOT NULL, nota TEXT NOT NULL,
            anulado INTEGER NOT NULL DEFAULT 0);
        CREATE INDEX IF NOT EXISTS ponches_momento ON ponches (momento);
        CREATE INDEX IF NOT EXISTS ponches_empleado ON ponches (empleado_id, momento);
    """
    EMPLEADO = "e.id, e.codigo, e.nombre, e.departamento, e.activo, EXISTS (SELECT 1 FROM huellas h WHERE h.empleado_id = e.id)"
    PONCHE = f"SELECT p.id, p.momento, p.tipo, p.origen, p.nota, p.anulado, {EMPLEADO} FROM ponches p JOIN empleados e ON e.id = p.empleado_id"

    def __init__(self, ruta: Path) -> None:
        """Abre el archivo y crea las tablas que falten."""
        self._conexion = sqlite3.connect(ruta)
        self._conexion.execute("PRAGMA foreign_keys = ON")
        self._conexion.execute("PRAGMA secure_delete = ON")  # una huella borrada no debe quedar en el archivo
        self._conexion.executescript(self.ESQUEMA)

    def guardar_empleado(self, empleado: Empleado) -> int:
        """Crea o actualiza un empleado."""
        datos = (empleado.codigo, empleado.nombre, empleado.departamento, empleado.activo)
        try:
            with self._conexion:
                if empleado.numero is None:
                    consulta = "INSERT INTO empleados (codigo, nombre, departamento, activo) VALUES (?, ?, ?, ?)"
                    return self._conexion.execute(consulta, datos).lastrowid
                consulta = "UPDATE empleados SET codigo = ?, nombre = ?, departamento = ?, activo = ? WHERE id = ?"
                self._conexion.execute(consulta, (*datos, empleado.numero))
                return empleado.numero
        except sqlite3.IntegrityError as error:
            raise ValueError(f"El código {empleado.codigo} ya pertenece a otro empleado.") from error

    def listar_empleados(self) -> list[Empleado]:
        """Devuelve todos los empleados por nombre."""
        consulta = f"SELECT {self.EMPLEADO} FROM empleados e ORDER BY e.nombre COLLATE NOCASE"
        return [self._a_empleado(fila) for fila in self._conexion.execute(consulta)]

    def guardar_huellas(self, empleado: int, huellas: list[np.ndarray]) -> None:
        """Sustituye las huellas de un empleado."""
        filas = [(empleado, huella.astype(np.float32).tobytes()) for huella in huellas]
        with self._conexion:
            self._conexion.execute("DELETE FROM huellas WHERE empleado_id = ?", (empleado,))
            self._conexion.executemany("INSERT INTO huellas (empleado_id, vector) VALUES (?, ?)", filas)

    def listar_huellas(self) -> list[tuple[int, np.ndarray]]:
        """Devuelve las huellas de los empleados activos."""
        consulta = "SELECT h.empleado_id, h.vector FROM huellas h JOIN empleados e ON e.id = h.empleado_id WHERE e.activo"
        return [(empleado, np.frombuffer(vector, np.float32)) for empleado, vector in self._conexion.execute(consulta)]

    def guardar_ponche(self, ponche: Ponche) -> int:
        """Añade un ponche."""
        consulta = "INSERT INTO ponches (empleado_id, momento, tipo, origen, nota, anulado) VALUES (?, ?, ?, ?, ?, ?)"
        datos = (ponche.empleado.numero, self._a_texto(ponche.momento), ponche.tipo, ponche.origen, ponche.nota, ponche.anulado)
        with self._conexion:
            return self._conexion.execute(consulta, datos).lastrowid

    def anular_ponche(self, numero: int, anulado: bool) -> None:
        """Anula o restaura un ponche."""
        with self._conexion:
            self._conexion.execute("UPDATE ponches SET anulado = ? WHERE id = ?", (anulado, numero))

    def listar_ponches(self, desde: datetime, hasta: datetime) -> list[Ponche]:
        """Devuelve los ponches de un período."""
        consulta = f"{self.PONCHE} WHERE p.momento >= ? AND p.momento < ? ORDER BY p.momento, p.id"
        filas = self._conexion.execute(consulta, (self._a_texto(desde), self._a_texto(hasta)))
        return [self._a_ponche(fila) for fila in filas]

    def ultimo_ponche(self, empleado: int, hasta: datetime) -> Ponche | None:
        """Devuelve el último ponche válido hasta un momento."""
        consulta = (f"{self.PONCHE} WHERE p.empleado_id = ? AND p.momento <= ? AND NOT p.anulado"
                    " ORDER BY p.momento DESC, p.id DESC LIMIT 1")
        fila = self._conexion.execute(consulta, (empleado, self._a_texto(hasta))).fetchone()
        return self._a_ponche(fila) if fila else None

    def borrar_ponches(self) -> int:
        """Borra todos los ponches."""
        with self._conexion:
            return self._conexion.execute("DELETE FROM ponches").rowcount

    def respaldar(self, ruta: str) -> None:
        """Copia la base de datos aunque esté en uso."""
        with closing(sqlite3.connect(ruta)) as copia:
            self._conexion.backup(copia)

    def cerrar(self) -> None:
        """Cierra la conexión."""
        self._conexion.close()

    @staticmethod
    def _a_texto(momento: datetime) -> str:
        """Escribe el momento con un formato fijo, que se ordena bien como texto."""
        return momento.strftime("%Y-%m-%dT%H:%M:%S")

    @staticmethod
    def _a_empleado(fila: tuple) -> Empleado:
        """Convierte una fila en empleado."""
        numero, codigo, nombre, departamento, activo, rostro = fila
        return Empleado(numero, codigo, nombre, departamento, bool(activo), bool(rostro))

    @classmethod
    def _a_ponche(cls, fila: tuple) -> Ponche:
        """Convierte una fila en ponche."""
        numero, momento, tipo, origen, nota, anulado = fila[:6]
        empleado = cls._a_empleado(fila[6:])
        return Ponche(numero, empleado, datetime.fromisoformat(momento), tipo, origen, nota, bool(anulado))
