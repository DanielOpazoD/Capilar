# Capilar 42 · Piloto de pausas próximas al T90

**Decisión del 16 de diciembre de 2026.** Se conserva 41C como referencia de laboratorio. El piloto no demostró que la candidata combinada prevenga más cierres falsos y perdió una medición. No se modificó la aplicación del Mac ni la del iPhone. Todas las grabaciones son sintéticas y no hay validación clínica.

## Trabajo con Fable 5.2

Claude Code completó la consulta con el modelo `claude-fable-5-2` y la opción `--effort xhigh`. Se le entregaron el método, los resultados de 41, las reglas de autorización, el ajuste óptico y la trayectoria sintética del error. Se desactivaron las herramientas en la consulta. Fable propuso un algoritmo y controles. Astra se encargó de la implementación, los experimentos, la comparación y la decisión. No se compartieron videos personales.

El hallazgo fue que el déficit que aprende la red puede disminuir mientras el déficit real permanece constante. Fable propuso confirmarlo con la pendiente de una referencia espacial ajena al punto de contacto. Al ejecutar su propuesta, el contraste espacial también bajó en la escena original. La pendiente estimada fue de −0,059 por segundo, que sí autorizaba el cierre con el umbral propuesto de −0,008. La hipótesis de que esa comprobación bastaría para resolver el caso no se sostuvo. La variación de la región registrada y de su iluminación puede modificar ambas señales.

Se conservaron las [reglas](Regla.md) y el [plan](Plan.md) antes de puntuar los videos nuevos. En la mano problemática de 41, el veto selectivo de Astra y la combinación evitaron el cierre conocido. Al probar 48 variantes de esa mano, 41S produjo 12 cierres falsos, 41C produjo 7, y 42, 42A y 42F produjeron 6 cada una. Las repeticiones de esta única mano y los 528 videos de 41 son desarrollo y se excluyeron del examen.

## Examen nuevo

Se generaron 180 videos de 40 s en 72 manos distintas de desarrollo, formación y calibración. Hay 108 con T90 real, 36 pausas que nunca alcanzan el umbral y 36 controles sin blanqueamiento. Cada cifra permanece fija desde su emisión. Una cifra prematura o sin cruce real se contabiliza como cierre falso. El error se calcula entre cifras emitidas después del T90. Los aciertos exigen error absoluto estrictamente menor de 0,50 s.

| Regla | Cifras válidas de 108 | Aciertos | Error ≥ 1 s | Error medio absoluto | Falsos cierres de 180 |
|---|---:|---:|---:|---:|---:|
| 41C de referencia | 23 | 3 | 13 | 1,936 s | 0 |
| 42F de Fable | 20 | 4 | 13 | 2,033 s | 0 |
| 42A de Astra | 22 | 3 | 13 | 1,994 s | 0 |
| 42 combinada | 22 | 3 | 13 | 1,994 s | 0 |
| Esperar al menos 5 s | 23 | 3 | 13 | 1,936 s | 0 |
| Dos visitas elegibles consecutivas | 13 | 3 | 7 | 1,392 s | 0 |
| Rechazar todo | 0 | 0 | 0 | Sin cifra | 0 |

En los 22 videos comunes a 41C y 42, las cifras fueron idénticas. La media cambió al perderse un caso cuyo error era 0,663 s. En los 36 rellenos continuos, los dos motores emitieron las mismas 13 cifras, con dos aciertos. En las 36 reanudaciones de la recuperación ambos emitieron cuatro cifras y ninguna acertó. En las mesetas del 91, 93 y 96 % de recuperación, 42 emitió cinco cifras de 36 y logró un acierto.

La propuesta de Fable logró un acierto adicional en la mano 1420024, con un T90 real de 6,10 s. Al posponer la decisión del segundo 17 al 35, el error bajó de 0,656 a 0,315 s. La espera queda fuera del objetivo de menos de cinco segundos tras el T90. Con 4,5 s adicionales, 41C y 42 emitieron ocho cifras de 108 y 42F emitió seis. Los tres acertaron dos veces. Con 1 s adicional ningún método emitió una cifra válida.

## Cierres y estados

Los 36 pares parcialmente recuperados compartieron 17.886 fotogramas iguales hasta su separación. 41C y 42 tomaron decisiones idénticas entre las ramas durante 304 visitas comunes, sin emitir cifras. Solo identificaron el estancamiento en seis de los 36 tramos compartidos. En cuatro videos de todo el piloto indicaron el estado «terminado» en algún instante anterior al cruce o sin cruce real, sin llegar a emitir una cifra falsa.

No se observó un incremento de falsos cierres. El cero compartido también impide concluir que alguno de estos métodos los reduzca. Los intervalos por remuestreo de manos degeneran cuando todas las diferencias son cero. No prueban equivalencia. Este desafío deliberadamente enriquecido con pausas tampoco representa la distribución de tiempos en personas.

## Reproducción local

Desde esta carpeta, con los pesos históricos y los datos sintéticos disponibles localmente en `build/r41` y `build/r42`, se puede usar `./verificar.sh`. El script comprueba las huellas de las reglas y los pesos y ejecuta siete pruebas. `./reproducir.sh` genera las nuevas escenas, hace los contrastes y exporta los resultados. Reutiliza archivos locales ya calculados y no requiere otra consulta a Fable. Para probar el visor en dos tamaños se usa `./interfaz.sh`.

Los 22 cierres de 42 y el cierre adicional de 41C se reabrieron desde el MP4, con recorte físico y reemplazo de la cola por blanco. Todas las cifras se reprodujeron. También se sustituyó la cola por ruido para 41C, 42, 42A y 42F. Los [resultados completos](datos/resultados.json) separan las cifras, los errores de estado, las ventanas de grabación y los pares. Las reglas se prueban en el laboratorio y quedan fuera de la versión distribuida.
