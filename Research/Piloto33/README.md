# Capilar 33 · ¿Cuándo termina la recuperación del mismo pulpejo?

**Resultado del piloto E0 del 16 de diciembre de 2026.** En el examen nuevo se obtuvieron 57 aciertos adicionales y 47 lecturas más sin nuevas falsas alarmas. En el examen histórico se perdieron 62 aciertos. Mantener el piloto en investigación. Ningún resultado de esta ronda valida el uso en pacientes o la superioridad frente al conteo humano.

El objetivo sigue siendo el tiempo desde el primer movimiento de retirada hasta que el pulpejo presionado recupera el 90 % del cambio. En la simulación conocemos el instante en que queda un 10 % del déficit local. El reloj estima esa duración con imágenes y suma el tiempo a la retirada detectada para situar el final en el archivo. Un acierto exige **error absoluto estrictamente inferior a 0,50 s**.

## Examen nuevo

Se separaron las familias al entrenar, elegir, calibrar y examinar. Cada familia agrupa la misma escena, anatomía y cámara. Hay 192 familias con seis recuperaciones, cuatro controles y dos repeticiones con distinto ruido. Otras 200 familias aportan cuatro controles cada una. Las 384 repeticiones solo intervienen en la prueba de ruido. Los 1.152 videos con recuperación constituyen el denominador de cobertura y rendimiento global.

| Indicador | 32B | 33 con las mismas admisiones | 33 con rescate |
|---|---:|---:|---:|
| Lecturas | 822 | 822 | 869 |
| Cobertura | 71,4 % | 71,4 % | 75,4 % |
| Aciertos | 422 | 457 | 479 |
| Aciertos entre lecturas | 51,3 % | 55,6 % | 55,1 % |
| Aciertos entre todos los videos con recuperación | 36,6 % | 39,7 % | 41,6 % |
| Error absoluto medio | 0,831 s | 0,695 s | 0,695 s |
| Percentil 95 del error absoluto | 2,816 s | 2,128 s | 2,153 s |
| Falsas alarmas en 1.568 controles | 0 | 0 | 0 |

El reloj ganó 116 aciertos y perdió 81 en las mediciones comunes. Las 47 lecturas adicionales aportaron 22 aciertos, un 46,8 %. Entre estas lecturas, 11 tuvieron errores de al menos un segundo. El rescate requiere seguimiento, coincidencia con la presión, confianza suficiente, acuerdo temporal y comprobación del reposo. De sus 48 candidatas, una quedó fuera por el control de reposo. Se mantiene opcional.

Con 5.000 remuestreos por familia, el intervalo del 95 % del cambio de cobertura fue de +2,43 a +5,99 puntos porcentuales. El cambio de aciertos sobre todos los positivos fue de +2,17 a +7,73 puntos. Con la misma admisión, la reducción del error medio fue de 0,089 a 0,184 s. Los intervalos describen esta población simulada.

Cada uno de los cuatro tipos de control aportó 392 videos sin recuperación del pulpejo objetivo. Se incluyeron ausencia de recuperación, brillo aislado, actividad del vecino y actividad del vecino con brillo reforzado. Con cero eventos en 392 familias, el límite superior unilateral del 95 % para al menos una falsa alarma por familia es 0,76 %, bajo independencia entre familias. Cero observado no garantiza riesgo nulo.

### Dónde se gana y dónde se pierde

| T90 o escenario | Videos | Lecturas 32B → 33 | Aciertos 32B → 33 | Error medio 32B → 33 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 192 | 134 → 137 | 108 → 102 | 0,375 → 0,361 s |
| De 3 a menos de 6 s | 384 | 279 → 294 | 162 → 181 | 0,629 → 0,596 s |
| De 6 a menos de 8 s | 192 | 138 → 148 | 71 → 76 | 0,679 → 0,640 s |
| Desde 8 s | 384 | 271 → 290 | 81 → 120 | 1,340 → 0,982 s |
| Con guante | 552 | 398 → 419 | 196 → 219 | 0,851 → 0,755 s |
| Sin guante | 600 | 424 → 450 | 226 → 260 | 0,811 → 0,639 s |
| Tres dedos receptores | 336 | 185 → 213 | 94 → 108 | 0,916 → 0,762 s |
| 240 × 426 a 30 fps | 288 | 230 → 240 | 133 → 154 | 0,693 → 0,580 s |

