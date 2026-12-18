"""Ventana para registrar el rostro de un empleado."""

import time

from PySide6.QtWidgets import QCheckBox, QProgressBar, QWidget

from src.componentes import Componentes
from src.contexto import Contexto
from src.dialogo import Dialogo
from src.empleado import Empleado
from src.lectura import Lectura
from src.registro_rostro import RegistroRostro
from src.vista_camara import VistaCamara


class DialogoRostro(Dialogo):
    """Pide el consentimiento, guía la captura y guarda las huellas."""

    def __init__(self, padre: QWidget, contexto: Contexto, empleado: Empleado) -> None:
        """Construye la ventana con la cámara apagada."""
        super().__init__(padre, f"Registrar rostro, {empleado.nombre}", "Guardar rostro")
        self._contexto, self._empleado, self._registro = contexto, empleado, RegistroRostro()
        self._vista = VistaCamara("Confirma el consentimiento para encender la cámara.")
        self._vista.setMinimumSize(640, 360)
        self._instruccion = Componentes.texto("Antes de empezar", "titulo")
        self._avance = QProgressBar(maximum=len(RegistroRostro.ETAPAS), textVisible=False)
        self._consentimiento = QCheckBox("La persona aceptó que se guarde la huella numérica de su rostro para ponchar")
        self._consentimiento.toggled.connect(self._alternar)
        for elemento in (self._consentimiento, self._vista, self._instruccion, self._avance):
            self.cuerpo.addWidget(elemento)
        self.boton.setEnabled(False)
        contexto.camara.cuadro.connect(self._vista.mostrar)
        contexto.camara.lecturas.connect(self._recibir)
        contexto.camara.fallo.connect(self._fallar)

    def _alternar(self, aceptado: bool) -> None:
        """Enciende la cámara solo con el consentimiento marcado."""
        self._reiniciar()
        if aceptado:
            self._vista.avisar("Abriendo la cámara...")
            self._instruccion.setText("Preparando la cámara")
            self._contexto.camara.iniciar(self._contexto.ajustes.camara)
        else:
            self._contexto.camara.detener()
            self._vista.avisar("Confirma el consentimiento para encender la cámara.")
            self._instruccion.setText("Antes de empezar")

    def _reiniciar(self) -> None:
        """Descarta lo capturado."""
        self._registro = RegistroRostro()
        self._avance.setValue(0)
        self.boton.setEnabled(False)
        self.avisar("")

    def _recibir(self, lecturas: list[Lectura]) -> None:
        """Avanza en la captura."""
        self._vista.senalar(lecturas)
        self._instruccion.setText(self._registro.procesar(lecturas, time.monotonic()))
        self._avance.setValue(len(self._registro.huellas))
        if not self._registro.completo:
            return
        self._contexto.camara.detener()
        ajenos = self._registro.reconocidos - {self._empleado.numero}
        if ajenos:
            nombre = self._contexto.empleados[ajenos.pop()].nombre
            self._instruccion.setText("No se puede guardar")
            self.avisar(f"Este rostro ya está registrado como {nombre}. Desmarca y marca el consentimiento para repetir.")
            return
        self.boton.setEnabled(True)
        self.boton.setFocus()

    def _fallar(self, mensaje: str) -> None:
        """Explica por qué no hay imagen y permite repetir."""
        self._consentimiento.setChecked(False)
        self._vista.avisar(mensaje)

    def confirmar(self) -> None:
        """Guarda las huellas, que sustituyen a las anteriores."""
        self._contexto.repositorio.guardar_huellas(self._empleado.numero, self._registro.huellas)

    def done(self, resultado: int) -> None:
        """Apaga la cámara y deja de escucharla al cerrar."""
        camara = self._contexto.camara
        camara.detener()
        camara.cuadro.disconnect(self._vista.mostrar)
        camara.lecturas.disconnect(self._recibir)
        camara.fallo.disconnect(self._fallar)
        super().done(resultado)
