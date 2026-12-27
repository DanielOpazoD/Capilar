# Capilar 2.1.8 · Cuándo el color del vídeo distorsiona el T90

14 de diciembre de 2026 · Investigación de ingeniería · macOS

**Decisión.** Mantener el cruce visible al 90 % desde el primer movimiento de retirada como referencia de investigación. Conservar el ajuste libre y el de meseta fija para comparar. La app presenta primero el estado de la señal. El botón **Ver T90 y motores** abre el cálculo experimental. El método carece de validación clínica. No hay evidencia de que supere a un observador humano.

**El cambio más importante fue conservar más detalle al generar el vídeo.** En la réplica emparejada, la cobertura pasó del 19,0 % al 33,0 % con el mismo algoritmo. El cambio de algoritmo por sí solo pasó del 19,4 % al 19,1 % con la codificación habitual. El efecto de la codificación se ha observado en un simulador de baja resolución y requiere una prueba con cámaras reales.

## Qué se probó

El [plan](Plan.md) se registró antes de abrir los resultados de prueba. La referencia fue 2.1.7, commit `ebdfd77`. El motor se congeló en `16206dd`. Después se modificaron la presentación y el etiquetado de la exportación. La reserva 2.1.5 no intervino en el ajuste. Los resultados se obtuvieron con las mismas marcas de tiempo, región y cruce en todas las lecturas compartidas. El simulador entrega al motor archivos con identificadores numéricos. Las etiquetas se unen después de las predicciones.

- Se usaron los lotes de 2.1.6 y 2.1.7 y 410 vídeos adicionales para desarrollar el control. Los nuevos vídeos de desarrollo se volvieron a generar con más detalle.
- La prueba aparte contiene 800 maniobras completas, 160 recortes deliberados y 600 controles. Las mismas 80 escenas cubren las diez duraciones con el mismo aspecto, fps y duración posterior. Las 800 maniobras no son 800 escenas independientes. Se repitió una parte prefijada de 780 vídeos con la segunda codificación.
- Las señales del laboratorio son otro experimento. Sus resultados no miden anatomía, seguimiento ni detección de retirada. Se usaron 3.000 en desarrollo y 7.200 en prueba.
- Todas las referencias se corrigen por la demora desde la retirada simulada hasta el primer cuadro observable. El origen sigue siendo óptico. La presión física y su cese no se observan directamente.

## Antes y después en la prueba independiente

| Resultado | 2.1.7 | 2.1.8 |
|---|---:|---:|
| Lectura en maniobra completa | 155/800 | 153/800 |
| Solo intervalo | 141 | 144 |
| Cifra puntual | 14 | 9 |
| Cifras fuera del margen | 11/14 | 7/9 |
| Intervalo contiene la referencia | 113/155 | 112/153 |
| Error absoluto medio del cruce interno | 1,612 s | 1,610 s |
| Elección de motor de contraste | 79 | 43 |
| Lecturas en recortes deliberados | 40/160 | 40/160 |
| Cifras puntuales en recortes | 0/160 | 0/160 |
| Falsos positivos en controles, incluidos intervalos | 1/600 | 1/600 |

El margen es el mayor entre 0,15 s y 5 % del T90 de referencia. La variación del error medio refleja los dos casos excluidos. En los casos comunes el cruce es idéntico. El único falso positivo fue un intervalo en un destello con varios dedos. El límite superior binomial unilateral al 95 % para 1/600 es aproximadamente 0,79 %. Se conservaron como controles 100 asimetrías extremas del simulador y se separaron de los otros 500. Un patrón desigual observado en una persona podría tener otras causas.

| T90 de referencia | Total | Lecturas antes | Ahora | Sin lectura | Sesgo actual | Error absoluto medio |
|---|---:|---:|---:|---:|---:|---:|
| <1 s | 160 | 6 | 6 | 154 | +0,83 s | 0,83 s |
| 1 a <2 s | 160 | 22 | 21 | 139 | +1,34 s | 1,34 s |
| 2 a <3 s | 160 | 32 | 32 | 128 | +1,88 s | 1,88 s |
| 3 a <5 s | 160 | 43 | 42 | 118 | +1,41 s | 1,45 s |
| ≥5 s | 160 | 52 | 52 | 108 | +1,39 s | 1,77 s |

