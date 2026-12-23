# Capilar 412 · Examen de velocidad en un intervalo amplio

El banco contiene **960 intentos en 48 manos simuladas nuevas**. El primer movimiento de retirada marca el origen. La recuperación alcanza el T90 en el primer cuadro con déficit óptico ponderado de 10 % o menor. Cada T90 se fija en un cuadro nativo a 30 Hz, desde 2 hasta 8,5 s inclusive. El análisis abarca la ventana hasta 9,90 s. Hay una duración por mano, con 48 tiempos distintos. Se incluyen 7,967, 8,000 y 8,033 s. La única observación del tiempo exacto de 8 s es una mano con ocho variantes.

## Distribución antes de la lectura

| Serie | T90 de la llegada | Manos | Con guante | Llegadas | Detenidas | Sin evento |
|---|---|---:|---:|---:|---:|---:|
| Examen | 2 a <6 s | 6 | 0 | 48 | 48 | 24 |
| Examen | 6 a <7 s | 6 | 4 | 48 | 48 | 24 |
| Examen | 7 a <8 s | 6 | 2 | 48 | 48 | 24 |
| Examen | 8 a 8,5 s | 6 | 5 | 48 | 48 | 24 |
| Réplica | 2 a <6 s | 6 | 3 | 48 | 48 | 24 |
| Réplica | 6 a <7 s | 6 | 1 | 48 | 48 | 24 |
| Réplica | 7 a <8 s | 6 | 2 | 48 | 48 | 24 |
| Réplica | 8 a 8,5 s | 6 | 3 | 48 | 48 | 24 |
| Total | 2 a 8,5 s | 48 | 20 | 384 | 384 | 192 |

Las detenciones y las ausencias de evento carecen de T90. La tabla las agrupa según la duración de la llegada en la misma mano. Los números de banda en los metadatos valen 0, 1, 2 y 3 en orden de tiempo. La réplica complementa el calendario de exposición y tiempos del examen. Ambas series pertenecen al mismo simulador. La distribución equilibrada por tramo sirve para estudiar la sensibilidad a la velocidad y no estima la frecuencia de estos cuadros en pacientes.

Cada mano aporta dos familias de curvas, de Hill y de dos velocidades. Cada llegada tiene una detención emparejada con los mismos parámetros iniciales. Por tramo combinado se distribuyen tres manos en cada uno de los topes 88 %, 89 %, 89,5 % y 89,9 %. Dentro de cada serie y tramo, tres manos usan contraste 1,1 y tres usan 2,65. El simulador asigna el guante según la mano. Su presencia varía con el tramo y puede confundir una comparación entre grupos. No se corrigió esta desigualdad sustituyendo manos.

Cada una de las cinco trayectorias por mano se registra con luz estable y con luz descendente. Una de esas dos escenas incluye movimiento adicional. Cada asignación se aplica a tres de las seis manos en cada serie y tramo. Dentro de una mano no se pueden separar completamente los efectos del movimiento y de la luz. Las dos escenas se codifican a CRF 18 y 28, con el mismo flujo RGB para ambas calidades. El archivo individual llega al lector sin su pareja, etiquetas de simulación ni calendario.

## Integridad y límites

La [auditoría física](Banco412b.json) verificó las huellas de los 240 originales, 480 entradas RGB al codificador y 960 archivos. Hay 959 MP4 únicos. En la mano 30801016, el original que llega a los 8 s y el detenido al 89,5 % en la curva de dos velocidades dieron **archivos idénticos en CRF 28** pese a las diferentes entradas RGB. Se conservaron ambos. Cualquier regla determinista aplicada solo a esos bytes dará la misma respuesta en los dos desenlaces.

Las semillas, claves y huellas de los archivos de examen no coinciden con los 10.664 intentos históricos de 370 a 406 ni con los 144 del ensayo de velocidad posterior a 406. También se verificó la separación de los 768 videos de entrenamiento en 24 manos de 408, incluyendo los originales y flujos de entrada anteriores al códec. Se cotejó por separado la ausencia de coincidencias de semillas, claves y huellas con las 288 películas del estudio de velocidad de 412. Los 20 intentos de una mano comparten anatomía. Para estudiar incertidumbre hay que remuestrear las manos completas. El banco carece de capturas reales y de validación clínica.

## ¿Desde cuándo difieren los píxeles de una llegada y su detención?

La [comparación por pareja](Pixeles412b.json) incluye el primer cuadro diferente respecto de la retirada y la huella YUV cuando todas las imágenes coinciden. Se decodificaron los planos YUV 4:2:0 de cada pareja en orden, comprobando frecuencia y marcas temporales hasta el primer cuadro diferente. Los conteos incluyen el cuadro del instante indicado. Una única diferencia en un píxel basta para dejar de contar la pareja como idéntica. La suma por calidad es de 192 parejas, con 48 en cada intervalo.

