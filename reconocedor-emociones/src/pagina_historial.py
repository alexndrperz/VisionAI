"""Página con las sesiones guardadas."""

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QFileDialog, QHBoxLayout, QHeaderView, QMessageBox, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from src.ajustes import Ajustes
from src.almacen_sesiones import AlmacenSesiones
from src.barras_emociones import BarrasEmociones
from src.componentes import Componentes
from src.exportador_csv import ExportadorCsv
from src.informe_pdf import InformePdf
from src.mapa_tiempo import MapaTiempo
from src.sesion import Sesion


class PaginaHistorial(QWidget):
    """Lista las sesiones, muestra su detalle y las exporta."""

    COLUMNAS = ("Fecha", "Origen", "Duración", "Predominante", "Rostros")

    def __init__(self, almacen: AlmacenSesiones, ajustes: Ajustes) -> None:
        """Construye la página y carga las sesiones."""
        super().__init__()
        self.setObjectName("pagina")
        self._almacen, self._ajustes = almacen, ajustes
        self._sesion: Sesion | None = None
        self._eliminada: Sesion | None = None
        self._construir()
        self.recargar()

    def _construir(self) -> None:
        """Coloca la tabla, el detalle y las acciones."""
        self._botones = [
            Componentes.boton("Eliminar", self._eliminar, "Del", "Elimina la sesión elegida"),
            Componentes.boton("Exportar CSV", self._exportar_csv, "", "Guarda todas las mediciones para Excel"),
            Componentes.boton("Exportar informe PDF", self._exportar_pdf, "Ctrl+E", "Guarda un informe de una página", principal=True),
        ]
        self._boton_vaciar = Componentes.boton("Borrar todo", self._vaciar, "", "Borra todo el historial")
        self._boton_deshacer = Componentes.boton("Deshacer", self._deshacer, "Ctrl+Z", "Recupera la última sesión eliminada")
        self._boton_deshacer.hide()
        self._estado = Componentes.texto("", "secundario")
        self._tabla, self._barras, self._mapa = self._crear_tabla(), BarrasEmociones(), MapaTiempo()
        self._titulo = Componentes.texto("", "seccion")
        self._detalle = Componentes.texto("", "secundario")
        self._detalle.setWordWrap(True)
        resumen = Componentes.panel(self._titulo, self._detalle, self._barras)
        resumen.layout().addStretch(1)
        resumen.setFixedWidth(340)
        centro = QHBoxLayout()
        centro.setSpacing(16)
        centro.addWidget(self._tabla, 1)
        centro.addWidget(resumen)
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 18, 24, 18)
        columna.setSpacing(14)
        columna.addLayout(Componentes.cabecera("Historial", self._estado, self._boton_deshacer, self._boton_vaciar, *self._botones))
        columna.addLayout(centro, 1)
        columna.addWidget(Componentes.panel(Componentes.texto("Evolución de la sesión", "seccion"), self._mapa))

    def _crear_tabla(self) -> QTableWidget:
        """Crea la tabla de solo lectura."""
        tabla = QTableWidget(0, len(self.COLUMNAS))
        tabla.setHorizontalHeaderLabels(self.COLUMNAS)
        tabla.verticalHeader().hide()
        tabla.verticalHeader().setDefaultSectionSize(40)
        tabla.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)
        tabla.horizontalHeader().setHighlightSections(False)
        tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabla.itemSelectionChanged.connect(self._mostrar_seleccion)
        return tabla

    def recargar(self) -> None:
        """Vuelve a leer las sesiones y selecciona la más reciente."""
        filas = self._almacen.listar()
        self._tabla.blockSignals(True)
        self._tabla.setRowCount(len(filas))
        for posicion, (numero, inicio, fuente, duracion, predominante, rostros) in enumerate(filas):
            fecha = inicio.strftime("%d/%m/%Y %H:%M")
            textos = (fecha, fuente, Sesion.formatear_duracion(duracion), predominante, str(rostros))
            for columna, texto in enumerate(textos):
                celda = QTableWidgetItem(texto)
                celda.setData(Qt.ItemDataRole.UserRole, numero)
                self._tabla.setItem(posicion, columna, celda)
        self._tabla.blockSignals(False)
        self._tabla.clearSelection()
        if filas:
            self._tabla.selectRow(0)
        self._mostrar_seleccion()

    def _numero_elegido(self) -> int | None:
        """Devuelve el número de la sesión seleccionada."""
        elegidas = self._tabla.selectedItems()
        return elegidas[0].data(Qt.ItemDataRole.UserRole) if elegidas else None

    def _mostrar_seleccion(self) -> None:
        """Muestra el detalle de la sesión elegida o el aviso de que no hay."""
        numero = self._numero_elegido()
        self._sesion = None if numero is None else self._almacen.leer(numero)
        for boton in self._botones:
            boton.setEnabled(self._sesion is not None)
        self._boton_vaciar.setEnabled(self._tabla.rowCount() > 0)
        if self._sesion is None:
            self._titulo.setText("No hay ninguna sesión elegida")
            self._detalle.setText("Las sesiones de cámara y de video aparecen aquí al terminar.")
            self._barras.mostrar(None)
            self._mapa.limpiar()
            return
        self._titulo.setText("Promedio de la sesión")
        self._detalle.setText(f"Hubo rostros el {round(self._sesion.presencia * 100)} % del tiempo")
        self._barras.mostrar(self._sesion.promedio)
        self._mapa.mostrar_sesion(self._sesion)

    def _exportar_csv(self) -> None:
        """Exporta las mediciones de la sesión."""
        self._exportar("csv", "Datos CSV (*.csv)", lambda ruta: ExportadorCsv.exportar(self._sesion, ruta))

    def _exportar_pdf(self) -> None:
        """Exporta el informe de la sesión."""
        organizacion = self._ajustes.organizacion
        self._exportar("pdf", "Informe PDF (*.pdf)", lambda ruta: InformePdf().exportar(self._sesion, organizacion, ruta))

    def _exportar(self, extension: str, tipo: str, escribir: Callable[[Path], None]) -> None:
        """Pide el destino, escribe el archivo e informa del resultado."""
        nombre = self._sesion.inicio.strftime(f"sesion_%Y-%m-%d_%H-%M.{extension}")
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar sesión", nombre, tipo)
        if not ruta:
            return
        try:
            escribir(Path(ruta))
            self._estado.setText(f"Exportado a {Path(ruta).name}")
        except OSError:
            self._estado.setText("No se pudo guardar. Revisa que el archivo no esté abierto.")

    def _eliminar(self) -> None:
        """Elimina la sesión elegida y ofrece deshacerlo."""
        self._eliminada = self._sesion
        self._almacen.eliminar(self._numero_elegido())
        self._boton_deshacer.show()
        self._estado.setText("Sesión eliminada")
        self.recargar()

    def _deshacer(self) -> None:
        """Recupera la última sesión eliminada."""
        self._almacen.guardar(self._eliminada)
        self._olvidar_eliminada()
        self._estado.setText("Sesión recuperada")
        self.recargar()

    def _olvidar_eliminada(self) -> None:
        """Retira la opción de deshacer."""
        self._eliminada = None
        self._boton_deshacer.hide()

    def _vaciar(self) -> None:
        """Elimina todo el historial tras confirmarlo."""
        pregunta = f"Se borrarán todas las sesiones del historial ({self._tabla.rowCount()}). No se puede deshacer."
        if self._confirmar(pregunta, "Borrar todo"):
            self._almacen.vaciar()
            self._olvidar_eliminada()
            self._estado.setText("Historial borrado")
            self.recargar()

    def _confirmar(self, pregunta: str, accion: str) -> bool:
        """Pide confirmación; cancelar es la opción por defecto."""
        dialogo = QMessageBox(QMessageBox.Icon.Warning, "Historial", pregunta, parent=self)
        aceptar = dialogo.addButton(accion, QMessageBox.ButtonRole.DestructiveRole)
        dialogo.setDefaultButton(dialogo.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole))
        dialogo.exec()
        return dialogo.clickedButton() is aceptar
