"""Página donde ponchan los empleados."""

import time
from datetime import datetime, timedelta

import numpy as np
from PySide6.QtCore import QLocale, QTimer
from PySide6.QtWidgets import QApplication, QHBoxLayout, QVBoxLayout, QWidget

from src.componentes import Componentes
from src.contexto import Contexto
from src.fase import Fase
from src.flujo_ponche import FlujoPonche
from src.lectura import Lectura
from src.paso_ponche import PasoPonche
from src.tabla import Tabla
from src.vista_camara import VistaCamara


class PaginaPonche(QWidget):
    """Guía a la persona, registra su ponche y muestra los de hoy."""

    INVITACION = "Inicia la cámara para empezar a ponchar."
    CONFIRMACION = 4.0  # segundos que se muestra el ponche registrado
    MENSAJES = {
        Fase.SIN_ROSTRO: ("Acércate a la cámara", "Mira de frente para ponchar"),
        Fase.VARIOS: ("Una persona a la vez", "Los demás deben apartarse de la cámara"),
        Fase.LEJOS: ("Acércate un poco más", "Tu rostro se ve muy pequeño"),
        Fase.IDENTIFICANDO: ("Identificando", "Mira de frente y no te muevas"),
        Fase.DESCONOCIDO: ("Rostro no reconocido", "Busca mejor luz o pide ayuda al administrador"),
        Fase.RECIENTE: ("Ya ponchaste, {nombre}", "Espera un minuto para volver a ponchar"),
        Fase.GIRAR: ("Gira la cabeza a tu {lado}", "Hola, {nombre}. Así comprobamos que no es una foto"),
        Fase.VOLVER: ("Vuelve a mirar al frente", "Casi está, {nombre}"),
    }

    def __init__(self, contexto: Contexto) -> None:
        """Construye la página con la cámara apagada."""
        super().__init__()
        self.setObjectName("pagina")
        self._contexto = contexto
        self._flujo: FlujoPonche | None = None
        self._confirmado_hasta, self._reanudar = 0.0, False
        self._construir()
        contexto.camara.cuadro.connect(self._mostrar_cuadro)
        contexto.camara.lecturas.connect(self._recibir)
        contexto.camara.fallo.connect(self._fallar)
        self._reloj_pantalla = QTimer(self)
        self._reloj_pantalla.timeout.connect(self._actualizar_hora)
        self._reloj_pantalla.start(1000)
        self._actualizar_hora()
        self.actualizar()

    def _construir(self) -> None:
        """Coloca la cámara, las instrucciones y la lista de hoy."""
        self._boton = Componentes.boton("Iniciar cámara", self.alternar, "F5", "Enciende o apaga la cámara", principal=True)
        self._vista = VistaCamara(self.INVITACION)
        self._hora, self._fecha = Componentes.texto("", "reloj"), Componentes.texto("", "secundario")
        self._titulo, self._detalle = Componentes.texto("", "valor"), Componentes.texto("", "secundario")
        for texto in (self._titulo, self._detalle):
            texto.setWordWrap(True)
        panel = Componentes.panel(self._hora, self._fecha, self._titulo, self._detalle)
        panel.layout().insertSpacing(2, 28)
        panel.layout().addStretch(1)
        panel.setFixedWidth(340)
        centro = QHBoxLayout()
        centro.setSpacing(16)
        centro.addWidget(self._vista, 1)
        centro.addWidget(panel)
        self._tabla = Tabla(("Hora", "Empleado", "Departamento", "Tipo"), 1)
        self._tabla.setFixedHeight(194)
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 18, 24, 18)
        columna.setSpacing(14)
        columna.addLayout(Componentes.cabecera("Ponche", self._boton))
        columna.addLayout(centro, 1)
        columna.addWidget(Componentes.texto("Ponches de hoy", "seccion"))
        columna.addWidget(self._tabla)

    def alternar(self) -> None:
        """Enciende o apaga la cámara."""
        if self._contexto.camara.activo:
            self._apagar()
        else:
            self.encender(self._contexto.ajustes.camara)

    def encender(self, fuente: int | str) -> None:
        """Empieza a atender a los empleados."""
        self._flujo = FlujoPonche(self._es_reciente, self._contexto.ajustes.pedir_giro)
        self._confirmado_hasta = 0.0
        self._vista.avisar("Abriendo la cámara...")
        self._decir("Preparando la cámara", "")
        self._boton.setText("Apagar cámara")
        self._contexto.camara.iniciar(fuente)

    def salir(self) -> None:
        """Apaga la cámara al cambiar de página y recuerda si estaba encendida."""
        self._reanudar = self._contexto.camara.activo
        self._apagar()

    def entrar(self) -> None:
        """Actualiza los datos y vuelve a encender la cámara si lo estaba."""
        self.actualizar()
        if self._reanudar:
            self.encender(self._contexto.ajustes.camara)

    def actualizar(self) -> None:
        """Muestra los ponches de hoy y el mensaje inicial."""
        hoy = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        ponches = [uno for uno in self._contexto.repositorio.listar_ponches(hoy, hoy + timedelta(days=1)) if not uno.anulado]
        self._tabla.mostrar([
            (uno, (uno.momento.strftime("%H:%M"), uno.empleado.nombre, uno.empleado.departamento, uno.tipo), False)
            for uno in reversed(ponches)
        ])
        if not self._contexto.camara.activo:
            self._mostrar_reposo()

    def _mostrar_reposo(self) -> None:
        """Explica qué hacer con la cámara apagada."""
        if any(empleado.activo and empleado.tiene_rostro for empleado in self._contexto.empleados.values()):
            self._decir("Cámara apagada", "Pulsa Iniciar cámara para ponchar")
        else:
            self._decir("Faltan los empleados", "Agrégalos y registra su rostro en la página Empleados")

    def _apagar(self) -> None:
        """Deja la página en reposo."""
        self._contexto.camara.detener()
        self._boton.setText("Iniciar cámara")
        self._vista.avisar(self.INVITACION)
        self._mostrar_reposo()

    def _es_reciente(self, empleado: int) -> bool:
        """Consulta si el empleado acaba de ponchar."""
        return self._contexto.asistencia.es_reciente(empleado, datetime.now())

    def _mostrar_cuadro(self, cuadro: np.ndarray) -> None:
        """Muestra un fotograma, salvo que la cámara la use otra ventana."""
        if self.isVisible():
            self._vista.mostrar(cuadro)

    def _recibir(self, lecturas: list[Lectura]) -> None:
        """Avanza en el proceso con las lecturas nuevas."""
        ahora = time.monotonic()
        if not self.isVisible() or self._flujo is None:
            return
        self._vista.senalar(lecturas)
        if ahora < self._confirmado_hasta:
            return
        paso = self._flujo.procesar(lecturas, ahora)
        if paso.fase is Fase.LISTO:
            self._registrar(paso.empleado_id)
            self._confirmado_hasta = ahora + self.CONFIRMACION
        else:
            self._explicar(paso)

    def _registrar(self, numero: int) -> None:
        """Guarda el ponche y lo confirma con texto y sonido."""
        ponche = self._contexto.asistencia.ponchar(self._contexto.empleados[numero], datetime.now())
        self.actualizar()
        self._decir(f"{ponche.tipo} registrada", f"{ponche.empleado.nombre}, {ponche.momento:%H:%M}")
        QApplication.beep()

    def _explicar(self, paso: PasoPonche) -> None:
        """Muestra la instrucción de la fase actual."""
        empleado = self._contexto.empleados.get(paso.empleado_id)
        datos = {"nombre": empleado.nombre.split()[0] if empleado else "", "lado": "izquierda" if paso.lado < 0 else "derecha"}
        titulo, detalle = self.MENSAJES[paso.fase]
        self._decir(titulo.format(**datos), detalle.format(**datos))

    def _fallar(self, mensaje: str) -> None:
        """Explica por qué no hay imagen."""
        if self.isVisible():
            self._apagar()
            self._vista.avisar(mensaje)

    def _decir(self, titulo: str, detalle: str) -> None:
        """Cambia la instrucción."""
        self._titulo.setText(titulo)
        self._detalle.setText(detalle)

    def _actualizar_hora(self) -> None:
        """Muestra la hora y la fecha del equipo."""
        ahora = datetime.now()
        self._hora.setText(f"{ahora:%H:%M}")
        self._fecha.setText(QLocale(QLocale.Language.Spanish).toString(ahora.date(), "dddd, d 'de' MMMM 'de' yyyy").capitalize())