| T90 | CRF | Idénticas hasta T90 | T90 + 0,5 s | T90 + 1 s | 9,9 s desde la retirada |
|---|---:|---:|---:|---:|---:|
| 2 a <6 s | 18 | 2 | 0 | 0 | 0 |
| 2 a <6 s | 28 | 14 | 0 | 0 | 0 |
| 6 a <7 s | 18 | 3 | 0 | 0 | 0 |
| 6 a <7 s | 28 | 16 | 5 | 4 | 0 |
| 7 a <8 s | 18 | 2 | 0 | 0 | 0 |
| 7 a <8 s | 28 | 15 | 2 | 1 | 0 |
| 8 a 8,5 s | 18 | 3 | 0 | 0 | 0 |
| 8 a 8,5 s | 28 | 16 | 4 | 3 | 2 |
| Total | 18 | 10 | 0 | 0 | 0 |
| Total | 28 | 61 | 11 | 8 | 2 |

**Dos parejas quedaron visualmente idénticas hasta el último cuadro**. Además de la duplicación de archivo completa en 30801016, en 30802012 la llegada de 8,133 s y la detención al 89,9 % de la curva Hill con iluminación descendente tienen archivos MP4 diferentes y las mismas imágenes decodificadas. En esta segunda pareja, los flujos YUV sin comprimir dan, por FFmpeg, la misma huella SHA-256 `8c460feaf24c5988c6e7d280430555e2609c9f6c47290f2fdc89430546296e0f`. Las claves son `376fa3876eb3edb333ed74f1` y `dfc431883d407be3c117934c`.

Esta comparación evalúa la información disponible a nivel de píxel en dos grabaciones conocidas. Una diferencia visible para el comparador podría carecer de utilidad para medir una sola grabación. Las marcas se refieren a la retirada programada por el simulador y no a la que estime el lector.

## Reproducción desde el repositorio

Ejecutar desde Research/Ciclos408 después de preparar los tríos de entrenamiento. La auditoría requiere sus metadatos y las tablas históricas. Los procesos de color y de referencia escriben en subcarpetas distintas de build/ciclos408/banco. Los perfiles se preparan con el lector histórico. El código de esta fase no invoca los nuevos pesos de 408–412.

```bash
source ./entorno.sh
"$P" -B -m unittest pruebas412b
bash simular412.sh render
"$P" -Bu pruebas412b.py --audit
uv run --with av==19.1.0 --with numpy python -Bu pixeles412b.py
"$P" -B -m unittest pruebas412b
bash simular412.sh parity
bash simular412.sh capture
bash simular412.sh profiles
```


## Control de la preparación del lector histórico

Por la carga simultánea del equipo se interrumpió la primera captura después de guardar 74 lecturas de referencia y 121 registros de color. Se inventariaron 316 ficheros antes de reanudar el cálculo. La captura omite los registros ya existentes solo cuando su huella del MP4 coincide. Se conservaron los modelos y el lector histórico originales.

En los trabajos restantes se reutilizó, dentro de cada proceso, la huella de archivos fijos de los sellos históricos 178 a 232 si coinciden dispositivo, inodo, tamaño y marcas de modificación y de cambio de estado en nanosegundos. Se comprueba la cadena completa sin caché antes y después del lote. Las huellas de las películas se recalculan en cada lectura. La comprobación `parity` ejecuta ambas vías en cuatro películas alternando el orden y exige igualdad exacta de los bytes de salida. Las cuatro coincidieron. Excluyendo la primera, afectada por la carga inicial del lector, el tiempo de CPU total fue de 12,61 s sin caché y 12,56 s con ella. La prueba no demuestra una aceleración relevante.

| Clave de película | SHA-256 compartido por ambas vías |
|---|---|
| `a7f971b39e6d996063b04090` | `02b3703a35f09e97d67f431f91ddf6ec64a42b70d8e4803a1e5e2e7cedd15958` |
| `ff75b250b9d1448c5aa92511` | `4c98f259c4da6144ba2cfbdc9adf4cb1bfa6626a0f1ca0c3d3e9af7cbbf3d705` |
| `4b3392577b5e1521178de416` | `fe35aed413fd10ca431eb325e03c98f414f51b8c5c5422b19a718f5acb5cfbbc` |
| `df2aa0946e09c650417df77a` | `ed5789e42a3ab8d37ac70bc591c7a8f9f3092ed80d789fef9d51c5e529fa5624` |

La toma terminó con 480 perfiles útiles como entrada en cada serie. Se comprobó que los 316 ficheros inventariados conservaron sus huellas tras la reanudación. En la réplica se adelantaron trabajos en carpetas separadas con el mismo lector y se verificaron sus bytes frente al banco final. Cuatro referencias coincidieron al transitar entre las colas y se calcularon por duplicado. Los cuatro resultados fueron idénticos y cada archivo ocupa una sola fila. El lote conserva las 960 observaciones previstas. La disponibilidad de un perfil de entrada no implica que el lector entregue un T90.
