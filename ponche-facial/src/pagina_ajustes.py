"""Página de preferencias."""

import sqlite3
from datetime import date

from PySide6.QtWidgets import QCheckBox, QFileDialog, QFormLayout, QHBoxLayout, QLineEdit, QVBoxLayout, QWidget

from src.componentes import Componentes
from src.contexto import Contexto
from src.dialogo_clave import DialogoClave
from src.lista_desplegable import ListaDesplegable


class PaginaAjustes(QWidget):
    """Edita los ajustes y los guarda en cuanto cambian."""

    RECONOCIMIENTO = {"Estricto, rechaza ante la duda": 0.55, "Equilibrado": 0.5, "Flexible, con mala luz": 0.45}
    PRIVACIDAD = (
        "El reconocimiento se hace en este equipo y no se guardan fotos. La huella numérica del rostro es un dato biométrico, "
        "así que pide consentimiento, protege este equipo y borra la huella cuando la persona deje la empresa."
    )

    def __init__(self, contexto: Contexto) -> None:
        """Construye el formulario con los valores actuales."""
        super().__init__()
        self.setObjectName("pagina")
        self._contexto = contexto
        self._estado = Componentes.texto("", "secundario")
        self._crear_campos()
        privacidad = Componentes.texto(self.PRIVACIDAD, "secundario")
        privacidad.setWordWrap(True)
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 18, 24, 18)
        columna.setSpacing(14)
        columna.addLayout(Componentes.cabecera("Ajustes", self._estado))
        columna.addWidget(Componentes.panel(self._crear_formulario()))
        columna.addWidget(Componentes.panel(Componentes.texto("Seguridad y datos", "seccion"), self._crear_acciones()))
        columna.addWidget(Componentes.panel(Componentes.texto("Privacidad", "seccion"), privacidad))
        columna.addStretch(1)

    def entrar(self) -> None:
        """Quita el último aviso."""
        self._estado.setText("")

    def salir(self) -> None:
        """Guarda lo que se estuviera escribiendo."""
        self._aplicar()

    def _crear_campos(self) -> None:
        """Crea los campos, los rellena y los conecta."""
        ajustes = self._contexto.ajustes
        self._camara = self._crear_lista({f"Cámara {numero + 1}": numero for numero in range(5)}, ajustes.camara)
        self._umbral = self._crear_lista(self.RECONOCIMIENTO, ajustes.umbral)
        self._organizacion = QLineEdit(ajustes.organizacion, placeholderText="Aparece en los informes PDF")
        self._giro = QCheckBox("Pedir un giro de cabeza para evitar ponches con fotos", checked=ajustes.pedir_giro)
        self._al_abrir = QCheckBox("Encender la cámara al abrir la aplicación", checked=ajustes.camara_al_abrir)
        self._organizacion.editingFinished.connect(self._aplicar)
        self._giro.toggled.connect(self._aplicar)
        self._al_abrir.toggled.connect(self._aplicar)

    def _crear_lista(self, opciones: dict[str, int | float], actual: int | float) -> ListaDesplegable:
        """Crea un desplegable; un valor desconocido se muestra como la opción más cercana."""
        lista = ListaDesplegable()
        for nombre, valor in opciones.items():
            lista.addItem(nombre, valor)
        distancias = [abs(valor - actual) for valor in opciones.values()]
        lista.setCurrentIndex(distancias.index(min(distancias)))
        lista.currentIndexChanged.connect(self._aplicar)
        return lista

    def _crear_formulario(self) -> QWidget:
        """Coloca cada campo junto a su nombre."""
        contenedor = QWidget()
        formulario = QFormLayout(contenedor)
        formulario.setContentsMargins(0, 0, 0, 0)
        formulario.setSpacing(14)
        formulario.setHorizontalSpacing(28)
        campos = {"Cámara": self._camara, "Reconocimiento": self._umbral, "Nombre de la organización": self._organizacion}
        for nombre, campo in campos.items():
            campo.setFixedWidth(320)
            formulario.addRow(nombre, campo)
        formulario.addRow(self._giro)
        formulario.addRow(self._al_abrir)
        return contenedor

    def _crear_acciones(self) -> QWidget:
        """Coloca los botones de clave y de respaldo."""
        contenedor = QWidget()
        fila = QHBoxLayout(contenedor)
        fila.setContentsMargins(0, 0, 0, 0)
        fila.setSpacing(8)
        fila.addWidget(Componentes.boton("Cambiar clave", self._cambiar_clave, "", "Crea una clave de administrador nueva"))
        fila.addWidget(Componentes.boton("Guardar copia de los datos", self._respaldar, "", "Copia empleados, rostros y registros"))
        fila.addStretch(1)
        return contenedor

    def _aplicar(self, *_: object) -> None:
        """Pasa los campos a los ajustes y los guarda."""
        ajustes = self._contexto.ajustes
        ajustes.camara, ajustes.umbral = self._camara.currentData(), self._umbral.currentData()
        ajustes.organizacion = self._organizacion.text().strip()
        ajustes.pedir_giro, ajustes.camara_al_abrir = self._giro.isChecked(), self._al_abrir.isChecked()
        self._contexto.guardar_ajustes()
        self._estado.setText("Cambios guardados")

    def _cambiar_clave(self) -> None:
        """Crea una clave nueva."""
        if DialogoClave(self, self._contexto.clave, crear=True).exec():
            self._contexto.guardar_ajustes()
            self._estado.setText("Clave cambiada")

    def _respaldar(self) -> None:
        """Guarda una copia de la base de datos."""
        nombre = f"copia_ponche_{date.today()}.db"
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar copia", nombre, "Copia de datos (*.db)")
        if not ruta:
            return
        try:
            self._contexto.repositorio.respaldar(ruta)
            self._estado.setText("Copia guardada")
        except (OSError, sqlite3.Error):
            self._estado.setText("No se pudo guardar la copia. Prueba en otra carpeta")