Los grupos de escenario se superponen. El generador construye dos o tres dedos receptores y el dedo del operador. Mezcla variación de exposición, color, movimiento, reflejos, formas de recuperación y compresión H.264. La otra resolución es 108 × 192 a 20, 24 o 30 fps. Esta diversidad pertenece a un mismo generador.

### Inicio, sitio y final

- De 1.152 maniobras, 938 superaron los controles anatómicos. De las otras 214, 170 fallaron en seguimiento, 19 por hueco temporal aislado y 25 por otras causas o combinaciones. El reloj original rechazó 116 de las 938 y el rescate recuperó 47.
- En las 869 lecturas finales el error absoluto medio de la retirada fue de 0,008 s y el del final, 0,695 s. Son promedios sobre tiempos discretos. El principio bien localizado no demuestra precisión de milisegundos en cámaras reales.
- El centro quedó en el dedo correcto en las 139.105 muestras auditadas a partir de 0,50 s tras la retirada verdadera. En 662 de las 869 trayectorias, las dos cuadrículas mantuvieron cada una al menos 95 % de sus puntos en el dedo. En las otras 207 el error medio fue de 0,740 s frente a 0,681 s. Es una asociación. La auditoría geométrica no certifica la pureza óptica ni la identidad de cada punto de piel durante la oclusión.
- Se calibró el intervalo de 33 con una maniobra predefinida por familia y 90 observaciones admitidas. Cubrió el T90 verdadero en 776 de 869 lecturas del examen (89,3 %). El radio mediano fue de 1,19 s. Un intervalo amplio sigue siendo amplio aunque la cifra central se dé con decimales. El 33B experimental carece de intervalo propio.

## Qué se puso a prueba

Se consultó directamente a Gemini Neon sobre E0 y sobre el riesgo de amplificar ruido. Fable 5.2 propuso comprobar el techo aprendido con finales cercanos, un control inverso y réplicas de sensor. Se usaron solo código y resultados sintéticos en las consultas. La generación de videos, el entrenamiento y la evaluación se ejecutaron localmente. La reserva 2.1.5, las grabaciones privadas y las aplicaciones quedaron fuera.

[Plan previo](Plan.md) · [Prueba adicional](Extension.md) · [Pesos y reglas elegidos](datos/Politica.json) · [Resultados principales](datos/Examen.json) · [Repetición histórica](datos/Historico.json).

Se guardaron 21.556 MP4 con hashes distintos entre todos los bancos, 9.704 generados en esta ronda y 11.852 reutilizados. El entrenamiento E0 empleó 6.576 trayectorias de 7.824 videos de formación. Los siete brazos tienen 48.356 parámetros, tres inicializaciones y 20 épocas cada uno. El ajuste con dilatación usó tres redes más y quedó fuera de la comparación de igual coste. Se fijaron pesos y reglas en el commit 80d8f4c antes de puntuar. La red de confianza utiliza solo los siete brazos originales.

La comparación preserva el detector y el tiempo de inicio. Se calculan colores por zona antes de centrar en el tiempo. El brazo libre usa la ventana inicial visible de 0,36 a 0,86 s. El brazo global compara comienzo, cuerpo y cola mediante promedios enmascarados. Se mantiene el horizonte de 14 s. La variante de integración evita volver a redondear al reducir la imagen y reúne fotogramas cercanos con posición interpolable después de los primeros 0,96 s. No recupera información perdida por H.264. El reposo previo solo puede vetar un rescate y nunca determina el 90 %.

