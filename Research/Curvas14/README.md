# Capilar 2.1.14 · Curvas de recuperación y luz

**El T90 que muestra la app sigue siendo el cruce observado desde la retirada.** La nueva revisión aporta una explicación en «Ver T90 y motores». Las dos propuestas de cifra adicional se conservan como resultados experimentales. El [plan previo](Plan.md) exigía al menos diez aciertos adicionales en dos series, sin errores nuevos, pérdida de aciertos ni deterioro del error medio. No se cumplió el tamaño mínimo. La comprobación de luz tampoco justifica retirar cifras automáticamente.

## De qué sirve la revisión

Cuando la identidad del pulpejo, la meseta, los sectores y el control cumplen las condiciones previas y solo hay desacuerdo entre el cruce y el ajuste libre, se comparan modelos con una o dos componentes y modelos de potencia. El informe muestra la familia que mejor predice bloques omitidos y el error al ocultar el último cuarto de la traza. Ambos errores son porcentajes de amplitud de color. El ajuste del color por sí solo no cuantifica el error en segundos ni identifica una ley fisiológica. Se conserva la incertidumbre del cruce.

Si el verde cruza temprano, otro contraste coincide y varía el control vecino, el panel permite comparar «Ver verde» y «Ver cruce». Este aviso es exploratorio. También se destaca el estado preexistente de control variable si hay cifra, incluso sin esta combinación de señales. Presentar el aviso es una decisión de interfaz posterior al análisis. No cambia el resultado ni el umbral óptico.

## Escenas nuevas y decisiones

Se compararon los mismos videos con 2.1.13 y el motor de 2.1.14. Por archivo se exigió igualdad de todos los campos anteriores, incluidos trayectoria, retirada, cruce interno, banda y motivos de abstención. Se reservó cada semilla para una sola escena. Las columnas con flechas describen el efecto hipotético de aceptar las propuestas y retirar las cifras con aviso de luz. La app distribuida conserva el lado izquierdo.

| Serie | Completas | Cifras | En margen | Fuera | Solo intervalo | Rechazo | EAM visible en s | FP / controles |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Prueba](resultados/prueba.json) | 480 | 23 → 24 | 21 → 22 | 2 → 2 | 178 → 177 | 279 | 0,1471 → 0,1427 | 3/240 |
| [Réplica](resultados/replica.json) | 480 | 22 → 23 | 21 → 22 | 1 → 1 | 170 → 169 | 288 | 0,1502 → 0,1457 | 0/240 |
| [Cierre](resultados/cierre.json) | 480 | 21 → 21 | 17 → 17 | 4 → 4 | 187 → 187 | 272 | 0,2192 → 0,2192 | 1/240 |
| [Total](resultados/nuevas.json) | 1.440 | 66 → 68 | 59 → 61 | 7 → 7 | 535 → 533 | 839 | 0,1711 → 0,1673 | 4/720 |

El margen es el mayor entre 0,15 s y 5 % del T90 de referencia. La referencia resta la fracción de fotograma hasta la primera retirada observable al T90 programado. Se exige cumplir el margen con la cifra interna y la visible. El error absoluto medio (EAM) incluye solo las cifras mostradas a centésimas. La diferencia hipotética de EAM procede de añadir dos casos. Las cifras originales conservan su valor. Hubo 601 lecturas entre las 1.440 completas. La cobertura puntual se mantiene en 4,58 % y pasaría a 4,72 % con la regla experimental.

Los cuatro falsos positivos (FP) fueron intervalos en controles con destello. Ninguno pasó a cifra. Ninguno de los 240 cortes previos al T90 dio cifra. No se añadieron FP ni se resolvieron los anteriores. De 73 comparaciones de curva, 42 no mostraron ventaja suficiente, 14 quedaron limitadas por el control óptico y 15 por el tiempo, la oclusión o la referencia final. Las dos restantes fueron las propuestas de alta. El aviso experimental de luz se pudo evaluar con datos locales en 95 recuperaciones, incluidas las 66 cifras, y no se activó. Ningún control ni corte llegó a ese análisis local. Estos datos no demuestran sensibilidad ni especificidad del aviso.

### Dónde sigue fallando

| Escenas nuevas | Completas | Lecturas | Cifras actuales | En margen | Altas propuestas en margen |
|---|---:|---:|---:|---:|---:|
| Exponencial simple | 480 | 247 | 63 | 57 | 0 |
| Potencia | 480 | 190 | 2 | 2 | 2 |
| Dos componentes | 480 | 164 | 1 | 0 | 0 |

