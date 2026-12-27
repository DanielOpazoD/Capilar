# Comprobación y réplica

El ZIP contiene el código de la ronda, las redes y los resultados. En su directorio ejecutar `python3 verificar78.py` sin -O para revisar pesos, métricas de los tres lectores y conteos del banco de señales. Solo se requiere la biblioteca estándar. Abrir Panel.html sin conexión para cambiar de tipo de acceso, red y tiempo observado.

## Reproducción desde el repositorio

Para leer video y entrenar se necesitan los módulos y bancos de [77](../Frontera77/Reproducir.md) incluidos los tensores de 76, OpenCV, PyTorch, NumPy, SciPy y scikit-learn. Usar Python 3.12, entorno activado, desde Research/Observacion78. El código experimental no se instala en la aplicación. Los MP4 de pruebas, intérprete y credenciales quedan fuera del ZIP.

```sh
set -e
. ./entorno.sh
export P="$(command -v python)"
export OMP_NUM_THREADS=2
python -B -c 'from examen78 import verify; verify()'
python -B lector78.py /ruta/al/video.mov
```

La última orden analiza localmente un video vertical y separa la pista de movimiento del T90. El resultado sin cifra es una abstención. Para las comparaciones de exposición y pliegues ver [Realismo](Realismo.md) y ejecutar `python -B rojo78.py` para repetir el intento de reconstrucción. Para el experimento de reconstrucción se usó la GPU del Mac.

## Reentrenamiento opcional

Los trabajos de [Google Cloud](nube/Repetir.md) tienen coste. Para una nueva corrida usar una copia independiente sin Sello.json y colocar pesos e informes en build/r78/gpu dentro de Capilar. Se necesita el banco de aprendizaje build/r76/banco74.npz. El paso de calibración requiere las cinco cohortes anteriores con sus intermedios. Los valores pueden variar entre plataformas. No reutilizar un sello anterior en una nueva corrida.

```sh
python -B inferir78.py
python -B entrada78.py prueba76 replica76 extra76 ciega77 replica77 --workers 4
python -B puerta78.py
python -B examen78.py sellar
```

## Exámenes

Desde un sello fijado se puede regenerar el estudio de señales y las pruebas de video. Crear el banco con `zsh banco.sh ciega78` solo si falta. Se usa el simulador histórico con dos rangos de semillas, sin muestras de entrenamiento. Se puede adelantar el procesamiento de los puntos del primer estrato, como se hizo en esta corrida. Se conservan las mismas imágenes y el mismo extractor.

```sh
python -B escalera78.py
python -B entrada78.py ciega78 --workers 4
python -B referencia78.py
python -B inicio78.py r78 ciega78 100 > Retirada.json
python -B informe78.py
python -B riesgo78.py
python -B diagnostico78.py
python -B ajuste78.py test
python -B releer78.py
python -B verificar78.py
python -B panel78.py
```

Las dos primeras comparaciones se leen en Escalera.json y Resultados.json. Gemelos.csv recoge el brazo con luz al final de la ventana. Comparacion.csv contiene los registros de video y sus variantes. La relectura vuelve a decodificar una selección de los MP4 y conserva la primera decisión histórica suministrada al motor. Usa CPU y exige que cada tiempo coincida con la lectura por lotes a menos de un fotograma de 30 fps. Solo los MP4 originales se releen de esta manera. Los controles ópticos alterados están incluidos en el examen principal.

El adaptador informe78.py ejecuta el examen sellado y ordena como texto las etiquetas de estrato para permitir valores ausentes en guante. Diagnostico.json desglosa el primer motivo de rechazo y las combinaciones de causas de falta de consenso. Secundario.json usa exclusivamente el ajuste ya guardado en Ajuste.json. Para volver a entrenar ese ajuste en otra copia sin el archivo ejecutar `python -B ajuste78.py fit` tras preparar las predicciones de las cohortes de 77.
