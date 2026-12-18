"""Preferencias de la aplicación."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Ajustes:
    """Opciones que el usuario puede cambiar."""

    camara: int = 0
    sensibilidad: int = 70  # seguridad mínima, en %, para aceptar un rostro
    peso_nuevo: float = 0.35  # peso de cada fotograma; menos es más estable
    guardar_sesiones: bool = True
    organizacion: str = ""

    @classmethod
    def cargar(cls, ruta: Path) -> "Ajustes":
        """Lee los ajustes; si faltan o están dañados, usa los de fábrica."""
        ajustes = cls()
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8"))
            for nombre, inicial in asdict(ajustes).items():
                if type(datos.get(nombre)) is type(inicial):
                    setattr(ajustes, nombre, datos[nombre])
        except (OSError, ValueError, AttributeError):
            return cls()
        return ajustes

    def guardar(self, ruta: Path) -> None:
        """Escribe los ajustes."""
        ruta.write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")