| Reloj sobre las 822 lecturas comunes | Error medio | Error desde 8 s | Pendiente entre finales distintos | P95 por cambio de ruido |
|---|---:|---:|---:|---:|
| 32B previo | 0,831 s | 1,340 s | 0,499 | 1,379 s |
| Control local con referencia terminal | 0,786 s | 1,008 s | 0,628 | 1,728 s |
| Referencia temprana | 0,755 s | 1,062 s | 0,574 | 1,413 s |
| Contexto global | 0,749 s | 0,922 s | 0,653 | 1,799 s |
| H1, referencia temprana y contexto global | 0,710 s | 0,912 s | 0,645 | 1,554 s |
| Reducción en float32 | 0,785 s | 0,993 s | 0,632 | 1,802 s |
| H2, float32 e integración temporal | 0,787 s | 0,995 s | 0,635 | 1,734 s |
| H1 y H2 | 0,712 s | 0,929 s | 0,647 | 1,562 s |
| Entrenamiento con dilatación | 0,715 s | 1,022 s | 0,672 | 1,478 s |
| Combinación 33 | 0,695 s | 0,988 s | 0,615 | 1,408 s |

**H1 no alcanzó sus dos objetivos.** En los T90 de 8 s o más, la reducción de 1,008 a 0,912 s es 9,5 % frente al control de igual formación y 31,9 % frente a 32B. La meta era 35 %. En 130 pares con comienzo común y finales separados, la pendiente fue de 0,645 con intervalo de 0,588 a 0,703. Una pendiente de 1 significaría conservar en promedio la diferencia real. La meta era al menos 0,70. El intervalo 6 a 8 s mejoró frente al control de igual formación y empeoró 0,009 s frente a 32B.

**H2 tampoco alcanzó el 20 %.** En los 249 pares con dos cifras, el percentil 95 del cambio por ruido pasó de 1,728 a 1,734 s. El intervalo de reducción relativa fue de −12,2 % a +12,8 %. En 67 pares a 240 × 426 pasó de 1,374 a 1,346 s. El rescate redujo de 50 a 38 los cambios entre cifra y abstención en 384 pares. El detector congelado no puede atribuir ese cambio a H2.

**La prueba histórica falla.** Se reconstruyeron los cinco bancos de 31, con 3.480 originales y 1.160 repeticiones. Las trayectorias y admisiones aquí son las de 31, sin rescates ni testigo 32B. Se reprodujeron 1.489 lecturas, 725 aciertos y 7 falsas alarmas en 1.176 controles. Al combinar 33 con el reloj histórico hubo 663 aciertos y las mismas 7 falsas alarmas. El error subió de 0,880 a 0,936 s, con incremento de 0,019 a 0,093 s al remuestrear familias. H1 dio pendiente 0,476 y H2 redujo el p95 de 1,431 a 1,393 s. La menor dispersión de la combinación, 1,194 frente a 1,458 s, coexistió con peor precisión. La reducción del error largo frente a 32B supera el 25 % en el examen nuevo, pero el resultado no se reproduce en la ronda 31.

## Prueba específica de los finales lentos

La [prueba fina](datos/Lentos.json) utilizó 96 familias con T90 de 8 a 11,9 s, formas continuas y videos con 14 a 21 s tras la retirada. Se verificó la igualdad de todos los píxeles decodificados hasta el nudo en los 96 pares. Se midieron ambos miembros en 72. El error de las 227 mediciones comunes bajó de 0,718 a 0,601 s, pero la pendiente pasó de 0,205 a **0,175**. Cuando el T90 verdadero superó 9,5 s, 77 de 105 duraciones comunes quedaron en 9,5 s o menos con la combinación. El inicio puede predecir aproximadamente la duración sin que la red siga bien el final.

La rama 33B aprendió con pares independientes de comienzos idénticos, finales distintos y dos controles, uno de inicio distinto y otro de ruido. De 168 familias de formación, 119 permitieron seguir ambos finales. En otras 48 familias se eligió una corrección de hasta 10 % que entra gradualmente entre estimaciones de 6,4 y 8 s. Se fijó en cf77578 antes de abrir la [confirmación en 96 familias nuevas](datos/ConfirmacionB.json). Cada archivo se predice por separado.

