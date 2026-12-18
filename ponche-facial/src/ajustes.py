"""Preferencias de la aplicación."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Ajustes:
    """Opciones que el administrador puede cambiar."""

    camara: int = 0
    umbral: float = 0.5  # parecido mínimo para reconocer a un empleado
    pedir_giro: bool = True
    camara_al_abrir: bool = False
    organizacion: str = ""
    clave: str = ""

    @classmethod
    def cargar(cls, ruta: Path) -> "Ajustes":
        """Lee los ajustes; sin archivo usa los de fábrica, y si está dañado lanza ValueError."""
        ajustes = cls()
        if not ruta.exists():
            return ajustes
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        if not isinstance(datos, dict):
            raise ValueError("El archivo de ajustes no es válido.")
        for nombre, inicial in asdict(ajustes).items():
            if type(datos.get(nombre)) is type(inicial):
                setattr(ajustes, nombre, datos[nombre])
        return ajustes

    def guardar(self, ruta: Path) -> None:
        """Escribe primero un archivo temporal, para no dañar el actual si algo falla."""
        temporal = ruta.with_suffix(".tmp")
        temporal.write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")
        temporal.replace(ruta)
