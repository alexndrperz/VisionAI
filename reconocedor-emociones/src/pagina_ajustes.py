"""Página de preferencias."""

from pathlib import Path

from PySide6.QtWidgets import QCheckBox, QFormLayout, QLineEdit, QVBoxLayout, QWidget

from src.ajustes import Ajustes
from src.componentes import Componentes
from src.lista_desplegable import ListaDesplegable


class PaginaAjustes(QWidget):
    """Edita los ajustes y los guarda en cuanto cambian."""

    DETECCION = {"Estricta, solo rostros claros": 85, "Equilibrada": 70, "Amplia, también rostros difíciles": 50}
    ESTABILIDAD = {"Respuesta rápida": 0.6, "Equilibrada": 0.35, "Muy estable": 0.15}
    PRIVACIDAD = (
        "El análisis se hace en este equipo. El historial guarda solo porcentajes y tiempos, nunca imágenes. "
        "Informa a las personas y obtén su consentimiento antes de analizarlas."
    )

    def __init__(self, ajustes: Ajustes, ruta: Path) -> None:
        """Construye el formulario con los valores actuales."""
        super().__init__()
        self.setObjectName("pagina")
        self._ajustes, self._ruta = ajustes, ruta
        self._crear_campos()
        nota = Componentes.texto("Los cambios se aplican al iniciar la siguiente sesión.", "secundario")
        privacidad = Componentes.texto(self.PRIVACIDAD, "secundario")
        privacidad.setWordWrap(True)
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 18, 24, 18)
        columna.setSpacing(14)
        columna.addLayout(Componentes.cabecera("Ajustes"))
        columna.addWidget(Componentes.panel(self._crear_formulario(), nota))
        columna.addWidget(Componentes.panel(Componentes.texto("Privacidad", "seccion"), privacidad))
        columna.addStretch(1)

    def _crear_campos(self) -> None:
        """Crea los campos, los rellena y los conecta."""
        self._camara = self._crear_lista({f"Cámara {numero + 1}": numero for numero in range(5)}, self._ajustes.camara)
        self._estabilidad = self._crear_lista(self.ESTABILIDAD, self._ajustes.peso_nuevo)
        self._sensibilidad = self._crear_lista(self.DETECCION, self._ajustes.sensibilidad)
        self._organizacion = QLineEdit(self._ajustes.organizacion, placeholderText="Aparece en los informes PDF")
        self._guardar = QCheckBox("Guardar las sesiones en el historial", checked=self._ajustes.guardar_sesiones)
        self._organizacion.editingFinished.connect(self._aplicar)
        self._guardar.toggled.connect(self._aplicar)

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
        campos = (
            ("Cámara", self._camara),
            ("Detección de rostros", self._sensibilidad),
            ("Estabilidad de los resultados", self._estabilidad),
            ("Nombre de la organización", self._organizacion),
        )
        for nombre, campo in campos:
            campo.setFixedWidth(320)
            formulario.addRow(Componentes.texto(nombre), campo)
        formulario.addRow(self._guardar)
        return contenedor

    def _aplicar(self, *_: object) -> None:
        """Pasa los campos a los ajustes y los guarda."""
        self._ajustes.camara = self._camara.currentData()
        self._ajustes.sensibilidad = self._sensibilidad.currentData()
        self._ajustes.peso_nuevo = self._estabilidad.currentData()
        self._ajustes.organizacion = self._organizacion.text().strip()
        self._ajustes.guardar_sesiones = self._guardar.isChecked()
        self._ajustes.guardar(self._ruta)
