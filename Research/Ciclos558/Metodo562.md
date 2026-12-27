# Método y reproducción de Capilar 558–562

[Resultados](README.md) · [Visor](Capilar562.html) · [Plan inicial](Plan.md) · [Ampliación de desarrollo](Ampliacion561.md) · [Comprobación a los 10 s](Confirmacion562.md)

## Qué se intenta medir

El simulador programa la retirada y trece evoluciones locales dentro de la huella de compresión. La referencia es el primer cuadro en que su media ponderada alcanza el 90 %. El reloj del lector empieza en el primer movimiento de retirada que identifica en las imágenes. Las discrepancias de inicio afectan al resultado. La escala de recuperación se define sobre el proceso simulado. Un 90 % de esa escala y un cambio del 90 % en los píxeles son cantidades diferentes.

El último color observado puede deberse a varias causas. Por eso una detención, incluso muy próxima al umbral, sigue siendo un control. La ausencia de cifra indica evidencia insuficiente. El programa no clasifica la gravedad del paciente ni da una prolongación por defecto.

## Qué ve el lector

| Ciclo | Método | Qué puede fallar |
|---|---|---|
| 558 | Conservar la localización de la retirada, fijar una huella inicial de 169 posiciones y seguir nueve sectores. Elegir a 0,60 s parches alejados del centro, agrupados en dos mitades sin solapamiento. | El segundo dedo, una superficie coloreada o el propio encuadre pueden dejar un lado sin superficie neutra. |
| 559 | Medir cambios de logaritmos de los canales BGR. Comparar falange, escena y una transferencia robusta de color entrenada en controles sin blanqueamiento. | Que cambie el fondo no implica que cambie igual la luz sobre el tejido. Una sombra local puede no tocar el fondo. |
| 560 | Primera tanda de 16 redes. Comparar cuatro condiciones con cuatro inicializaciones cada una. Entrenar con cambios de escala temporal y, en dos condiciones, cambios de ganancia y deriva contrafactual. | La regresión supervisada solo tras el cruce aprende más ejemplos de duraciones cortas. |
| 561 | Segunda tanda de 16 redes. Aprender la duración que se esperaría si prosiguiera la curva, además de la evidencia de que ya cruzó y de que se detuvo. Añadir cambios por punto a intervalos de 0,2, 0,6 y 1,2 s y un clasificador de avance local con pares. | Un pronóstico razonable puede acompañar una detención. El tiempo que predice el modelo para un control nunca sirve como verdad de referencia. |
| 562 | Separar la predicción de tiempo del filtro de evidencia, congelar las reglas y guardar todas las predicciones por corte antes de revelar las referencias. | Es posible mejorar el reloj interno sin mejorar las cifras utilizables. Hay que medir ambas cosas. |

El análisis usa archivos verticales de 30 fps recortados durante la compresión. La detección inicial revisa aproximadamente 2,12 s desde el principio del archivo. El análisis de los relojes usa 39 instantes de 0,4 a 8 s desde la retirada estimada. En el banco, cada corte deja disponibles solamente las muestras de esa duración física desde la retirada programada, con un tope adicional de 8 s en el reloj estimado. El factor temporal programado no es una entrada del modelo. Los tres cortes son análisis retrospectivos separados. Las pruebas de prefijos se refieren a las imágenes decodificadas y a sus matrices, sin demostrar independencia de la predicción entre cuadros de un codificador de video.

### Cómo se comprueba la referencia óptica

Se evalúan 252 celdas de 9 × 9 píxeles en la imagen de 108 × 192. Se promedian los 25 píxeles centrales, se exige una distancia al centro mayor que el máximo entre 37 píxeles y 2,65 radios, y se excluyen colores incompatibles, intensidades extremas y cambios inestables. Cada mitad del encuadre tiene su propia estimación robusta. Cuando falta una mitad o las dos discrepan, el peso exterior se anula. La medición de fondo tiene separación geométrica del pulpejo. La reconstrucción neuronal combina señales y no puede considerarse un segundo sensor físico.

La auditoría usa dos comprobaciones independientes del código de decisión. El atlas sintético permite contar qué parches tocaron el tejido o un vecino. En las parejas alineadas se compara la deriva inferida con la señal de la toma homóloga sin blanqueamiento. Se exige una separación de centros inferior a cinco píxeles, y de retiradas inferior a 0,13 s. Se compara en instantes comunes con soporte desde 1 s, promediando primero por archivo. Las unidades de color son 22 × Δ log(R/G) respecto de 0,60 s. El gemelo nulo incluye cambios de exposición, desplazamiento, codificación y diferencias de seguimiento. Constituye una aproximación al color contrafactual.

