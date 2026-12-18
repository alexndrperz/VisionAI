# Analizador de expresiones faciales

Aplicación de escritorio para Windows que detecta rostros y estima su expresión con la cámara, en videos y en fotos.
Todo se procesa en el equipo. Reconoce enojo, desprecio, asco, miedo, felicidad, neutral, tristeza y sorpresa.

## Uso

- **Para el cliente:** `dist\AnalizadorExpresiones\AnalizadorExpresiones.exe`. No necesita Python; hay que entregar la carpeta completa.
- **Para desarrollo:** `iniciar.bat`, que crea el entorno la primera vez (requiere Python 3.12).
- **Para generar el ejecutable:** `empaquetar.bat`.

## Funciones

- Análisis en vivo de varios rostros, con la evolución del último minuto.
- Historial de sesiones con informe PDF y datos CSV.
- Ajustes de cámara, detección, estabilidad y nombre de la organización en los informes.
- Ayuda integrada y atajos de teclado.

El historial y los ajustes están en `%LOCALAPPDATA%\AnalizadorExpresiones`. Solo contienen porcentajes y tiempos, nunca imágenes.

## Cómo funciona

1. `HiloVideo` lee la fuente y `HiloAnalisis` analiza siempre el fotograma más reciente.
2. `DetectorRostros` (YuNet) localiza los rostros y `ClasificadorEmociones` (EfficientNet-B0) calcula las probabilidades.
3. `Suavizador` promedia los fotogramas de cada rostro para evitar parpadeos.
4. `RegistroSesion` acumula hasta cinco mediciones por segundo y `AlmacenSesiones` las guarda en SQLite.

## Precisión medida

Con 800 rostros públicos etiquetados (100 por emoción) acertó el 66 %; al azar sería 12,5 %.

| Felicidad | Enojo | Asco | Miedo | Tristeza | Sorpresa | Neutral | Desprecio |
|---|---|---|---|---|---|---|---|
| 93 % | 81 % | 75 % | 69 % | 62 % | 60 % | 44 % | 42 % |

Las fotos podrían coincidir en parte con las de entrenamiento, así que la cifra puede ser optimista.

## Antes de vender

- **Modelo de emociones:** está entrenado con AffectNet, cuya licencia académica limita el uso a investigación y educación no
  comerciales. Hay que aclarar los derechos, obtener una licencia o sustituir `modelos\emociones.onnx` por un modelo con uso comercial permitido.
- **Qt (PySide6):** se usa bajo LGPL, que impone condiciones al distribuir la aplicación.
- **Normativa:** la Unión Europea prohíbe inferir emociones en el trabajo y en centros educativos, salvo por motivos médicos o de seguridad.
- El ejecutable no está firmado, por lo que Windows puede mostrar un aviso al abrirlo.

## Pruebas

```
.venv\Scripts\python.exe -m unittest discover -s pruebas -t .
```

## Origen de los modelos

- `detector_rostros.onnx`: https://github.com/opencv/opencv_zoo (MIT)
- `emociones.onnx` (`enet_b0_8_best_vgaf`): https://github.com/HSE-asavchenko/face-emotion-recognition