Las primeras causas de rechazo fueron el cambio simultáneo de los tres canales (115), la falta de recuperación sostenida o un final inestable (109), sombras o destellos (92) y discrepancias entre cuadrantes (84). Hubo 97/500 lecturas con guante y 56/300 sin él. La mezcla de escenas no permite atribuir la diferencia al guante. Las tablas incluyen [límites descriptivos de acuerdo](resultados/tramos.csv), [motivos por tramo](resultados/motivos.csv), [contextos](resultados/contextos.csv), [riesgo y cobertura de los motores](resultados/riesgo.csv) y [controles](resultados/controles.csv).

**Cortes técnicos.** Con la regla que exige que todo el intervalo quede a un lado de 3 s, se clasificaron 110/800. De los 320 tiempos de al menos 3 s, 74 se clasificaron por encima o en el corte, ninguno por debajo y 246 quedaron indeterminados. De los otros 480, se clasificaron 17 correctamente y 19 por encima por error. Quedaron 444 indeterminados. Entre los clasificados la sensibilidad fue del 100 % y la especificidad del 47,2 %. A 2 s se clasificaron 129/800, con sensibilidad del 100 % y especificidad del 46,7 % entre los clasificados. La abstención es grande. Estos porcentajes describen un ejemplo simulado y no acreditan capacidad diagnóstica. Los [denominadores completos](resultados/cortes.csv) distinguen cruce interno, intervalo y cifra puntual.

## Réplica de la prueba de codificación

Se renderizó cada escena dos veces desde las imágenes originales a 162 × 288 píxeles. Se comparó x264 con CRF de 17 a 28 y distancia predeterminada entre cuadros clave frente a CRF 12 y una distancia máxima de aproximadamente medio segundo. Cambiaron ambos parámetros. Se mantuvieron simulación, cámara virtual, momento de retirada y análisis 2.1.8. La prueba no demuestra que recomprimir un vídeo ya degradado recupere información ni identifica qué parámetro contribuyó más.

| Resultado de los 400 vídeos completos emparejados | Habitual | Mayor detalle |
|---|---:|---:|
| Con lectura | 76 | 132 |
| Cruce interno dentro del margen, sobre los 400 | 4 | 45 |
| Cifras puntuales fuera del margen | 3/3 | 2/18 |
| Intervalo contiene la referencia | 56/76 | 126/132 |
| Error absoluto medio en todas las lecturas disponibles | 1,553 s | 0,505 s |
| Error absoluto medio en los mismos 58 pares | 1,479 s | 0,424 s |
| Falsos positivos en los 300 controles pareados | 1 | 0 |

De 40 escenas independientes, solo 17 aportaron los 58 pares. El cambio medio de error absoluto con el mismo peso por escena fue −0,866 s. Los percentiles 2,5 y 97,5 de 10.000 remuestreos de escenas fueron −1,539 y −0,339 s. Las 74 lecturas ganadas tuvieron error medio de 0,568 s. Las 18 perdidas tenían error medio de 1,792 s con la codificación habitual. Se perdieron 12 por vetos de color o reflejos, 5 por desacuerdo espacial y una por oclusión. La diferencia de un control no demuestra mayor especificidad. Ninguno de los 80 recortes pareados recibió cifra puntual. Ver [pares por tramo](resultados/codificacion.csv) y [motivos de cambios](resultados/cambios.csv).

## Qué aporta cada comprobación