Al ejecutar la auditoría después de fijar las predicciones, la primera versión de `control562.py` falló al seleccionar los instantes válidos de los gemelos. La corrección en `auditoria562.py` indexa cada fila con su propio vector de tiempos. Se comprobó la reproducción de los errores por panel en `condicional562.py`. No cambió ningún tiempo ni criterio de decisión. El filtro geométrico más estricto de `externa562.py` y la regla de sustitución de [ReglaOptica562.md](ReglaOptica562.md) se probaron después como diagnósticos separados.

## Manos y separación del examen

| Uso | Manos | Archivos |
|---|---:|---:|
| Primera tanda de entrenamiento | 232 | 2.088 |
| Elección de época inicial | 48 | 432 |
| Ajuste de los relojes y del filtro | 152 | 1.368 |
| Segunda tanda de entrenamiento | 320 | 2.880 |
| Elección de época adicional | 64 | 576 |
| Margen de seguridad adicional | 64 | 576 |
| Examen principal, réplica y detención gradual | 104 | 936 |
| **Total** | **984** | **8.856** |

Las 984 semillas son distintas. Se generaron en esta ronda 592 manos y las otras 392 proceden del laboratorio existente. Hay tres evoluciones por mano y tres versiones de cada una, RGB sin pérdida, CRF 18 y CRF 28. Los códecs no constituyen sujetos independientes. Las tomas con recuperación se distribuyen en ocho bandas entre 3 y 8,5 s en el examen. Los controles de las dos primeras series se detienen en 89 o 89,5 %. En la tercera se acercan progresivamente a un límite de 82 a 89,9 %. La cámara, el cambio de luz, el vecino y la mano se mantienen emparejados. Ninguna de estas frecuencias pretende describir una población clínica. No se utilizó la reserva 2.1.5.

Se separaron por mano el entrenamiento, la selección de época, el ajuste y el examen. El detector de avance se entrenó con 1.461 observaciones emparejadas a distintos cortes entre 5 y 8 s en las 320 manos adicionales. El ajuste de la duración y el voto de confianza usaron 76 manos de desarrollo. La lógica de combinación se exploró en el bloque de 152. El margen final se fijó con los dos bloques de 76 y el lote de 64, que por tanto tampoco es un conjunto de prueba.

### Réplica adicional

Se agregaron dos series de 48 manos cada una, 864 archivos de semillas nuevas. En total se ensayaron 1.080 manos simuladas de las que 200 corresponden a evaluación. Las tres codificaciones y las tres evoluciones de cada mano permanecen juntas. [562R](Replica562.md) recupera los resultados parciales de 6, 7 y 8 s para estimar tiempo y confirmar avance local. Su única decisión se produce a los 8 s. Se reutilizó desarrollo para aprender esta combinación y el panel de margen para evitar errores. La prueba principal de 104 manos motivó la modificación. No se suman sus resultados a los de 562R.

## Decisión y evaluación

El reloj combina el tiempo de la red inicial, el pronóstico de continuación, un ajuste de perfiles con hipótesis de detención y una corrección robusta. Cuando la red inicial y el lector 556 coinciden en una recuperación rápida, aumenta el peso de sus tiempos. Las estimaciones de tiempo se conservan incluso si el lector se abstiene. La columna `estimate` contiene esa estimación forzada. La columna `pred` contiene exclusivamente las cifras emitidas.

El filtro exige identidad y soporte espacial, señal de blanqueamiento, evidencia de cruce, baja evidencia de detención y acuerdo de las redes. Los índices son puntuaciones internas. Para cada uno de dos rangos de tiempo **estimado**, separados en 5,5 s, el umbral es el mayor entre 0,70 y el máximo índice peligroso del desarrollo más 0,015. El peligro incluye control, cruce pendiente, anatomía incompatible o error temporal de al menos 0,5 s. Los rangos y márgenes son decisiones experimentales, sin interpretación clínica. El margen solo protege frente a los errores observados en desarrollo.

