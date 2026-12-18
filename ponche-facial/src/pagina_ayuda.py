"""Página de ayuda."""

from PySide6.QtWidgets import QFrame, QGridLayout, QScrollArea, QVBoxLayout, QWidget

from src.componentes import Componentes


class PaginaAyuda(QWidget):
    """Explica el uso, los atajos y la solución de problemas."""

    TEMAS = (
        ("Ponchar", "Colócate frente a la cámara, espera a que aparezca tu nombre, gira la cabeza hacia el lado que se indica y vuelve "
                    "a mirar al frente. El sistema decide si es entrada o salida según tu último ponche."),
        ("Agregar un empleado", "En Empleados pulsa Nuevo empleado y guarda sus datos. Después elígelo en la lista, pulsa Registrar rostro "
                                "y sigue las instrucciones."),
        ("Corregir un ponche", "En Registros pulsa Agregar ponche si alguien lo olvidó. Para excluir uno equivocado, cambia Ver a Ponches, "
                               "elígelo y pulsa Anular. Nada se borra y siempre puedes restaurarlo."),
        ("Cálculo de horas", "Cada entrada se une con la salida siguiente si pasaron 16 horas o menos, también después de medianoche. "
                             "Si falta una de las dos, la jornada queda por corregir y no suma horas."),
        ("Si no reconoce a alguien", "Usa luz frontal y evita el contraluz. Si sigue igual, registra su rostro de nuevo con la luz habitual del lugar."),
        ("Si la cámara no funciona", "Cierra otros programas que la usen, revisa el permiso de cámara en la configuración de Windows "
                                     "y comprueba en Ajustes que esté elegida la cámara correcta."),
    )
    ATAJOS = (
        ("Encender o apagar la cámara", "F5"), ("Nuevo empleado o agregar ponche", "Ctrl+N"), ("Registrar rostro", "Ctrl+R"),
        ("Editar empleado o exportar informe", "Ctrl+E"), ("Anular o restaurar un ponche", "Supr"),
        ("Cambiar de página", "Ctrl+1 a Ctrl+5"), ("Ayuda", "F1"),
    )

    def __init__(self) -> None:
        """Construye la página con desplazamiento."""
        super().__init__()
        self.setObjectName("pagina")
        contenido = QWidget()
        contenido.setObjectName("pagina")
        temas = QVBoxLayout(contenido)
        temas.setContentsMargins(0, 0, 8, 0)
        temas.setSpacing(14)
        for titulo, explicacion in self.TEMAS:
            texto = Componentes.texto(explicacion)
            texto.setWordWrap(True)
            temas.addWidget(Componentes.panel(Componentes.texto(titulo, "seccion"), texto))
        temas.addWidget(Componentes.panel(Componentes.texto("Atajos de teclado", "seccion"), self._crear_atajos()))
        temas.addStretch(1)
        desplazable = QScrollArea(widgetResizable=True, frameShape=QFrame.Shape.NoFrame)
        desplazable.setWidget(contenido)
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 18, 16, 18)
        columna.setSpacing(14)
        columna.addLayout(Componentes.cabecera("Ayuda"))
        columna.addWidget(desplazable, 1)

    def entrar(self) -> None:
        """No hay nada que actualizar."""

    def salir(self) -> None:
        """No hay nada que detener."""

    def _crear_atajos(self) -> QWidget:
        """Crea la lista de atajos."""
        contenedor = QWidget()
        rejilla = QGridLayout(contenedor)
        rejilla.setContentsMargins(0, 0, 0, 0)
        rejilla.setHorizontalSpacing(40)
        rejilla.setColumnStretch(1, 1)
        for fila, (accion, teclas) in enumerate(self.ATAJOS):
            rejilla.addWidget(Componentes.texto(accion), fila, 0)
            rejilla.addWidget(Componentes.texto(teclas, "secundario"), fila, 1)
        return contenedor