- **Geometría.** Normalizar cada cuadrante por su pico puede disimular una gran asimetría. Se contrasta la amplitud en una escala común a lo largo del tramo hasta el cruce y en cuatro discos desplazados. Si la diferencia es marcada y sostenida y también cambia el ritmo, el programa se abstiene. Si solo hay desigualdad moderada, la marca y conserva el intervalo. El control se aplica al candidato único después de los vetos. No elige otro dedo.
- **Resolución temporal.** Se mide cuánto tiempo se repite simultáneamente el color de las cuatro zonas en la segunda mitad del trayecto al cruce. En la prueba de 153 lecturas, las 75 marcadas tuvieron error medio de 2,42 s, frente a 0,83 s en las otras 78. Los valores repetidos pueden deberse a múltiples causas. Con esta señal de alerta se conserva solo el intervalo.
- **Duración y luz.** Se ajusta la señal al 55 %, 77,5 % y 100 % del tramo visible. Cuando el ajuste aumenta de manera sostenida y los residuos lo respaldan en cuatro sectores, se avisa y se retira el contraste automático. Una variación excesiva de la piel vecina impide comprobarlo. El reposo inicial solo permite verificar el nivel final. La cámara no mide perfusión directamente.

En la [prueba de señal](resultados/senales.csv), aparecieron 13 avisos entre 2.290 cruces simples (0,57 %, límite superior unilateral del 95 % de 0,90 %). Solo 1.033 permitían comparar ventanas y la tasa entre ellos fue del 1,26 %. La regla detectó 324/764 subestimaciones de al menos 0,30 s en curvas de dos fases con luz fija y 18/670 con deriva. Sin aviso todavía puede haber error. Los análisis de sensibilidad con tres zonas y variaciones de los umbrales son auxiliares.

**Diagnóstico exploratorio posterior.** Se reconstruyó la curva continua que generó cada vídeo y se conservaron el inicio detectado, el nivel simulado en el pico visible y la mediana de la cola. En las 153 lecturas completas, el sesgo de +1,470 s se descompone en −0,013 s de reloj, +0,270 s del pico oculto, −0,079 s de la referencia final y +1,292 s restantes. El último término mezcla la obtención de color, codificación, seguimiento, muestreo y filtros. No puede atribuirse íntegramente al códec. La [descomposición](resultados/descomposicion.csv) no recalibra el motor.

**Regresión histórica.** Se volvieron a procesar las 1.129 lecturas previas. El control adicional actúa después de la última decisión del motor anterior y no puede recuperar un rechazo. Las [series de desarrollo](resultados/historico.csv) conservaron las 1.121 lecturas de maniobras. Los falsos positivos pasaron de 8 a 3 entre 2.420 controles históricos y las cifras puntuales de 18 a 13. Estos ocho falsos positivos ya se conocían al diseñar la comprobación, que descartó cinco de ellos. La prueba independiente no replicó una reducción de falsos positivos.

## Exportación

Las primeras 81 columnas del CSV palmar conservan su posición. La lectura ciega lleva los mismos campos de seguimiento al final. Los campos cuantitativos permanecen disponibles para reproducir la investigación. Comprobar siempre `t90_presentacion`.

| Columna adicional | Interpretación |
|---|---|
| `contraste_espacial` | Estado del contraste antes de normalizar las cuatro zonas. |
| `fraccion_color_repetido`, `racha_color_s`, `resolucion_limitada` | Fracción temporal, mayor racha en segundos e indicador de repetición. |
| `comparacion_ventanas` | Insuficiente, control variable, cambio con la ventana o sin patrón sostenido. |
| `incremento_ajuste_s`, `zonas_concordantes_cola` | Diferencia del último ajuste respecto al primero y sectores con residuos concordantes si se comprobó esa condición. |
| `variacion_ampliada_fraccion` | Variación de control incluida la diferencia de los extremos, como fracción de amplitud central. |
| `uso_estimacion` | Identifica las estimaciones de investigación sin validación clínica. |

## Reproducción

Clonar el repositorio con historial en macOS con Apple Silicon. Se requiere Swift, FFmpeg con x264 y Python con NumPy, SciPy y OpenCV. La reproducción no necesita vídeos de personas.

```bash
./signal-test.sh
./pulpejo-test.sh
THREADS=5 ./Research/Seguimiento/ensayar.sh
```

La ruta temporal impresa contiene los CSV agregados y el informe interactivo. La opción `--historico` genera además los lotes previos y vuelve a evaluar las lecturas de 2.1.7. Se comprueba que no cambien sitios, tiempos ni intervalos en las lecturas compartidas. La versión del codificador y del decodificador puede afectar a los resultados.
