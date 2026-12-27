# Simulador 82 · Recuperación, detención y efectos de luz emparejados

La misma mano aparece en diez películas. Su geometría, exposición, ruido, cámara, movimiento del operador, posición de los vecinos, color de reposo y patrón de pulsación se conservan dentro de cada contraste. El generador toma las 13 curvas regionales de 74 y los factores de tejido y exposición de [81](../../Competencia81/simulador/README.md). El T90 de referencia corresponde al primer cruce del 90 % en esa señal latente, con origen en la retirada. No se extrae de los píxeles comprimidos.

| Grupo | Semillas | Manos | MP4 | Amplitud |
|---|---|---:|---:|---|
| ajuste | 3680001–3680090 | 90 | 900 | 45 originales y 45 reforzadas |
| prueba | 3690001–3690060 | 60 | 600 | Reforzada |
| testigo | 3691001–3691060 | 60 | 600 | Original |

En cada grupo se reparten las manos por mitades entre las cámaras de examen y réplica. Para la señal original los factores tisular y de exposición son 1. En prueba se cruzan tres factores tisulares (2, 3,25 y 4,5) con cinco exposiciones (0,88, 1,16, 1,48, 1,80 y 2,10), dos manos por combinación y cámara. La asignación es por permutación determinista, independiente de los tiempos sorteados. No son valores clínicamente calibrados.

Cada mano aporta una duración corta entre 1,25 y 4 s y otra entre 4 y 9,5 s. La segunda se distribuye en tres bandas uniformes de 4 a menos de 6 s, 6 a menos de 8 s y 8 a menos de 9,5 s. Dentro de cada cámara de prueba y testigo hay diez manos por banda. La banda se refiere al T90 latente del positivo correspondiente. Una detención nunca tiene T90. El intervalo después de la retirada dura diez segundos a 30 cuadros por segundo.

## Orden de las películas

| Índice | Qué cambia | Referencia para comparar |
|---:|---|---:|
| 0 | Corta completa | — |
| 1 | Se detiene antes de completar la corta | 0 |
| 2 | Larga completa | — |
| 3 | Se detiene antes de completar la larga | 2 |
| 4 | Ausencia de blanqueamiento reactivo | — |
| 5 | Recuperación todavía activa al terminar la ventana | — |
| 6 | Corta, con rebote posterior al cruce | 0 |
| 7 | Larga, con rebote posterior al cruce | 2 |
| 8 | La misma detención larga con destello local | 3 |
| 9 | La misma detención larga con cambio cromático aparente | 3 |

Los índices 0, 2, 6 y 7 tienen cruce. Sus cuatro películas representan solo dos tiempos independientes dentro de una mano. Los controles 1 y 3 pueden tener detención brusca o progresiva, con déficit residual superior al 10 %. La designación «limpia» significa que no se agregó el desafío de los índices 8 y 9. La óptica de fondo, incluidas las perturbaciones de iluminación propias del generador, puede seguir presente.

Para agrupar por duración se usa `T` o `index82`. El campo heredado `case=lento` designa todas las recuperaciones completas del generador, incluidas las rápidas. Las primeras veinte semillas de cada cámara de ajuste (3680001–3680020 y 3680046–3680065) suman diez manos por combinación de cámara y amplitud original o reforzada.

## Artefactos ópticos

Los controles 8 y 9 reutilizan literalmente las curvas, asignación regional de píxeles, ponderaciones y déficit de 3. Todos los efectos se dibujan durante la composición de la escena, antes del operador, el movimiento global, el ajuste de exposición, el ruido de cámara y la codificación MP4. Se aplica un pulso de envolvente seno al cuadrado, centrado en el pulpejo y limitado al dedo diana. El centro nominal se obtiene del atlas al inicio, con una ligera deriva horizontal para el brillo. Se prueban dos efectos.

- **Brillo.** Aporte aditivo RGB casi blanco de anchura pequeña.
- **Cambio cromático.** Modulación multiplicativa más ancha, con pequeño incremento relativo de rojo y mayor descenso de verde que de azul, sin cambiar la perfusión.

El inicio nominal se sitúa entre −0,20 y +0,10 s respecto al momento del cruce de la recuperación larga de la misma mano, acotado por arriba en 9,10 s. La duración se sortea de 0,55 a 1,75 s y se acorta hasta el final de la ventana cuando sea necesario. La fuerza está entre 0,11 y 0,31 en la composición lineal. Es un desafío intencionadamente sincronizado con una fecha plausible y no estima cuán habituales son estos artefactos en grabaciones humanas.

## Comprobaciones

