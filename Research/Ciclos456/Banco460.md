# Banco de evaluación de Capilar 460

La pregunta del ensayo es si los lectores siguen acertando en escenas nuevas cuando cambian los dedos, la trayectoria del color y la calidad del archivo. Se conserva el diseño de [454](../Ciclos450/Banco454.md) para comparar los formatos dentro de la misma mano. Las semillas, las asignaciones y los tiempos se vuelven a sortear. Los resultados de las nuevas manos miden generalización dentro del simulador. Las imágenes de personas y la captura directa de un iPhone quedan fuera de este ensayo.

## Particiones

| Partición | Semillas | Manos | T90 <6 s | 6 a <7 s | 7 a <8 s | 8 a 8,5 s | Controles | Archivos |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Desarrollo | 31019001–31019008 | 8 | 1 | 2 | 3 | 2 | 16 | 72 |
| Examen | 31020001–31020024 | 24 | 3 | 6 | 9 | 6 | 48 | 216 |
| Réplica | 31021001–31021024 | 24 | 3 | 6 | 9 | 6 | 48 | 216 |

Las columnas de tiempos y controles corresponden a una sola codificación. Cada mano produce tres escenas, cada una con tres archivos. En las dos particiones de evaluación hay 48 manos nuevas y 432 películas. Los 90 videos lentos provienen de 30 manos. La unidad de remuestreo es la mano, con sus nueve repeticiones juntas. El examen y la réplica usan el mismo motor de generación.

## Qué cambia en cada mano

Se distribuyen seis factores binarios en bloques ortogonales de ocho manos. La cinética es de Hill o biexponencial. Varían el contraste del tejido, la luz, dos parámetros de movimiento y la presencia de un cambio artificial en otro dedo. El dedo que recibe la compresión y el dedo vecino tienen identificadores distintos. En la mitad de las manos se activa intencionalmente el distractor del dedo vecino. El procedimiento asigna el mismo número de manos por nivel de cada factor dentro de cada partición. Se registra la presencia de guante y el número de dedos generados, sin fijar sus recuentos.

Una trayectoria completa cruza el 90 % por primera vez en el cuadro programado. La detenida se interrumpe cuando la recuperación media alcanza un tope de 80, 85, 88, 89 o 89,5 %. La nula carece de blanqueamiento en el objetivo y por lo tanto no hay un tiempo de recuperación que pueda definirse para ella. Las dos últimas trayectorias son controles para T90. Si se cambia al 88,5 %, 24 de los 48 controles detenidos de las particiones de evaluación pasan a tener cruce por definición. Por ello se deben conservar tanto el desenlace original como el alternativo y sus denominadores.

Las referencias se obtienen del estado simulado ponderado de 13 zonas. La serie incluye el inicio de la retirada y los 300 cuadros siguientes a 30 Hz. Para cada nivel del 60 al 95 % en pasos de medio punto porcentual se guarda el primer cuadro que alcanza el nivel, expresado como segundos desde la retirada. Si no hay cruce observado se guarda un valor nulo. En una recuperación completa un T95 sin cruce dentro de diez segundos queda censurado. Una detención programada por debajo del nivel o un control sin blanqueamiento requieren un tratamiento distinto.

## Comparación de fuentes

Cada terna usa exactamente la misma secuencia RGB de ocho bits a la entrada del codificador. Se verifica la huella de todos los cuadros y, en el brazo RGB, la igualdad después de descodificar con OpenCV. Se usa H.264 RGB sin pérdida (CRF 0) y dos versiones H.264 YUV 4:2:0 (CRF 18 y 28). El contraste entre CRF 18 y 28 mantiene la conversión cromática. El contraste frente a RGB incluye también el cambio de espacio de color y submuestreo de crominancia. El algoritmo de captura lee un archivo por vez. Las etiquetas, los datos latentes y las identidades de las parejas se conservan para la evaluación.

## Reproducción

Desde Research/Ciclos456 en el repositorio completo con los entornos de simulación históricos, FFmpeg y aserciones activas:

