"""Ventana con los datos de un empleado."""

from dataclasses import replace

from PySide6.QtWidgets import QFormLayout, QLineEdit, QWidget

from src.dialogo import Dialogo
from src.empleado import Empleado
from src.repositorio import Repositorio


class DialogoEmpleado(Dialogo):
    """Crea o edita un empleado."""

    def __init__(self, padre: QWidget, repositorio: Repositorio, empleado: Empleado | None) -> None:
        """Sin empleado, crea uno nuevo."""
        super().__init__(padre, "Editar empleado" if empleado else "Nuevo empleado", "Guardar")
        self._repositorio = repositorio
        self._empleado = empleado or Empleado(None, "", "", "")
        self._codigo = QLineEdit(self._empleado.codigo, placeholderText="Por ejemplo, 0012")
        self._nombre = QLineEdit(self._empleado.nombre, placeholderText="Nombre y apellido")
        self._departamento = QLineEdit(self._empleado.departamento, placeholderText="Opcional")
        formulario = QFormLayout()
        formulario.setSpacing(12)
        formulario.addRow("Código", self._codigo)
        formulario.addRow("Nombre", self._nombre)
        formulario.addRow("Departamento", self._departamento)
        self.cuerpo.addLayout(formulario)

    def confirmar(self) -> None:
        """Comprueba los datos obligatorios y guarda."""
        codigo, nombre = self._codigo.text().strip(), " ".join(self._nombre.text().split())
        if not codigo or not nombre:
            raise ValueError("Escribe el código y el nombre.")
        departamento = self._departamento.text().strip()
        self._repositorio.guardar_empleado(replace(self._empleado, codigo=codigo, nombre=nombre, departamento=departamento))