Al crear cada mano se compara el MP4 decodificado hasta el primer cuadro distinto en cada pareja. Se exige igualdad píxel a píxel antes de la bifurcación latente de las detenciones, hasta el T90 de los positivos con rebote y hasta el inicio de los dos efectos ópticos. La verificación posterior reconstruye los perfiles latentes y comprueba esas igualdades y los SHA-256 de los MP4. Las cifras de color en [Integridad.json](Integridad.json) comparan los índices 8 y 9 con 3 en el cuadro más cercano al máximo del pulso, promediando RGB en un disco de radio 3 píxeles a anchura de referencia 90, situado en el centro inicial proyectado por la transformación global. Es una medida descriptiva de visibilidad. La deformación local, la perspectiva, la saturación y el códec pueden desplazar o reducir el cambio.

La identidad de las películas, los tiempos, los índices, las parejas y las coordenadas se usan solo al generar o evaluar. El lector no debe recibir ninguno de estos datos. Para incertidumbre, la unidad de remuestreo es la mano. Los cambios de luz y rebote no crean nuevas manos independientes.

En la generación local, los 2.100 MP4 tuvieron SHA-256 distintos y ninguno coincidió con los 21.364 archivos previos cotejados. Se conservaron los 1.260 prefijos exigidos y todas las parejas divergieron al menos en un píxel después del prefijo. Eso demuestra que el cambio alcanza el archivo, pero no garantiza que sea distinguible a simple vista.

| Grupo | Manos con guante | Brillo, mediana de ΔG | G subió | Cambio cromático, mediana de ΔG | G bajó |
|---|---:|---:|---:|---:|---:|
| Ajuste | 46/90 | +19,81 | 90/90 | −5,80 | 89/90 |
| Prueba | 33/60 | +18,49 | 59/60 | −7,24 | 60/60 |
| Testigo | 31/60 | +16,91 | 60/60 | −4,69 | 59/60 |

ΔG es el cambio de verde en niveles de 0 a 255 respecto de la detención sin el efecto añadido. Los tres cambios de signo inesperado o nulos se conservaron en la evaluación.

## Reproducción

Requiere los generadores y pesos de referencia del repositorio, Python, NumPy, OpenCV, SciPy y FFmpeg con libx264. Desde `Research/Competencia81`, activar el entorno Python del proyecto, cargar `. ./entorno.sh` y entrar en `../Invariancia82/simulador`.

```sh
python -Bu peliculas82.py
python -Bu integridad82.py
python -B controles82.py -v
```

El generador rechaza grupos de destino existentes y publica cada manifiesto por mano mediante reemplazo atómico tras verificar las diez películas. Para verificar los datos ya generados se usan solo los dos últimos comandos. Se permite `integridad82.py --esperar` para iniciar la auditoría mientras se crea el banco. Los archivos se escriben bajo `build/r82/<grupo>/clips`, con metadatos por semilla y un manifiesto global `build/r82/<grupo>.json`.

## Desafío independiente con iluminación cruzada

En el banco principal los efectos agregados solo aparecen en controles. Un algoritmo podría evitar falsos positivos rechazando la aparición de luz intensa, aunque el tejido sí recuperara su color. El [desafío](desafio82.py) mide ese coste en 24 manos nuevas (3700001–3700024). Cada una aparece en seis películas. El cruce largo y su detención emparejada se repiten con la misma luz en ambos miembros. Hay dos manos por combinación de cámara, amplitud y banda de duración.

| Luz añadida | Índice con cruce | Índice sin cruce |
|---|---:|---:|
| Ninguna | 0 | 1 |
| Brillo | 2 | 3 |
| Cambio cromático | 4 | 5 |

La señal latente de cada columna permanece idéntica en las tres filas. El mismo pulso se aplica antes de la cámara en los dos miembros de cada fila. Su color registrado puede diferir entre columnas por la señal subyacente y el procesamiento de imagen. Se verifican los prefijos decodificados hasta la bifurcación entre cruce y detención y hasta la aparición del pulso respecto de la versión sin luz añadida. El T90 de cada positivo permanece fijo.

Se genera después del banco principal con `python -Bu desafio82.py`. Para repetir únicamente la verificación se usa `python -B desafio82.py --verificar`. La salida independiente es `build/r82/desafio.json` y la auditoría se guarda en [Desafio.json](Desafio.json). Los resultados se agrupan por mano y se reportan aparte para evitar contar tres veces los mismos eventos.

La auditoría del desafío confirmó los 72 prefijos de cruce frente a detención y los 96 de versión alterada frente a original. Todos divergieron después. En los 96 pulsos, el verde varió en la dirección prevista. La mediana de ΔG con brillo fue +16,94 en cruces y +16,02 en detenciones. Con modulación cromática fue −5,25 y −4,73, respectivamente. Los 2.244 MP4 de ambos bancos también se contrastaron por semilla, clave y SHA-256 con los 320 MP4 de la prueba pareada de 81, sin coincidencias.
