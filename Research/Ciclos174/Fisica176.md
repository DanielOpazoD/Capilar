# Capilar 175–176 · Reconstruir y contrastar posibles recuperaciones

El [filtro](fisica176.py) mantiene 1.387 trayectorias candidatas de déficit de color. Al llegar cada nueva observación, contrasta la señal prevista con la señal del pulpejo y actualiza el peso de cada trayectoria. Así, una recuperación y una detención que tienen el mismo comienzo siguen siendo plausibles hasta que se distinguen. Que una trayectoria sea probable en ese banco de candidatos no garantiza que corresponda al fenómeno real.

## 175 · Inferencia secuencial

La entrada de `infer(x)` contiene 38 ventanas por perfil con 244 descriptores del ciclo 168. Solo se utilizan las últimas 66 variables. La salida `float32` contiene una distribución de 39 clases para cada ventana. Los primeros 38 intervalos se cierran a los 0,50, 0,75, …, 9,75 s desde la retirada estimada. La clase 39 reúne las trayectorias que carecen de cruce en el horizonte, incluyendo actividad tardía, detención y ausencia de blanqueamiento. No permite por sí sola distinguir una duración prolongada de una toma inadecuada.

Se conservan todas las partículas en una cuadratura fija, sin poda ni remuestreo. Para cada candidata se modela una deriva óptica latente en unidades de déficit. En cada ventana la deriva previa se multiplica por 0,88 y se añade una varianza de proceso de (0,008 + 0,24 s)², donde s es la escala aprendida de la observación. La varianza de observación es 0,011² + (1,12 s)². Los valores son hipótesis de trabajo. La deriva residual también puede absorber errores de la señal o del modelo.

El pronóstico de cada partícula combina su déficit y su deriva. Se calcula la innovación e frente a la observación y su varianza predictiva V. Se agrega −1,25 log(1 + e²/(4V)) al logaritmo del peso. Es una verosimilitud de Student con cuatro grados de libertad y potencia 0,5 para reducir el efecto de observaciones correlacionadas. La escala es común entre partículas. La deriva se corrige con una actualización de Kalman gaussiana. La combinación de ambas reglas constituye un filtro bayesiano aproximado. La distribución resultante requiere validación y calibración en poblaciones independientes.

Los valores iniciales asignan un 30 % de masa a recuperación simple sin rebote, un 12 % a recuperación con rebote, un 26 % a detención brusca, un 14 % a detención suave, un 9 % al cruce posterior al horizonte y un 9 % a ausencia de señal. Las primeras cuatro familias comparten la misma rejilla de tiempos. Los candidatos anteriores a 1,16 s reciben un multiplicador de 0,03 antes de normalizar. Son supuestos del experimento sintético que deben revisarse al cambiar la población.

## 176 · Reconstrucción inversa

Se aproxima el simulador en el espacio del déficit agregado. Se promedian trece curvas locales con demoras escalonadas y masas simétricas fijas. Las formas de recuperación de `Secuencias61/banco61.py` incluyen exponencial generalizada, pausa y decaimiento doble. Para cada tiempo candidato se encuentra por bisección la escala que sitúa el déficit agregado en 0,10. Las intervenciones de `Espectro72/banco72.py` generan gemelos con detención en 0,106, transición suave hasta 0,155 o rebote transitorio tras el cruce. También hay hipótesis sin señal y con cruce posterior a la observación.

En la dirección inversa, tres redes de observación estiman el déficit y su escala a partir de la señal óptica de la primera ventana y de la actual. Usan zonas centrales y periféricas del pulpejo, dispersión, diferencias de canales y dos referencias espaciales. Se [ajustaron en CPU](ajustar_optica176.py) con 6.968 perfiles de entrenamiento sintéticos de banco170, exclusivamente con las etiquetas de déficit, sin proporcionarles el reloj ni la fecha del T90. Cada red usó 5.200 pasos de 384 ventanas con reemplazo. La dispersión entre las tres se combina con las escalas predichas. La comparación de trayectorias usa ese resumen óptico y no reconstruye píxeles, geometría individual ni iluminación física en unidades absolutas.

`filter_batch(mean, scale, diagnostics=True)` devuelve además, para cada prefijo, cuatro series con la media posterior del déficit, la deriva residual estimada, el número efectivo de partículas y la masa de detención brusca o suave. La causalidad se comprobó a partir de los descriptores ya extraídos. La prueba no certifica que la extracción original del video pueda ejecutarse en tiempo real.

## Diagnóstico de desarrollo

El [diagnóstico reproducible](diagnostico176.py) conserva los [resultados](Optica176.json) de las 480 tomas de verificación del banco 170, con 192 cruces. Estas tomas pertenecen a la misma familia de simulación y se usaron antes en el desarrollo de otros motores. No son el examen independiente de esta serie.

| Evidencia | Brier del cruce al horizonte | Error cuadrático medio de la distribución acumulada |
|---|---:|---:|
| Prior sin imágenes | 0,2404 | 0,1515 |
| Observación hasta 2 s | 0,2116 | 0,1156 |
| Observación hasta 6 s | 0,1715 | 0,0801 |
| Observación hasta 8 s | 0,1526 | 0,0743 |
| Hasta 9,75 s, sin deriva latente | 0,1859 | 0,1064 |
| Hasta 9,75 s, con deriva latente | 0,1438 | 0,0756 |

Ambas columnas favorecen valores bajos. La segunda es la puntuación de probabilidad ordenada dividida por 38. La mejora de la primera columna entre los 8 y los 9,75 s coincidió con un pequeño deterioro en la segunda. En las 2.768 ventanas con déficit verdadero entre 0,07 y 0,13, el error absoluto del déficit pasó de 4,67 puntos porcentuales en el estimador óptico a 3,12 tras la reconstrucción. Las ventanas de cada toma están correlacionadas. La mediana final fue de 39,2 partículas efectivas, con un percentil 10 de solo 1,18. La concentración en pocas trayectorias puede producir exceso de confianza si la realidad cae fuera de la rejilla.

## Réplica

Desde Research/Ciclos174, con NumPy y los [pesos ópticos](optica176.npz), ejecutar las pruebas sin GPU. El diagnóstico necesita el banco histórico y el ajuste opcional necesita también PyTorch. La réplica del ajuste exige una ruta de salida que aún no exista.

```sh
python -B pruebas176.py
python -B diagnostico176.py ../../build/ciclos168/170/banco170.npz
python -B ajustar_optica176.py ../../build/ciclos168/170/banco170.npz --output ../../build/ciclos174/replica176.npz
```

Las [cinco pruebas](pruebas176.py) comprueban normalización, independencia entre tomas, rechazo de entradas inválidas, tiempos y detenciones simulados, gemelos de prefijo común y la invariancia de los 37 prefijos al modificar observaciones posteriores. Los resultados no constituyen validación clínica.

En el entorno local, una segunda ejecución completa del ajuste en CPU reprodujo byte por byte los pesos ópticos incluidos. Su huella SHA-256 está en Optica176.json.
