"""Página de análisis de cámara, videos y fotos."""

import time
from collections import deque
from pathlib import Path

import numpy as np
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFileDialog, QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from src.ajustes import Ajustes
from src.almacen_sesiones import AlmacenSesiones
from src.archivo_imagen import ArchivoImagen
from src.barras_emociones import BarrasEmociones
from src.clasificador_emociones import ClasificadorEmociones
from src.componentes import Componentes
from src.controlador_analisis import ControladorAnalisis
from src.mapa_tiempo import MapaTiempo
from src.registro_sesion import RegistroSesion
from src.resultado import Resultado
from src.sesion import Sesion
from src.vista_imagen import VistaImagen


class PaginaEnVivo(QWidget):
    """Muestra la imagen, los resultados del momento y el último minuto."""

    sesion_guardada = Signal()
    FOTOS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
    VIDEOS = (".mp4", ".avi", ".mov", ".mkv", ".webm")
    VENTANA = 60.0

    def __init__(self, controlador: ControladorAnalisis, almacen: AlmacenSesiones, ajustes: Ajustes) -> None:
        """Construye la página con la cámara apagada."""
        super().__init__()
        self.setObjectName("pagina")
        self._controlador, self._almacen, self._ajustes = controlador, almacen, ajustes
        self._registro: RegistroSesion | None = None
        self._marcas: deque[float] = deque(maxlen=20)
        self._construir()
        controlador.cuadro.connect(self._mostrar_cuadro)
        controlador.resultados.connect(self._recibir)
        controlador.termino.connect(self._terminar_video)
        controlador.fallo.connect(self._fallar)

    def _construir(self) -> None:
        """Coloca la imagen, el panel de resultados y la línea de tiempo."""
        self._boton_camara = Componentes.boton(
            "Iniciar cámara", self.alternar_camara, "F5", "Empieza o termina el análisis", principal=True
        )
        self._boton_exportar = Componentes.boton(
            "Exportar imagen", self._elegir_destino, "Ctrl+E", "Guarda la imagen con los rostros señalados"
        )
        self._boton_exportar.setEnabled(False)
        self._imagen, self._mapa = VistaImagen(), MapaTiempo()
        self._imagen.archivo_soltado.connect(self.abrir_archivo)
        self._estado = Componentes.texto("En espera", "secundario")
        abrir = Componentes.boton("Abrir archivo", self._elegir_archivo, "Ctrl+O", "Analiza una foto o un video")
        centro = QHBoxLayout()
        centro.setSpacing(16)
        centro.addWidget(self._imagen, 1)
        centro.addWidget(self._crear_resultados())
        columna = QVBoxLayout(self)
        columna.setContentsMargins(24, 18, 24, 18)
        columna.setSpacing(14)
        columna.addLayout(Componentes.cabecera("Análisis en vivo", self._estado, self._boton_exportar, abrir, self._boton_camara))
        columna.addLayout(centro, 1)
        columna.addWidget(Componentes.panel(Componentes.texto("Último minuto", "seccion"), self._mapa))

    def _crear_resultados(self) -> QWidget:
        """Crea el panel con la expresión predominante, las barras y las métricas."""
        self._predominante = Componentes.texto("Sin datos", "valor")
        self._detalle = Componentes.texto("", "secundario")
        self._barras = BarrasEmociones()
        metricas = QWidget()
        rejilla = QGridLayout(metricas)
        rejilla.setContentsMargins(0, 8, 0, 0)
        self._rostros = self._crear_metrica(rejilla, 0, "Rostros en imagen")
        self._duracion = self._crear_metrica(rejilla, 1, "Duración")
        self._ritmo = self._crear_metrica(rejilla, 2, "Análisis por segundo")
        titulo = Componentes.texto("Expresión predominante", "seccion")
        panel = Componentes.panel(titulo, self._predominante, self._detalle, self._barras, metricas)
        panel.layout().addStretch(1)
        panel.setFixedWidth(340)
        return panel

    @staticmethod
    def _crear_metrica(rejilla: QGridLayout, fila: int, nombre: str) -> QLabel:
        """Añade una métrica y devuelve el texto de su valor."""
        valor = Componentes.texto("-", "seccion")
        rejilla.addWidget(Componentes.texto(nombre, "secundario"), fila, 0)
        rejilla.addWidget(valor, fila, 1, Qt.AlignmentFlag.AlignRight)
        rejilla.setColumnStretch(0, 1)
        return valor

    def alternar_camara(self) -> None:
        """Inicia la cámara o detiene lo que esté en marcha."""
        if self._controlador.activo:
            self.detener()
            self._imagen.avisar(VistaImagen.INVITACION)
            self._boton_exportar.setEnabled(False)
            return
        self._iniciar(self._ajustes.camara, f"Cámara {self._ajustes.camara + 1}")

    def abrir_archivo(self, ruta: str) -> None:
        """Analiza una foto o un video."""
        self.detener()
        extension = Path(ruta).suffix.lower()
        if extension in self.FOTOS:
            self._abrir_foto(Path(ruta))
        elif extension in self.VIDEOS:
            self._iniciar(ruta, Path(ruta).name)
        else:
            self._limpiar()
            admitidos = ", ".join(tipo[1:].upper() for tipo in self.FOTOS + self.VIDEOS)
            self._imagen.avisar(f"Este tipo de archivo no se puede analizar.\nFormatos admitidos, {admitidos}.")

    def detener(self) -> None:
        """Detiene la fuente y guarda la sesión si corresponde."""
        self._controlador.detener()
        self._cerrar_sesion()
        self._boton_camara.setText("Iniciar cámara")

    def _iniciar(self, fuente: int | str, nombre: str) -> None:
        """Empieza una sesión nueva."""
        self._limpiar()
        self._imagen.avisar(f"Abriendo {nombre}...")
        self._estado.setText(f"Abriendo {nombre}")
        self._boton_camara.setText("Detener")
        self._registro = RegistroSesion(nombre)
        self._controlador.iniciar(fuente, self._ajustes)

    def _abrir_foto(self, ruta: Path) -> None:
        """Analiza una foto."""
        self._limpiar()
        try:
            imagen = ArchivoImagen.leer(ruta)
        except ValueError as error:
            self._imagen.avisar(str(error))
            return
        self._mostrar_cuadro(imagen)
        self._recibir(self._controlador.analizar_foto(imagen, self._ajustes))
        self._estado.setText(f"Foto analizada, {ruta.name}")

    def _limpiar(self) -> None:
        """Deja la página sin resultados."""
        self._marcas.clear()
        self._mapa.limpiar()
        self._mostrar_resultados([])
        self._predominante.setText("Sin datos")
        self._estado.setText("En espera")
        for metrica in (self._rostros, self._duracion, self._ritmo):
            metrica.setText("-")
        self._imagen.senalar([])
        self._boton_exportar.setEnabled(False)

    def _mostrar_cuadro(self, cuadro: np.ndarray) -> None:
        """Muestra un fotograma."""
        self._imagen.mostrar(cuadro)
        self._boton_exportar.setEnabled(True)

    def _recibir(self, resultados: list[Resultado]) -> None:
        """Actualiza la página con un análisis nuevo."""
        self._imagen.senalar(resultados)
        self._mostrar_resultados(resultados)
        if self._registro is not None:
            self._registro.agregar(resultados)
            self._mostrar_progreso(self._registro)

    def _mostrar_resultados(self, resultados: list[Resultado]) -> None:
        """Escribe la expresión predominante y dibuja las barras."""
        self._rostros.setText(str(len(resultados)))
        if not resultados:
            self._predominante.setText("Sin rostros")
            self._detalle.setText(" ")
            self._barras.mostrar(None)
            return
        promedio = RegistroSesion.promediar(resultados)
        self._predominante.setText(ClasificadorEmociones.EMOCIONES[int(promedio.argmax())])
        cantidad = len(resultados)
        self._detalle.setText("Un rostro" if cantidad == 1 else f"Promedio de {cantidad} rostros")
        self._barras.mostrar(promedio)

    def _mostrar_progreso(self, registro: RegistroSesion) -> None:
        """Actualiza la duración, el ritmo y la línea de tiempo."""
        self._marcas.append(time.perf_counter())
        self._estado.setText("Grabando sesión" if self._ajustes.guardar_sesiones else "Analizando sin guardar")
        self._duracion.setText(Sesion.formatear_duracion(registro.transcurrido))
        if len(self._marcas) > 1:
            self._ritmo.setText(f"{(len(self._marcas) - 1) / (self._marcas[-1] - self._marcas[0]):.0f}")
        self._mapa.mostrar_reciente(*registro.ultimos(self.VENTANA), registro.transcurrido, self.VENTANA)

    def _cerrar_sesion(self) -> None:
        """Guarda la sesión en curso si tiene datos y así se ha elegido."""
        if self._registro is None:
            return
        sesion, self._registro = self._registro.cerrar(), None
        self._estado.setText("En espera")
        if self._ajustes.guardar_sesiones and not sesion.hay_rostros:
            self._estado.setText("Sesión no guardada, no hubo rostros")
        elif self._ajustes.guardar_sesiones:
            self._almacen.guardar(sesion)
            self._estado.setText("Sesión guardada en el historial")
            self.sesion_guardada.emit()

    def _terminar_video(self) -> None:
        """Cierra la sesión al acabar el video y deja a la vista el final."""
        self.detener()

    def _fallar(self, mensaje: str) -> None:
        """Explica por qué no hay imagen, sin perder lo medido."""
        self.detener()
        self._imagen.avisar(mensaje)
        self._boton_exportar.setEnabled(False)

    def _elegir_archivo(self) -> None:
        """Pide un archivo con el diálogo del sistema."""
        tipos = " ".join(f"*{extension}" for extension in self.FOTOS + self.VIDEOS)
        ruta, _ = QFileDialog.getOpenFileName(self, "Abrir archivo", "", f"Fotos y videos ({tipos})")
        if ruta:
            self.abrir_archivo(ruta)

    def _elegir_destino(self) -> None:
        """Guarda lo que se veía al pulsar, aunque el video siga avanzando."""
        copia = self._imagen.exportar()
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar imagen", "analisis.png", "Imagen PNG (*.png)")
        if ruta:
            self._estado.setText("Imagen exportada" if copia.save(ruta) else "No se pudo guardar la imagen")