```bash
source ./entorno.sh
CAP_RENDER=7 bash simular460.sh render
CAP_CPU=7 CAP_COLOR=2 bash simular460.sh capture
"$P" -B colisiones460.py
bash simular460.sh profiles
"$P" -B -m unittest pruebasBanco460
```

Se puede añadir `desarrollo`, `examen` o `replica` a cualquiera de los tres comandos de generación para trabajar por partición. La ejecución original comenzó cada captura al estar listos los videos de su partición y comenzó cada cálculo de perfiles después de completar esa captura. El directorio de trabajo es `build/ciclos456/banco`. Los manifiestos en `meta` incluyen identidades y referencias del simulador. `banco460.inputs(tag)` y `banco460.profiles(tag)` recuperan las matrices intermedias. `banco460.read(tag)` adjunta los datos de referencia, que deben mantenerse fuera del lector. Para descartar una mezcla de experimentos se comprueban las semillas y claves frente a los registros históricos y se cotejan las huellas de archivo con 448 y 454. Cambiar FFmpeg o el entorno numérico puede alterar las huellas y el resultado.

## Comprobaciones previas a la lectura

En la ejecución de esta ronda se recuperaron sin cambios los 80 682 cuadros de las 168 secuencias RGB. Cada trayectoria detenida contiene la misma evolución media que su pareja hasta alcanzar el límite, con diferencia máxima admitida de 10⁻⁹. Las 48 manos del examen y la réplica incluyen veinte con guante y siete con tres dedos. El subconjunto de tres dedos es pequeño, en particular en la réplica donde solo hay dos. Se debe presentar esa cifra si se desglosa el rendimiento por número de dedos.

Hay 504 identificadores de toma y 503 contenidos distintos por SHA-256. De los 432 videos finales, dos archivos CRF 28 de una misma mano de réplica, uno completo y otro detenido, son idénticos byte por byte. Ambos forman parte de la evaluación y deben recibir la misma decisión observando solo la película. Esto documenta una limitación de información en una pareja específica. No implica que los 431 archivos distintos sean distinguibles entre sí mediante el contraste del tejido. Los perfiles ópticos y los candidatos se evalúan por separado.

## Prueba de indistinguibilidad por compresión

Para el análisis de Capilar 458, `"$P" -B colisiones460.py` lee únicamente las 144 parejas completa–detenida de examen y réplica desde los archivos generados. Verifica la identidad de cada MP4 mediante SHA-256 y compara píxel a píxel los tres canales BGR de OpenCV, desde el primer cuadro del video hasta encontrar una diferencia o llegar a T90 + 15 cuadros inclusive. Cada pareja parte de dos secuencias fuente distintas. Los resultados de los lectores no intervienen.

En [Colisiones460.json](Colisiones460.json), `firstFrame` es el primer cuadro con alguna diferencia, contado desde la retirada programada a 30 Hz. El cero corresponde a la retirada. Un valor negativo informa de una diferencia previa a la retirada. Un valor nulo indica que hasta medio segundo después del T90 no apareció diferencia. La igualdad de los archivos completos se decide aparte por los bytes del MP4 (`sameFile`). Diferencias de un solo píxel en cualquier lugar de la escena pueden deberse al codificador. Su detección no basta para afirmar que la trayectoria del tejido sea reconocible.

| Formato | Pares | Iguales hasta T90 | Iguales hasta T90 + 0,5 s | MP4 idéntico |
|---|---:|---:|---:|---:|
| RGB sin pérdida | 48 | 0 | 0 | 0 |
| CRF 18 | 48 | 0 | 0 | 0 |
| CRF 28 | 48 | 10 | 4 | 1 |
| CRF 28, subconjunto de 6 a menos de 8 s | 30 | 5 | 1 | 1 |

No hubo diferencias antes de la retirada en ninguna de las 144 parejas. En CRF 28 las cuatro parejas idénticas hasta medio segundo tras T90 se distribuyen en una en examen y tres en réplica. Si el lector observa más de medio segundo adicional, la prueba con ese límite no permite concluir que los tres pares con archivos distintos sigan siendo indistinguibles después.
