"""Suavizado temporal de las emociones para evitar parpadeos en video."""

from src.resultado import Resultado


class Suavizador:
    """Sigue cada rostro entre fotogramas y promedia sus probabilidades."""

    def __init__(self, peso_nuevo: float = 0.35, solapamiento_minimo: float = 0.3) -> None:
        """Define cuánto pesa el fotograma nuevo y cuándo dos rostros son el mismo."""
        self._peso_nuevo = peso_nuevo
        self._solapamiento_minimo = solapamiento_minimo
        self._anteriores: list[Resultado] = []

    def suavizar(self, resultados: list[Resultado]) -> list[Resultado]:
        """Mezcla cada resultado con el del mismo rostro en el fotograma anterior."""
        disponibles = list(self._anteriores)
        self._anteriores = [self._mezclar(actual, disponibles) for actual in resultados]
        return self._anteriores

    def _mezclar(self, actual: Resultado, disponibles: list[Resultado]) -> Resultado:
        """Combina un resultado con su anterior, que deja de estar disponible."""
        indice = self._buscar(actual, disponibles)
        if indice is None:
            return actual
        previo = disponibles.pop(indice)
        mezcla = self._peso_nuevo * actual.probabilidades + (1 - self._peso_nuevo) * previo.probabilidades
        return Resultado(actual.rostro, mezcla)

    def _buscar(self, actual: Resultado, disponibles: list[Resultado]) -> int | None:
        """Devuelve la posición del rostro anterior que más se solapa, si lo hay."""
        solapes = [actual.rostro.solapamiento(previo.rostro) for previo in disponibles]
        if not solapes or max(solapes) < self._solapamiento_minimo:
            return None
        return solapes.index(max(solapes))
