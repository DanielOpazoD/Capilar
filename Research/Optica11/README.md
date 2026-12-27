# Capilar 2.1.11 · Reflejos y T90 lento

**La ganancia puntual se concentró en grabaciones simuladas muy favorables.** La compilación 29 conservó todas las lecturas previas de recuperaciones completas y convirtió siete intervalos en cifras en la réplica. La mejora desapareció al recomprimir esos archivos. La precisión media global apenas cambió. Con guantes empeoró ligeramente. Persisten falsos positivos.

El estudio compara motores de software sobre vídeos sintéticos. Se desconocen la exactitud en pacientes y la comparación con el conteo humano. Estas pruebas tampoco estiman el rendimiento sobre otras cámaras o servicios de mensajería.

## Comparación principal

La [réplica con semillas nuevas](resultados/cierre-replica.json) contiene 720 recuperaciones completas, 80 cortes y 800 controles. En cada estrato, la mitad de los operadores llevan guante. La comparación usa los mismos vídeos entre versiones. Los subgrupos de tiempo, guante, número de dedos y calidad se solapan.

| Medida de la réplica | 2.1.10 | 2.1.11 |
|---|---:|---:|
| Lecturas en 720 recuperaciones | 412 | 412 |
| Cifras puntuales | 73 (10,14 %) | 80 (11,11 %) |
| Solo intervalos | 339 | 332 |
| Rechazos de recuperaciones completas | 308 | 308 |
| Cifras dentro del margen | 62/73 | 69/80 |
| Cifras fuera del margen | 11 | 11 |
| Error absoluto medio de las cifras mostradas | 0,16163 s | 0,16131 s |
| Error absoluto medio antes de redondear | 0,16170 s | 0,16132 s |
| Bandas que contienen la referencia | 393/412 | 393/412 |
| Cifras en 80 vídeos cortados antes del T90 | 0 | 0 |
| Falsos positivos en 400 controles habituales | 0 | 0 |
| Falsos positivos en 400 controles de luz coloreada | 2 | 2 |

Cada cifra se contrasta con el T90 programado desde el primer cuadro de retirada. Se resta el desfase subcuadro respecto del inicio continuo del simulador. El margen de ingeniería es el mayor entre 0,15 s y el 5 % de la referencia. Se evalúan tanto el valor interno como el mostrado con dos decimales. El margen no tiene una interpretación clínica.

Las 73 cifras originales conservan sus valores. Las siete nuevas proceden de intervalos previos, con error absoluto medio visible de 0,1581 s y cero fuera del margen. Las diferencias del promedio se deben a qué casos tienen cifra. Todas las lecturas comunes conservaron la trayectoria, el reloj, el tiempo de cruce, el ajuste y los límites de la banda. La distancia máxima del centro seguido al eje simulado fue 0,266 radios redondeando hacia arriba. Este control geométrico carece de anotación anatómica real.

| Recuperaciones completas | Vídeos | Cifras antes | Cifras después | Error medio visible antes → después |
|---|---:|---:|---:|---:|
| Desde 5 s | 480 | 51 | 58 | 0,18175 → 0,17889 s |
| Menos de 5 s | 240 | 22 | 22 | 0,11497 → 0,11497 s |
| Con guante | 360 | 41 | 46 | 0,15061 → 0,15190 s |
| Sin guante | 360 | 32 | 34 | 0,17574 → 0,17405 s |
| Varios dedos | 528 | 60 | 67 | 0,17339 → 0,17179 s |
| Un dedo | 192 | 13 | 13 | 0,10733 → 0,10733 s |
| Distribución general | 480 | 36 | 36 | 0,13533 → 0,13533 s |
| Lentas de la distribución general | 240 | 14 | 14 | 0,16732 → 0,16732 s |
| Contraste desigual inducido | 240 | 37 | 44 | 0,18721 → 0,18258 s |

Las cinco cifras que se suman con guante tienen error medio visible de 0,1625 s. Al incorporarlas aumenta el promedio en ese subgrupo en 0,00129 s. La ganancia se limita a un estrato creado con iluminación fija, varios dedos, capturas de 3,6 veces el T90 tras la retirada y compresión H.264 mínima. Una réplica con el mismo generador deja abierta la posibilidad de que el efecto dependa de su diseño.