| Medida de confirmación | 33 | 33B |
|---|---:|---:|
| Aciertos sobre 137 lecturas largas de 192 videos | 54 | 60 |
| Error medio en estas lecturas | 0,768 s | 0,726 s |
| Error medio en 69 lecturas de 6 a 8 s | 0,441 s | 0,443 s |
| Pendiente en 66 pares con ambas cifras | 0,141 | 0,179 |
| Orden correcto en esos pares | 51 | 53 |
| P95 por ruido del sensor | 0,537 s | 0,581 s |
| P95 al variar el inicio con final idéntico | 0,213 s | 0,236 s |

Se cumplieron los límites de mejora incremental que se habían fijado. La pendiente de 33B tuvo intervalo de 0,126 a 0,232, muy por debajo de 0,70. En promedio, una diferencia verdadera de 0,93 s produjo una diferencia estimada de 0,17 s. La sensibilidad al ruido absoluto aumentó.

Como sugirió Gemini en la segunda consulta, se volvió a generar la misma escena cambiando solo seis unidades de CRF. En las 61 familias que admitieron las cinco versiones, la variación cuadrática por compresión pasó de 0,304 a 0,326 s. Al dividir por la pendiente, la variación equivalente bajó de 2,03 a 1,71 s. En 11 de 96 familias la compresión cambió la decisión de emitir una cifra. [Resultados completos de ruido](datos/RuidoB.json).

En un [reanálisis posterior](datos/Posterior.json) de los bancos ya vistos, 33B dio 488 aciertos frente a 479 en el examen nuevo y 664 frente a 663 en el histórico. Es descriptivo. Solo la confirmación independiente anterior sirve para evaluar la mejora de 33B. La corrección conserva las admisiones, de modo que tampoco puede eliminar falsas alarmas.

**Decisión.** Conservar 33 y 33B como lectores de laboratorio. El siguiente cambio de mayor valor es medir la señal tardía sobre las zonas de piel visibles durante todo el seguimiento, con reflejos y borde por separado. Evaluar en nuevas familias tanto el rendimiento por debajo de 3 s como la sensibilidad entre tiempos lentos cercanos. La prueba decisiva pendiente es externa, con videos reales autorizados y una referencia temporal independiente. No se activaron servicios de cómputo en la nube.

## Ejecución local

Desde la raíz del repositorio, con los modelos y bancos previos ya existentes en `build/r24`, `build/r26`, `build/r30`, `build/r31` y `build/r32`. El entorno local utilizado tiene Python 3.12.16, PyTorch 2.15.0, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.10.0, OpenCV 5.1.0 y FFmpeg 9.1. Los MP4, las trazas y los pesos binarios siguen locales en `build/r33`. Una clonación del repositorio por sí sola no contiene esos materiales.

```bash
export PYTHON="$PWD/../work/env/bin/python"
cd Research/Piloto33
./verificar.sh
. ./entorno.sh
"$PYTHON" analizar33.py /ruta/al/video.mp4 --rescate --contraste
"$PYTHON" resumen33.py /tmp/Capilar33.svg
```

Sin opciones, el lector 33 mantiene la admisión de 32B. Con `--rescate` permite las lecturas adicionales y con `--contraste` adjunta 33B por separado. Límite de análisis de 40 s y mínimo de 10 s de seguimiento tras la retirada. Es un lector de investigación. El coste mediano observado en diez archivos de selección tras calentamiento fue 0,616 s en el lector de laboratorio 32B y 0,590 s en 33 sin rescate ni 33B, con dos hilos de PyTorch. Las rutas ejecutan diagnósticos distintos, hubo carga concurrente y los tiempos no predicen el rendimiento de un iPhone. [Mediciones](datos/Coste.json).

Para reconstruir desde cero usar `./reproducir.sh` en otra copia con las dependencias anteriores y un directorio `build/r33` vacío. Los scripts aprovechan cachés existentes. `./verificar.sh` comprueba los hashes y las nueve pruebas de la ejecución original. Reentrenar sobre MPS puede cambiar pesos y resultados. Los CSV locales se escriben como `nuevo.csv`, `hist.csv` y `fino.csv`. La columna T vale cero para controles, las celdas de estimación vacías indican abstención y las filas con rep verdadera son réplicas.
