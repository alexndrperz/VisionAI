"""Página de ayuda."""

from PySide6.QtWidgets import QFrame, QGridLayout, QScrollArea, QVBoxLayout, QWidget

from src.componentes import Componentes


class PaginaAyuda(QWidget):
    """Explica el uso, los atajos y cómo interpretar los resultados."""

    TEMAS = (
        ("Empezar", "Pulsa Iniciar cámara, o abre una foto o un video. También puedes arrastrar el archivo a la imagen. "
                    "Pulsa Detener para terminar; la sesión se guarda en el historial."),
        ("Obtener mejores resultados", "Usa luz frontal y evita el contraluz. El rostro debe verse de frente y sin obstáculos. "
                                       "Si no se detecta, acércate o elige la detección amplia en Ajustes."),
        ("Interpretar los resultados", "Cada porcentaje indica cuánto se parece la expresión visible a esa emoción. Con varios rostros "
                                       "se muestra el promedio. En la línea de tiempo, más oscuro indica mayor probabilidad."),
        ("Límites", "El sistema estima expresiones, no lo que la persona siente. Reconoce mejor la felicidad, el enojo y el asco, "
                    "y peor el desprecio y la expresión neutral. No lo uses como única base de una decisión sobre alguien."),
        ("Si la cámara no funciona", "Cierra otros programas que la usen, revisa el permiso de cámara en la configuración de Windows "
                                     "y comprueba en Ajustes que esté elegida la cámara correcta."),
    )
    ATAJOS = (
        ("Iniciar o detener", "F5"), ("Abrir archivo", "Ctrl+O"), ("Exportar imagen o informe", "Ctrl+E"),
        ("Eliminar la sesión elegida", "Supr"), ("Deshacer la eliminación", "Ctrl+Z"),
        ("Cambiar de página", "Ctrl+1 a Ctrl+4"), ("Ayuda", "F1"),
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
            temas.addWidget(self._crear_tema(titulo, explicacion))
        temas.addWidget(Componentes.panel(Componentes.texto("Atajos de teclado", "seccion"), self._crear_atajos()))
        temas.addStretch(1)
        desplazable = QScrollArea(widgetResizable=True, frameShape=QFrame.Shape.NoFrame)
        desplazable.setWidget(contenido)
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 18, 16, 18)
        columna.setSpacing(14)
        columna.addLayout(Componentes.cabecera("Ayuda"))
        columna.addWidget(desplazable, 1)

    @staticmethod
    def _crear_tema(titulo: str, explicacion: str) -> QFrame:
        """Crea un recuadro con su explicación."""
        texto = Componentes.texto(explicacion)
        texto.setWordWrap(True)
        return Componentes.panel(Componentes.texto(titulo, "seccion"), texto)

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