## Qué puede fallar

- **Luz local.** El control 0484 dio una cifra y el 1382 un intervalo. Ambos ya engañaban a 2.1.10. La versión nueva advierte en ambos y se cuentan como dos falsos positivos entre 800 controles. No se observó ningún falso positivo nuevo. Con el supuesto binomial de ensayos independientes, el límite superior unilateral del 95 % para un positivo nuevo sería del 0,374 % por control de esta mezcla. El simulador y las familias de artefactos compartidas limitan esa interpretación.
- **Coste de los avisos.** También aparecieron en 19 de 412 lecturas de recuperaciones completas, incluidas cinco cifras. La coincidencia de canales puede ocurrir durante una recuperación. Una advertencia aislada no identifica la causa.
- **Cruce tardío.** Las once cifras fuera del margen sobrestimaron el tiempo. El origen coincidió con el cuadro programado en ocho. En las otras tres, el desfase fue de aproximadamente 0,03 s. Diez de las once bandas contenían la referencia. El desacuerdo se concentra en el extremo final de la curva.
- **Vídeo incompleto.** En los 80 cortes quedaron 22 intervalos y 58 rechazos. Solo seis intervalos contenían el tiempo programado. Evita interpretar un cruce interno como una medición si falta la meseta.
- **Cobertura lenta.** En las 480 recuperaciones lentas se rechazaron 191. Hubo 49 rechazos por ritmos distintos entre mitades, 26 por posible destello local y 25 por falta de retirada identificable. En los intervalos hubo 116 avisos por repetición de color, 106 por discrepancia entre cruce y ajuste y 105 por desigualdad de contraste. Una toma puede acumular varios motivos.

## Cómo se llegó a esta versión

El [plan y sus revisiones](Plan.md) separan el desarrollo de la réplica. Se excluyeron la reserva 2.1.5 y los tiempos de observadores. El motor desconoce las referencias, los identificadores de los casos y el tipo de operador. El análisis trabaja sobre el mismo pulpejo que eligió el seguimiento de 2.1.10. El reloj empieza al moverse hacia fuera el dedo que presiona, aunque la piel siga cubierta.

1. Una primera regla vetaba un patrón RGB en tres zonas ante una curva incierta. Suprimió un intervalo en una revisión de desarrollo. La segunda versión exigía además un problema de calidad. En la [primera prueba de 1.600 vídeos](resultados/prueba.json), ambas versiones perdieron un intervalo de tres dedos con guante gris, caso 0948. Se descartaron ambas. El primer lote pasó a desarrollo.
2. Se fijó una tercera regla antes de puntuar la réplica. Exige además que varíe la referencia cercana de la misma falange. El [reanálisis del primer lote](resultados/cierre-prueba.json) recuperó 0948 con aviso, mantuvo 394 lecturas, elevó las cifras de 51 a 57 y mantuvo cuatro errores fuera de margen. Los dos falsos positivos en 800 controles persistieron con aviso. En el caso oscuro 0842 el error visible llegó a −1,21 s.
3. La [regresión de cinco vídeos conocidos](resultados/regresion.json) reproduce dos intervalos falsos históricos, 0402 de Seguimiento y 0015 de Identidad. Ahora ambos se rechazan. El cruce 0122 admite cifra. El 0013 sigue como intervalo por falta de resolución y el 0025 pierde una promoción potencial por mostrar el patrón óptico. Son comprobaciones de desarrollo.
4. La réplica descrita al inicio se evaluó tras fijar el candidato en Git. No se retocó el motor después de conocer su resultado.

## Prueba de recompresión

Se volvió a codificar en H.264 con libx264 y dos valores CRF, conservando tamaño, número de cuadros y cada marca de tiempo, comprobados con ffprobe. Se midieron ambos motores sobre cada copia. Este análisis posterior selecciona casos por su resultado original y carece de valor como muestra de prevalencia.

| Cifras ganadas en el original | Copia | Cifras de 2.1.11 | Intervalos | Rechazos | Ganancia sobre 2.1.10 |
|---|---|---:|---:|---:|---:|
| Seis del primer lote | CRF 18 | 0 | 6 | 0 | 0 |
| Seis del primer lote | CRF 26 | 0 | 4 | 2 | 0 |
| Siete de la réplica | CRF 18 | 1 | 5 | 1 | 0 |
| Siete de la réplica | CRF 26 | 0 | 4 | 3 | 0 |

