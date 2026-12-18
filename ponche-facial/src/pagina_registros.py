"""Página de jornadas y ponches."""

from collections.abc import Callable
from datetime import date, datetime, time, timedelta
from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QVBoxLayout, QWidget

from src.campo_fecha import CampoFecha
from src.componentes import Componentes
from src.contexto import Contexto
from src.dialogo_ponche import DialogoPonche
from src.exportador_csv import ExportadorCsv
from src.informe_pdf import InformePdf
from src.jornada import Jornada
from src.lista_desplegable import ListaDesplegable
from src.ponche import Ponche
from src.tabla import Tabla


class PaginaRegistros(QWidget):
    """Consulta un período, corrige ponches y exporta."""

    JORNADAS = ("Fecha", "Empleado", "Departamento", "Entrada", "Salida", "Horas", "Estado")
    PONCHES = ("Fecha", "Hora", "Empleado", "Tipo", "Origen", "Motivo", "Estado")

    def __init__(self, contexto: Contexto) -> None:
        """Construye la página con el mes actual."""
        super().__init__()
        self.setObjectName("pagina")
        self._contexto = contexto
        self._jornadas: list[Jornada] = []
        self._ponches: list[Ponche] = []
        self._construir()

    def _construir(self) -> None:
        """Coloca los filtros, la tabla y las acciones."""
        hoy = date.today()
        self._vista, self._empleado = ListaDesplegable(), ListaDesplegable()
        self._vista.addItems(["Jornadas", "Ponches"])
        self._desde, self._hasta = CampoFecha(hoy.replace(day=1)), CampoFecha(hoy)
        self._estado, self._resumen = Componentes.texto("", "secundario"), Componentes.texto("", "seccion")
        self._anular = Componentes.boton("Anular", self._alternar_anulado, "Del", "Excluye o recupera el ponche elegido")
        self._agregar = Componentes.boton("Agregar ponche", self._agregar_ponche, "Ctrl+N", "Registra un ponche olvidado")
        self._csv = Componentes.boton("Exportar CSV", self._exportar_csv, "", "Guarda la lista para Excel")
        self._pdf = Componentes.boton("Exportar informe PDF", self._exportar_pdf, "Ctrl+E", "Guarda las horas por empleado", principal=True)
        filtros = QHBoxLayout()
        filtros.setSpacing(8)
        for nombre, campo, ancho in (("Ver", self._vista, 130), ("Empleado", self._empleado, 230),
                                     ("Desde", self._desde, 130), ("Hasta", self._hasta, 130)):
            campo.setFixedWidth(ancho)
            filtros.addWidget(Componentes.texto(nombre, "secundario"))
            filtros.addWidget(campo)
            filtros.addSpacing(8)
        filtros.addStretch(1)
        self._tabla = Tabla(self.JORNADAS, 1)
        self._tabla.itemSelectionChanged.connect(self._actualizar_botones)
        self._vista.currentIndexChanged.connect(self._consultar)
        self._empleado.currentIndexChanged.connect(self._consultar)
        self._desde.dateChanged.connect(self._consultar)
        self._hasta.dateChanged.connect(self._consultar)
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 18, 24, 18)
        columna.setSpacing(14)
        columna.addLayout(Componentes.cabecera("Registros", self._estado, self._agregar, self._anular, self._csv, self._pdf))
        columna.addLayout(filtros)
        columna.addWidget(self._tabla, 1)
        columna.addWidget(self._resumen)

    def entrar(self) -> None:
        """Actualiza la lista de empleados y consulta."""
        anterior = self._empleado.currentData()
        self._empleado.blockSignals(True)
        self._empleado.clear()
        self._empleado.addItem("Todos", None)
        for empleado in self._contexto.empleados.values():
            self._empleado.addItem(empleado.nombre, empleado.numero)
        self._empleado.setCurrentIndex(max(0, self._empleado.findData(anterior)))
        self._empleado.blockSignals(False)
        self._estado.setText("")
        self._consultar()

    def salir(self) -> None:
        """No hay nada que detener."""

    def _periodo(self) -> tuple[datetime, datetime]:
        """Devuelve el inicio del primer día y el final del último."""
        desde, hasta = self._desde.fecha, self._hasta.fecha
        return datetime.combine(desde, time()), datetime.combine(hasta, time()) + timedelta(days=1)

    def _consultar(self) -> None:
        """Lee el período; incluye los turnos que empezaron o terminaron al otro lado de medianoche."""
        desde, hasta = self._periodo()
        elegido = self._empleado.currentData()
        margen = Jornada.TURNO_MAXIMO
        ponches = [uno for uno in self._contexto.repositorio.listar_ponches(desde - margen, hasta + margen)
                   if elegido is None or uno.empleado.numero == elegido]
        self._ponches = [uno for uno in ponches if desde <= uno.momento < hasta]
        self._jornadas = [una for una in Jornada.calcular(ponches) if desde <= una.inicio < hasta]
        self._mostrar()

    def _mostrar(self) -> None:
        """Llena la tabla con la vista elegida."""
        if self._vista.currentIndex() == 0:
            self._tabla.cambiar_columnas(self.JORNADAS, 1)
            self._tabla.mostrar([(una, self._describir_jornada(una), False) for una in reversed(self._jornadas)])
        else:
            self._tabla.cambiar_columnas(self.PONCHES, 5)
            self._tabla.mostrar([(uno, self._describir_ponche(uno), uno.anulado) for uno in reversed(self._ponches)])
        self._resumen.setText(self._resumir())

    def _resumir(self) -> str:
        """Escribe los totales, el período vacío o las fechas invertidas."""
        desde, hasta = self._periodo()
        if desde >= hasta:
            return "La fecha Desde es posterior a Hasta. Cambia una de las dos."
        if not self._ponches and not self._jornadas:
            return "No hay registros en este período."
        total = sum((una.horas for una in self._jornadas), timedelta())
        faltan = sum(una.estado.startswith("Sin") for una in self._jornadas)
        pendiente = f"   Jornadas por corregir {faltan}" if faltan else ""
        return f"Jornadas {len(self._jornadas)}   Total {Jornada.formatear(total)}{pendiente}"

    @staticmethod
    def _describir_jornada(jornada: Jornada) -> tuple[str, ...]:
        """Escribe las celdas de una jornada."""
        entrada, salida = (f"{uno:%H:%M}" if uno else "-" for uno in (jornada.entrada, jornada.salida))
        horas = Jornada.formatear(jornada.horas) if jornada.entrada and jornada.salida else "-"
        empleado = jornada.empleado
        return f"{jornada.inicio:%d/%m/%Y}", empleado.nombre, empleado.departamento, entrada, salida, horas, jornada.estado

    @staticmethod
    def _describir_ponche(ponche: Ponche) -> tuple[str, ...]:
        """Escribe las celdas de un ponche."""
        estado = "Anulado" if ponche.anulado else "Válido"
        return (f"{ponche.momento:%d/%m/%Y}", f"{ponche.momento:%H:%M}", ponche.empleado.nombre, ponche.tipo,
                ponche.origen, ponche.nota, estado)

    def _actualizar_botones(self) -> None:
        """Activa solo las acciones posibles."""
        elegido = self._tabla.elegido
        es_ponche = isinstance(elegido, Ponche)
        self._anular.setVisible(self._vista.currentIndex() == 1)
        self._anular.setEnabled(es_ponche)
        self._anular.setText("Restaurar" if es_ponche and elegido.anulado else "Anular")
        self._agregar.setEnabled(any(empleado.activo for empleado in self._contexto.empleados.values()))
        self._csv.setEnabled(self._tabla.rowCount() > 0)
        self._pdf.setEnabled(bool(self._jornadas))

    def _alternar_anulado(self) -> None:
        """Anula o restaura el ponche elegido; se puede revertir, por eso no pregunta."""
        elegido = self._tabla.elegido
        self._contexto.repositorio.anular_ponche(elegido.numero, not elegido.anulado)
        self._consultar()
        self._estado.setText("Ponche restaurado" if elegido.anulado else "Ponche anulado. Puedes restaurarlo aquí mismo")

    def _agregar_ponche(self) -> None:
        """Registra un ponche olvidado."""
        if DialogoPonche(self, self._contexto).exec():
            self._consultar()
            self._estado.setText("Ponche agregado")

    def _exportar_csv(self) -> None:
        """Exporta la lista que se ve."""
        columnas = self.JORNADAS if self._vista.currentIndex() == 0 else self.PONCHES
        filas = [[self._tabla.item(fila, columna).text() for columna in range(len(columnas))]
                 for fila in range(self._tabla.rowCount())]
        self._exportar("csv", "Datos CSV (*.csv)", lambda ruta: ExportadorCsv.exportar(columnas, filas, ruta))

    def _exportar_pdf(self) -> None:
        """Exporta el informe de horas."""
        periodo = f"Del {self._desde.fecha:%d/%m/%Y} al {self._hasta.fecha:%d/%m/%Y}"
        organizacion = self._contexto.ajustes.organizacion
        self._exportar("pdf", "Informe PDF (*.pdf)", lambda ruta: InformePdf(organizacion, periodo).exportar(self._jornadas, ruta))

    def _exportar(self, extension: str, tipo: str, escribir: Callable[[Path], None]) -> None:
        """Pide el destino, escribe el archivo e informa del resultado."""
        nombre = f"asistencia_{self._desde.fecha}_{self._hasta.fecha}.{extension}"
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar", nombre, tipo)
        if not ruta:
            return
        try:
            escribir(Path(ruta))
            self._estado.setText(f"Exportado a {Path(ruta).name}")
        except OSError:
            self._estado.setText("No se pudo guardar. Revisa que el archivo no esté abierto")