Cada tramo de un segundo tiene 144 recuperaciones, con el primero entre 0,5 y menos de 1 s. Entre 3 y menos de 4 s se obtuvieron seis cifras, entre 4 y menos de 5 s cuatro y entre 5 y menos de 6 s seis. Las dos altas adicionales fueron sin guante y con luz fija. Una tenía tres dedos. No hubo mejora en las 720 recuperaciones con guante. Las 64 escenas base que motivaron el cambio se analizaron aparte. En los [768 videos pareados de 3 a 6 s](resultados/pareadas.json) se pasaría de 16 a 17 cifras, de 12 a 15 en margen y de cuatro a dos fuera. Es desarrollo con observaciones relacionadas, donde ya se conocían errores. Los [512 videos de duración](resultados/duracion.json) y [512 adicionales](resultados/formas.json) incluyen esas mismas 768 observaciones.

Las siete cifras fuera del margen en las series nuevas sobrestimaron el tiempo. Cuatro tenían T90 programado superior a 8 s. En la escena 0209 de cierre, el cruce de 4,39 s sobrestimó una referencia de 2,78 s. Había cambio en la piel vecina y faltaba reposo visible. El verde cruzó a 4,29 s y el nuevo aviso específico de retraso no detectó el error. La interfaz destaca la advertencia de control variable que sí existía.

## Comprobaciones de los casos críticos

- En las dos propuestas, 0238 de prueba y 0306 de réplica, el cruce quedó a unos 0,04 s de la referencia. Al multiplicar los tiempos de cuadro por 0,7 y 1,3, manteniendo los cuadros, las cuatro propuestas siguieron en margen. El cambio de cruce frente al escalado ideal fue inferior a 4 ms. Esto mide consistencia del cálculo. La toma con escala doble cayó a 12,5 cuadros/s y se rechazó por cadencia. Los cortes tempranos y las copias CRF 26 no generaron altas. Las dos recomprensiones desplazaron el cruce interno de las lecturas sin cifra en 1,36 y 0,38 s. Véanse [prueba](resultados/perturbacion-prueba.json) y [réplica](resultados/perturbacion-replica.json).
- Se reprodujeron byte por byte los siete errores antes de cambiar solo el parámetro de compresión inicial. Con CRF 1, tres quedaron en margen, uno siguió fuera y tres perdieron la cifra. Es una exploración sobre errores seleccionados. Véanse [prueba](resultados/compresion-prueba.json), [réplica](resultados/compresion-replica.json) y [cierre](resultados/compresion-cierre.json).
- La escena lenta 0380 mantuvo un error de más de 0,60 s en el final al acelerar la retirada. En una variante el inicio coincidió exactamente con la referencia. Al ralentizar la retirada se pasó a intervalo o rechazo. Se necesita estudiar el final del cambio de color de manera independiente. Véase la [serie de retirada](resultados/retirada-0380.json).

## Exportación

El CSV técnico conserva las 122 primeras columnas. Las nuevas columnas quedan vacías cuando el análisis correspondiente no está disponible. El intervalo principal es el del cruce observado. No hay banda calibrada del modelo auxiliar.

| Columna | Contenido |
|---|---|
| 123 · curva_familia | Mejor familia por predicción en bloques |
| 124 · curva_revision | Estado experimental, sin sustituir la presentación principal |
| 125 · t90_curva_experimental_s | T90 de esa curva en segundos |
| 126 · curva_rms_bloques | Raíz del error cuadrático medio de los bloques, como fracción de amplitud |
| 127 · curva_rms_exponencial | Error equivalente del modelo exponencial |
| 128 · curva_rms_final | Error al predecir el último cuarto |
| 129 · curvas_competitivas | Número de modelos con error cercano al mínimo |
| 130 · alerta_luz_tardia | 1 si hay aviso, 0 si se comprobó sin aviso |

## Reproducción

Se necesita un clon con historial, macOS 14 o posterior, Swift, FFmpeg con libx264 y ffprobe, Python 3.12 con NumPy y OpenCV. El comando usa una carpeta nueva. La primera ejecución puede tardar porque codifica y analiza miles de archivos.

```sh
PYTHON=python3 THREADS=6 bash Research/Curvas14/reproducir.sh ../curvas14-laboratorio
bash signal-test.sh
```

La comparación usa los motores congelados en 64ae69a y b5c0447. Los informes incluyen huellas de los manifiestos y resultados. Las familias matemáticas y las condiciones de iluminación proceden del mismo simulador en todas las series. Estas pruebas no acreditan exactitud clínica, comparación con humanos ni funcionamiento en cámaras reales. Se excluyeron las grabaciones privadas y la reserva 2.1.5.
