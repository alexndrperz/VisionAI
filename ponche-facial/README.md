# Control de asistencia

Aplicación de escritorio para Windows donde los empleados ponchan con su rostro. Todo se procesa en el equipo y no se guardan fotos.

## Uso

- **Para el cliente:** `dist\ControlAsistencia\ControlAsistencia.exe`. No necesita Python; hay que entregar la carpeta completa.
- **Para desarrollo:** `iniciar.bat`, que crea el entorno la primera vez (requiere Python 3.12).
- **Para generar el ejecutable:** `empaquetar.bat`.

Primeros pasos: abre Empleados, crea la clave de administrador, agrega un empleado y registra su rostro. Después inicia la cámara en Ponche.

## Resetear los registros

Cierra la aplicación y ejecuta uno de estos comandos desde esta carpeta:

```
dist\ControlAsistencia\ControlAsistencia.exe --resetear-registros
.venv\Scripts\python.exe main.py --resetear-registros
```

Borra todos los ponches y conserva empleados, rostros y ajustes. Pide confirmación y la clave de administrador, y antes guarda
una copia en `%LOCALAPPDATA%\ControlAsistencia\respaldos`. Para volver atrás, reemplaza `asistencia.db` por esa copia con la
aplicación cerrada. Las copias incluyen las huellas de los rostros: bórralas cuando ya no hagan falta.

## Reglas

- Toca salida si hay una entrada abierta de las últimas 16 horas; si no, toca entrada. Admite turnos que pasan de medianoche.
- No se puede volver a ponchar durante un minuto.
- Los ponches no se borran: se anulan y se pueden restaurar. Los manuales exigen un motivo.
- Una jornada sin entrada o sin salida no suma horas hasta corregirla.

## Datos

Están en `%LOCALAPPDATA%\ControlAsistencia`: `asistencia.db` (SQLite) y `ajustes.json`.

Para cambiar de base de datos, crea una clase que implemente `Repositorio` (`src\repositorio.py`) y úsala en `crear_contexto`
de `main.py`. El resto del código no depende de SQLite, salvo los avisos de error de `main.py` y `src\pagina_ajustes.py`.

## Cómo funciona

1. `DetectorRostros` (YuNet) localiza el rostro y `ExtractorHuella` (SFace) lo convierte en 128 números.
2. `Identificador` lo compara con los empleados activos y, ante la duda, no responde.
3. `FlujoPonche` exige varias coincidencias seguidas, un giro de cabeza hacia un lado al azar y otra identificación.
4. `ServicioAsistencia` decide el tipo de ponche y `Jornada` calcula las horas.

## Precisión medida

Simulación con fotos públicas (LFW): 100 empleados con 3 fotos registradas cada uno, 427 consultas y 600 personas ajenas.

| Reconocimiento | Reconocidos a la primera | Confundidos con otro | Ajenos aceptados |
|---|---|---|---|
| Flexible (0,45) | 99,5 % | 0 | 2 de 600 |
| **Equilibrado (0,50)** | **98,8 %** | **0** | **0 de 600** |
| Estricto (0,55) | 96,7 % | 0 | 0 de 600 |

## Límites y requisitos antes de vender

- El giro frena fotos, pero no garantiza detener un video preparado, una máscara o a un gemelo. No equivale a un sensor de profundidad.
- Las huellas son datos biométricos: hay que cumplir la ley de protección de datos del país, pedir consentimiento y ofrecer una alternativa.
- La base de datos no está cifrada y la clave solo protege la aplicación. Usa una cuenta de Windows con acceso restringido.
- La hora es la del equipo; impide que los empleados puedan cambiarla.
- YuNet (MIT) y SFace (Apache 2.0) permiten uso comercial según sus licencias; conviene confirmar el origen de los datos de
  entrenamiento de SFace. PySide6 se usa bajo LGPL.
- El ejecutable no está firmado, por lo que Windows puede mostrar un aviso.

## Pruebas

```
.venv\Scripts\python.exe -m unittest discover -s pruebas -t .
```

Modelos: https://github.com/opencv/opencv_zoo
