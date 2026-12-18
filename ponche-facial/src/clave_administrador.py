"""Clave que protege la administración."""

import hashlib
import hmac
import os
import time


class ClaveAdministrador:
    """Comprueba la clave sin guardarla y frena los intentos repetidos."""

    LARGO_MINIMO = 4
    INTENTOS = 5
    BLOQUEO = 30.0

    def __init__(self, guardada: str) -> None:
        """Recibe la clave cifrada, o un texto vacío si aún no hay."""
        self.guardada = guardada
        self._fallos, self._libre_desde = 0, 0.0

    @property
    def existe(self) -> bool:
        """Indica si ya se creó una clave."""
        return bool(self.guardada)

    def crear(self, clave: str) -> None:
        """Cifra una clave nueva con una sal aleatoria."""
        if len(clave) < self.LARGO_MINIMO:
            raise ValueError(f"La clave debe tener al menos {self.LARGO_MINIMO} caracteres.")
        sal = os.urandom(16)
        self.guardada = f"{sal.hex()}${self._cifrar(clave, sal).hex()}"

    def comprobar(self, clave: str) -> None:
        """Lanza ValueError si la clave no es correcta o hay que esperar."""
        espera = self._libre_desde - time.monotonic()
        if espera > 0:
            raise ValueError(f"Demasiados intentos. Espera {int(espera) + 1} segundos.")
        sal, cifrada = (bytes.fromhex(parte) for parte in self.guardada.split("$"))
        if hmac.compare_digest(self._cifrar(clave, sal), cifrada):
            self._fallos = 0
            return
        self._fallos += 1
        if self._fallos >= self.INTENTOS:
            self._fallos, self._libre_desde = 0, time.monotonic() + self.BLOQUEO
        raise ValueError("La clave no es correcta.")

    @staticmethod
    def _cifrar(clave: str, sal: bytes) -> bytes:
        """Deriva un valor lento de calcular, para dificultar que se adivine."""
        return hashlib.scrypt(clave.encode(), salt=sal, n=2**14, r=8, p=1)
