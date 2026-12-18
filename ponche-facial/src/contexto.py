"""Servicios que comparten las páginas."""

from pathlib import Path

from src.ajustes import Ajustes
from src.analizador import Analizador
from src.clave_administrador import ClaveAdministrador
from src.controlador_camara import ControladorCamara
from src.empleado import Empleado
from src.identificador import Identificador
from src.repositorio import Repositorio
from src.servicio_asistencia import ServicioAsistencia


class Contexto:
    """Reúne datos, reglas, cámara y ajustes."""

    def __init__(self, repositorio: Repositorio, ajustes: Ajustes, ruta_ajustes: Path, carpeta_modelos: Path) -> None:
        """Crea los servicios y carga los empleados."""
        self.repositorio, self.ajustes, self._ruta_ajustes = repositorio, ajustes, ruta_ajustes
        self.asistencia = ServicioAsistencia(repositorio)
        self.clave = ClaveAdministrador(ajustes.clave)
        self._identificador = Identificador(ajustes.umbral)
        self.camara = ControladorCamara(Analizador(carpeta_modelos, self._identificador))
        self.empleados: dict[int, Empleado] = {}
        self.recargar_empleados()

    def recargar_empleados(self) -> None:
        """Actualiza los empleados y los rostros conocidos tras un cambio."""
        self.empleados = {empleado.numero: empleado for empleado in self.repositorio.listar_empleados()}
        self._identificador.cargar(self.repositorio.listar_huellas())

    def guardar_ajustes(self) -> None:
        """Aplica y guarda los ajustes, incluida la clave."""
        self.ajustes.clave = self.clave.guardada
        self._identificador.umbral = self.ajustes.umbral
        self.ajustes.guardar(self._ruta_ajustes)

    def cerrar(self) -> None:
        """Apaga la cámara y cierra los datos."""
        self.camara.detener()
        self.repositorio.cerrar()
