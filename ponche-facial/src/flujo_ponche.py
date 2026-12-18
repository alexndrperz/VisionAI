"""Proceso que lleva de un rostro en cámara a un ponche."""

import random
from collections.abc import Callable

from src.fase import Fase
from src.lectura import Lectura
from src.paso_ponche import PasoPonche


class FlujoPonche:
    """Identifica, pide un giro al azar y vuelve a identificar; así una foto no basta para ponchar."""

    ANCHO_MINIMO = 110
    DE_FRENTE = 0.16
    GIRO_MINIMO = 0.32
    CONFIRMACIONES = 4
    RECHAZOS = 12
    TOLERANCIA = 0.8  # segundos sin ver el rostro antes de empezar de nuevo
    PLAZO = 10.0  # segundos para completar el giro

    def __init__(self, es_reciente: Callable[[int], bool], pedir_giro: bool = True,
                 elegir_lado: Callable[[], int] = lambda: random.choice((-1, 1))) -> None:
        """Recibe cómo saber si alguien acaba de ponchar y si se exige el giro."""
        self._es_reciente, self._pedir_giro, self._elegir_lado = es_reciente, pedir_giro, elegir_lado
        self._visto = 0.0
        self.reiniciar()

    def reiniciar(self) -> None:
        """Olvida a la persona actual."""
        self._paso = PasoPonche(Fase.SIN_ROSTRO)
        self._anterior: Lectura | None = None
        self._aciertos = self._fallos = 0
        self._candidato: int | None = None
        self._limite = 0.0

    def procesar(self, lecturas: list[Lectura], ahora: float) -> PasoPonche:
        """Avanza con las lecturas de un fotograma; LISTO se devuelve una sola vez."""
        if not lecturas:
            if ahora - self._visto > self.TOLERANCIA:
                self.reiniciar()
            return self._paso
        self._visto = ahora
        principal = lecturas[0]
        if len(lecturas) > 1 and lecturas[1].rostro.area > principal.rostro.area * 0.5:
            return self._interrumpir(Fase.VARIOS)
        if principal.rostro.ancho < self.ANCHO_MINIMO:
            return self._interrumpir(Fase.LEJOS)
        if self._anterior and principal.rostro.solapamiento(self._anterior.rostro) < 0.15:
            self.reiniciar()
        self._anterior = principal
        self._paso = self._avanzar(principal, ahora)
        if self._paso.fase is Fase.LISTO:
            listo = self._paso
            self.reiniciar()
            return listo
        return self._paso

    def _interrumpir(self, fase: Fase) -> PasoPonche:
        """Cancela lo avanzado y explica el motivo."""
        self.reiniciar()
        self._paso = PasoPonche(fase)
        return self._paso

    def _avanzar(self, lectura: Lectura, ahora: float) -> PasoPonche:
        """Aplica la regla de la fase actual."""
        if self._paso.fase in (Fase.GIRAR, Fase.VOLVER) and ahora > self._limite:
            self.reiniciar()
        if self._paso.fase is Fase.GIRAR:
            return self._comprobar_giro(lectura)
        if self._paso.fase is Fase.VOLVER:
            return self._comprobar_regreso(lectura)
        return self._identificar(lectura, ahora)

    def _identificar(self, lectura: Lectura, ahora: float) -> PasoPonche:
        """Exige varias lecturas seguidas de la misma persona, de frente."""
        if abs(lectura.rostro.giro) > self.DE_FRENTE:
            return PasoPonche(Fase.IDENTIFICANDO)
        if not self._confirmar(lectura.empleado_id):
            return PasoPonche(Fase.DESCONOCIDO if self._fallos >= self.RECHAZOS else Fase.IDENTIFICANDO)
        empleado = self._candidato
        if self._es_reciente(empleado):
            return PasoPonche(Fase.RECIENTE, empleado)
        if not self._pedir_giro:
            return PasoPonche(Fase.LISTO, empleado)
        self._limite = ahora + self.PLAZO
        return PasoPonche(Fase.GIRAR, empleado, self._elegir_lado())

    def _confirmar(self, empleado: int | None) -> bool:
        """Cuenta coincidencias seguidas; cualquier cambio empieza de cero."""
        if empleado is None:
            self._aciertos, self._candidato, self._fallos = 0, None, self._fallos + 1
            return False
        self._aciertos = self._aciertos + 1 if empleado == self._candidato else 1
        self._candidato, self._fallos = empleado, 0
        return self._aciertos >= self.CONFIRMACIONES

    def _comprobar_giro(self, lectura: Lectura) -> PasoPonche:
        """Espera el giro hacia el lado pedido."""
        if lectura.rostro.giro * self._paso.lado < self.GIRO_MINIMO:
            return self._paso
        self._aciertos = 0
        return PasoPonche(Fase.VOLVER, self._paso.empleado_id)

    def _comprobar_regreso(self, lectura: Lectura) -> PasoPonche:
        """Comprueba, otra vez de frente, que sigue siendo la misma persona."""
        esperado = self._paso.empleado_id
        if abs(lectura.rostro.giro) > self.DE_FRENTE or lectura.empleado_id is None:
            return self._paso
        if lectura.empleado_id != esperado:
            self.reiniciar()
            return PasoPonche(Fase.IDENTIFICANDO)
        return PasoPonche(Fase.LISTO, esperado) if self._confirmar(esperado) else self._paso
