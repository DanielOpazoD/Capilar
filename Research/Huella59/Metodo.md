# Capilar 59 · Uso y reproducción

## Probar sin instalar dependencias

Abre Explorar.html de la carpeta de resultados. Elige una mano y prueba las posiciones, la luz y el control sin blanqueamiento. La línea discontinua muestra el remanente óptico conocido del simulador proyectado en su plantilla. La continua es la proyección de la red sobre su propia estimación inicial. La retirada simulada fija el cero visual. Las muestras extremas no llegan a cubrir todo el intervalo de 0 a 10 s. Los porcentajes no se extrapolan al tramo oculto. La descarga incluye el PDF con enlaces y su texto en Markdown.

## Lector local en macOS

Para una nueva grabación autorizada utiliza únicamente el pulpejo. Deja 1–2 s descubiertos antes de la presión del protocolo. Mantén dedo y cámara quietos al menos 10 s después de soltar. La guía de la aplicación propone 15 s si a los 5 s todavía no ha vuelto el color. El video puede durar hasta 40 s. Este lector de investigación limita sus decisiones a 10 s desde el inicio estimado de la retirada. Un rechazo no indica que la duración supere ese límite.

Tras extraer el ZIP, usa Python 3.12 compatible con los paquetes fijados, FFmpeg y ffprobe. En la carpeta que contiene Capilar y outputs se puede preparar un entorno con uv. El visor no necesita Python.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r outputs/Capilar-59/requisitos.txt
zsh outputs/Capilar-59/Medir-59.command outputs/Capilar-59/Ejemplo-1.mp4
zsh outputs/Capilar-59/Perfil-59.command outputs/Capilar-59/Ejemplo-1.mp4
```

Sin argumento, los dos lanzadores abren el selector de video. Medir verifica los recortes de las decisiones emitidas. Perfil produce un CSV nuevo junto al original con posición nominal y seguida sobre el plano de 90 × 160, huella inicial y remanente local en escala 0–1. La fracción proyectada se omite cuando hay indicios de que no existe huella suficiente. Puede haber perfil aunque el motor se abstenga y a la inversa. Para el perfil se requiere la visita de 9,8 s. El desplazamiento es el de la malla registrada. No se demostró seguimiento individual de cada porción de piel.

Para ejecutar las pruebas desde la misma raíz del ZIP se usa el entorno preparado.

```sh
export PYTHON="$PWD/.venv/bin/python"
cd Capilar/Research/Huella59
. ./entorno.sh
"$PYTHON" pruebas59.py -v
```

## Cómo auditar

1. Plan.md y Decision.md definen el primer examen. El sello codigo.sha256 se fijó antes de abrirlo. Los modelos huella59 y ajuste59 se comprueban con SHA-256. Replica.md fija la elección antes de generar las otras 144 manos. El código de la réplica solo evalúa la referencia y esa elección.
2. Los archivos Elegido.csv y Replica.csv contienen una fila por video. La lectura se considera válida únicamente si el T90 global programado se alcanzó antes o al emitir. Un acierto exige además error absoluto inferior a 0,50 s. Los errores medios excluyen las abstenciones y los falsos. Se repitieron las decisiones físicas de ambos bancos. La verificación de la variante completa del primer examen se conserva por separado.
3. El análisis retrospectivo trayectoria59.py utiliza las visitas de la cadena de 59, con la adaptación de visitas de 52, y vuelve a puntuar las políticas. No reconstruye detecciones previas que el seguimiento haya perdido. Los intervalos se calcularon por mano. Causas.json descompone las abstenciones. Los 557 casos rescatables por un selector perfecto no se entregan al usuario.
4. La prueba Espacial usa 48 manos adicionales sin influencia sobre la selección. Varía la posición de la huella sin mover la ubicación nominal del operador. Verifica la forma y el centroide dentro de la malla estimada. No mide la totalidad del campo físico.
5. Controles.json recoge las pruebas de escalón emparejado y desplazamiento del primer instante. Sonda.json contiene las dos semillas de cada arquitectura y los promedios de las predicciones. Los scripts exploratorios no alteran los pesos elegidos.

## Reconstrucción del laboratorio completo

Para reentrenar se necesitan los bancos históricos y entornos de 55 a 58B. Los MP4 masivos, datos intermedios de entrenamiento y entorno de Python no forman parte de la entrega. Con esos artefactos disponibles, desde Research/Huella59 y tras cargar entorno.sh, el orden es el siguiente.

- Generar banco59.py y preparar previa59.py. Correr verdad59.py, pulpejo59.py, red59.py con cada argumento 55, 56, 57 y finalmente pack. Ejecutar historico59.py, medir59.py y ajustar59.py.
- Ejecutar examen59.py piloto y verificar59.py piloto ensayo. Los datos de desarrollo, pilotos y evaluación pertenecen a manos distintas. Para reproducir los resultados oficiales usar los pesos distribuidos y no sobrescribir los sellos. Un nuevo entrenamiento debe guardarse como un experimento distinto.
- Ejecutar examen59.py, verificar59.py, resumen59.py final, lectura59.py, banco59b.py, previa59b.py y lectura59.py replica. Luego trayectoria59.py, lateral59.py, espacial59.py, causas59.py, escalon59.py y sonda59.py.
- El generador panel59.py requiere las escenas laterales. Las pruebas de interfaz usan Chrome y playwright-core. El generador tratado59.py usa ReportLab y fuentes de macOS. Sus productos finales ya están incluidos.

Investigación de ingeniería. No se estableció equivalencia entre el tiempo óptico, el momento de descarga física, el criterio perceptivo humano y el pronóstico de un paciente.