- Un acierto requiere cruce visible, diferencia absoluta estrictamente menor de 0,5 s y geometría compatible. Se auditan tanto el centro y 25 puntos como el centro y los puntos activos de la huella. Se exige que el centro caiga dentro de la huella y al menos el 80 % de las posiciones esté en el dedo objetivo en al menos el 80 % de los instantes auditables.
- Las detenciones y las maniobras sin blanqueamiento son controles. Una cifra en una recuperación que aún no cruzó es una anticipación. Se cuentan archivos nuevos frente a 556 y también las pérdidas.
- El error forzado se calcula en todos los cruces visibles, incluidos los rechazados y los de geometría equivocada. El error de las cifras emitidas usa el denominador explícito de cifras con cruce. Un conjunto vacío carece de error medio.
- Los intervalos de cambio dentro del simulador usan 5.000 remuestreos por mano con comparación pareada. No garantizan tasas en pacientes. La comparación de siete segundos recibe información privilegiada sobre el intervalo verdadero. Solo sirve para detectar si los tiempos se agrupan cerca del centro del intervalo.
- En el experimento de iluminación se alteran las medias BGR ya extraídas en los 312 controles nulos. Se modifica la ganancia común, la ganancia local y el doble de esta última, o se elimina el fondo. La geometría se mantiene fija. Estos escenarios reutilizan controles y no son videos independientes.

## Reproducción

En el Mac se probaron Python 3.12.16, NumPy 2.5.5, OpenCV 5.1.0, PyTorch 2.15.0, SciPy 1.18.1 y scikit-learn 1.10.0. Para reproducir el examen guardado sin facturar GPU, descomprimir el paquete y situarse en `Research/Ciclos558`. Con las dependencias disponibles, ejecutar

```bash
export PYTHONPATH="../Ciclos552:../Ciclos546:../Huella545:../Ciclos540:../Ciclos528:../Ciclos534"
python3 -B repetir562.py
python3 -B compararR562.py tabla
python3 -B informar562.py
python3 -B exportar562.py
python3 -B lector562.py /ruta/al/video.mp4 --corte 8
```

El primer comando de Python verifica los sellos, recalcula una mano con los pesos y las matrices, comprueba la independencia del orden del lote y regenera las tablas a partir de los resultados individuales. Los tres comandos siguientes reconstruyen las tablas de la réplica, el análisis de permutación y el CSV unificado. Para la inferencia en un archivo externo, el último comando emplea el lector 562 original. Las pruebas de píxeles, geometría, réplicas de la iluminación y reconstrucción del visor requieren los bancos completos. La regeneración de todas las imágenes requiere el repositorio completo, los bancos históricos y el entorno de renderizado. El paquete no contiene videos personales, credenciales, configuración privada de nube ni decenas de gigabytes de simulaciones intermedias. El lector es una herramienta de laboratorio y no reemplaza la aplicación de iPhone.

En las dos tandas se usaron cuatro NVIDIA L4 concurrentes por tanda, dos en cada una de las regiones us-east4 y us-central1. Cada tarea tuvo 4 CPU, 16 GiB, 900 s de límite y cero reintentos. Los [resultados iniciales](nube/Nube.json) y [del refuerzo](onda/nube/Nube.json) incluyen las huellas de los programas, matrices y contenedor, además de los tiempos y pasos reales. Solo se subieron código y matrices de desarrollo sintéticas. Los archivos de restauración en ambas carpetas comparan los servicios y permisos antes y después.

### Diferencias entre imágenes del mismo par

`bifurcacion562.py` compara los cuadros decodificados de 600 pares de llegada y detención. En `Pares562.json` las tres columnas por semilla indican el primer cuadro distinto en RGB, CRF 18 y CRF 28, medido desde la retirada a 30 cuadros por segundo. El valor 301 indica que no se observó diferencia hasta los 10 s. El análisis de 6 y 7 s solo incluye el primer examen. El de 8 s añade las dos series posteriores, siempre con el lector 562 congelado. `separacion562.py` contrasta las puntuaciones por separado en las 100 manos con T90 lento visible. Se considera empate una diferencia absoluta de hasta 0,00001. El análisis de orden cruzado compara cada llegada con las detenciones de otras 99 manos. Esas 9.900 comparaciones por códec comparten casos.

### Reproducción de las simulaciones de desarrollo

Se retiraron del directorio temporal los MP4 regenerables de los lotes de desarrollo b0–b6 tras cotejar los 4.032 archivos con sus huellas SHA-256. Se conservaron los metadatos, las matrices, los controles y los videos del examen. En el repositorio completo con los bancos locales se puede regenerar una mano mediante `PANEL=b0 bash regenerar562.sh 31105001`. Al omitir el número se restituye el lote indicado. El script verifica las huellas antes de instalar los archivos. Se reprodujeron los 18 MP4 de las semillas 31105001 y 31105004 y se comprobó su identidad con los originales.
