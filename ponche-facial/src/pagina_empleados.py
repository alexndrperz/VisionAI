"""Página de administración de empleados."""

from dataclasses import replace

from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QMessageBox, QVBoxLayout, QWidget

from src.componentes import Componentes
from src.contexto import Contexto
from src.dialogo_empleado import DialogoEmpleado
from src.dialogo_rostro import DialogoRostro
from src.tabla import Tabla


class PaginaEmpleados(QWidget):
    """Busca, crea y edita empleados, y registra sus rostros."""

    def __init__(self, contexto: Contexto) -> None:
        """Construye la página."""
        super().__init__()
        self.setObjectName("pagina")
        self._contexto = contexto
        self._construir()
        self.entrar()

    def _construir(self) -> None:
        """Coloca el buscador, la tabla y las acciones."""
        self._estado = Componentes.texto("", "secundario")
        self._buscar = QLineEdit(placeholderText="Buscar por nombre, código o departamento", clearButtonEnabled=True)
        self._buscar.setFixedWidth(340)
        self._buscar.textChanged.connect(self._filtrar)
        self._rostro = Componentes.boton("Registrar rostro", self._registrar_rostro, "Ctrl+R", "Captura el rostro del empleado elegido")
        self._editar = Componentes.boton("Editar", self._abrir_edicion, "Ctrl+E", "Cambia los datos del empleado elegido")
        self._borrar = Componentes.boton("Borrar rostro", self._borrar_rostro, "", "Elimina la huella del rostro")
        self._baja = Componentes.boton("Dar de baja", self._alternar_baja, "", "Impide que ponche sin borrar sus registros")
        nuevo = Componentes.boton("Nuevo empleado", self._crear, "Ctrl+N", "Agrega un empleado", principal=True)
        acciones = QHBoxLayout()
        acciones.setSpacing(8)
        acciones.addWidget(self._buscar)
        acciones.addStretch(1)
        for boton in (self._rostro, self._editar, self._borrar, self._baja):
            acciones.addWidget(boton)
        self._tabla = Tabla(("Código", "Nombre", "Departamento", "Rostro", "Estado"), 1)
        self._tabla.itemSelectionChanged.connect(self._actualizar_botones)
        self._tabla.doubleClicked.connect(lambda _: self._abrir_edicion())
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 18, 24, 18)
        columna.setSpacing(14)
        columna.addLayout(Componentes.cabecera("Empleados", self._estado, nuevo))
        columna.addLayout(acciones)
        columna.addWidget(self._tabla, 1)

    def entrar(self) -> None:
        """Vuelve a mostrar los empleados."""
        self._estado.setText("" if self._contexto.empleados else "Aún no hay empleados")
        self._filtrar()

    def salir(self) -> None:
        """No hay nada que detener."""

    def _filtrar(self) -> None:
        """Muestra los empleados que coinciden con la búsqueda."""
        buscado = self._buscar.text().strip().casefold()
        self._tabla.mostrar([
            (uno, (uno.codigo, uno.nombre, uno.departamento, "Registrado" if uno.tiene_rostro else "Pendiente",
                   "Activo" if uno.activo else "De baja"), not uno.activo)
            for uno in self._contexto.empleados.values()
            if buscado in f"{uno.codigo} {uno.nombre} {uno.departamento}".casefold()
        ])

    def _actualizar_botones(self) -> None:
        """Activa solo lo que se puede hacer con el empleado elegido."""
        elegido = self._tabla.elegido
        self._editar.setEnabled(elegido is not None)
        self._baja.setEnabled(elegido is not None)
        self._rostro.setEnabled(elegido is not None and elegido.activo)
        self._borrar.setEnabled(elegido is not None and elegido.tiene_rostro)
        self._baja.setText("Reactivar" if elegido is not None and not elegido.activo else "Dar de baja")

    def _refrescar(self, mensaje: str) -> None:
        """Recarga los datos tras un cambio e informa del resultado."""
        self._contexto.recargar_empleados()
        self._filtrar()
        self._estado.setText(mensaje)

    def _crear(self) -> None:
        """Agrega un empleado."""
        if DialogoEmpleado(self, self._contexto.repositorio, None).exec():
            self._refrescar("Empleado agregado. Elígelo y registra su rostro")

    def _abrir_edicion(self) -> None:
        """Edita el empleado elegido."""
        if DialogoEmpleado(self, self._contexto.repositorio, self._tabla.elegido).exec():
            self._refrescar("Cambios guardados")

    def _registrar_rostro(self) -> None:
        """Captura el rostro del empleado elegido."""
        if DialogoRostro(self, self._contexto, self._tabla.elegido).exec():
            self._refrescar("Rostro registrado")

    def _borrar_rostro(self) -> None:
        """Borra las huellas tras confirmarlo."""
        elegido = self._tabla.elegido
        pregunta = f"{elegido.nombre} no podrá ponchar hasta registrar su rostro otra vez. Sus registros se conservan."
        dialogo = QMessageBox(QMessageBox.Icon.Warning, "Borrar rostro", pregunta, parent=self)
        aceptar = dialogo.addButton("Borrar rostro", QMessageBox.ButtonRole.DestructiveRole)
        dialogo.setDefaultButton(dialogo.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole))
        dialogo.exec()
        if dialogo.clickedButton() is aceptar:
            self._contexto.repositorio.guardar_huellas(elegido.numero, [])
            self._refrescar("Rostro borrado")

    def _alternar_baja(self) -> None:
        """Da de baja o reactiva; se puede revertir, por eso no pregunta."""
        elegido = self._tabla.elegido
        self._contexto.repositorio.guardar_empleado(replace(elegido, activo=not elegido.activo))
        self._refrescar(f"{elegido.nombre}, {'de baja' if elegido.activo else 'activo de nuevo'}")
