"""Ventana para agregar un ponche olvidado."""

from datetime import datetime

from PySide6.QtCore import QTime
from PySide6.QtWidgets import QAbstractSpinBox, QFormLayout, QLineEdit, QTimeEdit, QWidget

from src.campo_fecha import CampoFecha
from src.contexto import Contexto
from src.dialogo import Dialogo
from src.lista_desplegable import ListaDesplegable
from src.ponche import Ponche


class DialogoPonche(Dialogo):
    """Registra una corrección con su motivo."""

    def __init__(self, padre: QWidget, contexto: Contexto) -> None:
        """Propone la fecha y la hora actuales."""
        super().__init__(padre, "Agregar ponche", "Agregar")
        self._contexto, ahora = contexto, datetime.now()
        self._empleado, self._tipo = ListaDesplegable(), ListaDesplegable()
        for empleado in contexto.empleados.values():
            if empleado.activo:
                self._empleado.addItem(f"{empleado.nombre} ({empleado.codigo})", empleado)
        self._tipo.addItems([Ponche.ENTRADA, Ponche.SALIDA])
        self._fecha, self._hora = CampoFecha(ahora.date()), QTimeEdit(QTime(ahora.hour, ahora.minute))
        self._hora.setDisplayFormat("HH:mm")
        self._hora.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self._motivo = QLineEdit(placeholderText="Por ejemplo, olvidó ponchar la salida")
        formulario = QFormLayout()
        formulario.setSpacing(12)
        campos = {"Empleado": self._empleado, "Tipo": self._tipo, "Fecha": self._fecha, "Hora (24 h)": self._hora, "Motivo": self._motivo}
        for nombre, campo in campos.items():
            formulario.addRow(nombre, campo)
        self.cuerpo.addLayout(formulario)

    def confirmar(self) -> None:
        """Registra el ponche."""
        momento = datetime.combine(self._fecha.fecha, self._hora.time().toPython())
        servicio = self._contexto.asistencia
        servicio.ponchar_a_mano(self._empleado.currentData(), momento, self._tipo.currentText(), self._motivo.text())