Los resultados incluyen las [26 copias de 13 casos difíciles del primer lote](resultados/recompresion.json) y las [14 copias de las siete altas de la réplica](resultados/recompresion-replica.json). En estas últimas, la única cifra que sobrevivió con CRF 18 apareció en los dos motores. Conviene analizar el original de cámara y guardar la toma completa.

## Decisión por vídeo

**Reflejos.** Tras la corrección de iluminación se compara cada cuadrante con el color mediano de los últimos 0,38 y 0,76 s. Se miden las pendientes y el coseno entre los cambios de rojo y verde, y de azul y verde, hasta el cruce. Para avisar deben coincidir al menos tres de los mismos cuatro sectores en las dos ventanas. La app informa incluso con un ajuste estable. Solo veta una lectura si la meseta está sin confirmar, falta el ajuste, el pulpejo queda oculto más de 0,20 s, hay al menos 2 s y tres veces el cruce grabados, la calidad está limitada y varía el control vecino. Tras el veto no se busca otro dedo.

**Cruces lentos.** Se estudian intervalos por contraste desigual que ya superaron las comprobaciones previas de identidad, color, ajuste, concordancia entre sectores y fracción oculta. Se requiere un cruce desde 5 s, tres veces su duración grabada, color disponible, menos de tres sectores con patrón de reflejo y como máximo un 10 % de recuperación oculta estimada. Se compara conservar el comienzo o el fin de cada repetición, se alternan bloques de 120 ms y se revisan los cuatro sectores, el verde conjunto y ambas diagonales. Se suman el paso del cuadro, la diferencia con el ajuste, la pausa máxima hasta el cruce, la variación por muestreo y la mayor discrepancia entre sectores o canales. El total debe caber en el mayor entre 0,15 s y 5 % del cruce observado. Estas comprobaciones comparten datos. La suma es una condición técnica y carece de calibración probabilística.

## Exportación

El CSV técnico del pulpejo tiene 105 campos. La app agrega el modo y la indicación de simulación. El CSV de comparación con observador contiene 90 campos. Tras las primeras 98 columnas técnicas se agregan las siguientes.

| Campo | Significado |
|---|---|
| `pausa_hasta_cruce_s` | Mayor racha de color repetido hasta el cruce |
| `variacion_muestreo_s` | Desplazamiento máximo del cruce por bloques o eliminación de repeticiones |
| `variacion_sectores_s` | Mayor diferencia espacial con el cruce conjunto |
| `variacion_verde_s` | Mayor diferencia del canal verde conjunto o de las diagonales |
| `suma_control_temporal_s` | Suma de las comprobaciones temporales |
| `margen_temporal_s` | Tolerancia interna para presentar una cifra |
| `zonas_patron_reflejo_rgb` | De cero a cuatro, aviso desde tres. Vacío si falta la prueba |

El contexto `bloques_concordantes` señala las cifras nuevas. Para contar avisos hay que consultar `zonas_patron_reflejo_rgb`, pues `posible_reflejo_rgb` en `limites_cifra` solo señala algunos intervalos con meseta incierta.

## Reproducción

Usar un clon con historial completo en macOS Apple Silicon, Swift 6.3.3, FFmpeg y ffprobe 9.1 con libx264, Python 3.12.16, NumPy 2.5.5 y OpenCV 5.1.0. Ejecutar desde la raíz con una carpeta de salida nueva.

```bash
PYTHON=python3 THREADS=5 bash Research/Optica11/ensayar.sh build-optica-nuevo
for suite in signal-test pulpejo-test panel-test safety motion-test reverse-test
do
  bash "$suite.sh" || exit 1
done
```

El guion reconstruye la referencia `3e53cb1`, los candidatos descartados `7d1d064` y `b651fb5`, y el motor de cierre `c318c6e`. La entrega incorpora la separación de módulos para pruebas y ajustes de interfaz. Se contrastaron ocho salidas completas entre las compilaciones del motor y la entrega. Los resultados se publican sin vídeos personales. Versiones distintas del codificador o decodificador pueden alterar los valores de color.
