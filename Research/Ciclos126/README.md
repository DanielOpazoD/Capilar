# Capilar 126–130 · Separar la decisión de la fecha

**Se mantiene el 85 como referencia experimental.** El 130 suprimió el salto de aceptación de 7,7 s y mejoró el resultado general en simulación. Perdió precisión en los dos exámenes específicos de 6 a menos de 8 s. No hubo falsos nuevos frente al 82B ni al 85 en los tres bancos. Persistió un falso compartido. El [dictamen](r131/Dictamen.json) es negativo de acuerdo con el [protocolo previo](Protocolo.md). Las aplicaciones de iPhone y macOS siguen intactas.

[Abrir el laboratorio con 32 videos](Panel.html) · [Tablas completas](Tablas.md) · [Método y reproducción](Metodo.md) · [Examen general](r131/Lecturas.csv) · [Desafío de 6–8 s](r131/LecturasEstres.csv) · [Deriva cromática](r131/LecturasDeriva.csv)

## Resultados de 1.920 videos simulados

El T90 se cuenta desde el inicio de la retirada hasta el 90 % de recuperación del cambio de color del pulpejo. Un acierto exige un error absoluto menor de 0,50 s. La cobertura divide las cifras válidas por todas las recuperaciones, incluidas las que perdieron el seguimiento. La precisión divide los aciertos por las cifras válidas. Los falsos se cuentan aparte, incluidos los avisos prematuros.

| Banco y lector | Cobertura | Aciertos | Precisión | Error medio absoluto | Errores ≥1 s |
|---|---:|---:|---:|---:|---:|
| General · 85 | 104/384 · 27,1 % | 88 | 84,6 % | 0,288 s | 4 |
| General · 124 | 109/384 · 28,4 % | 94 | 86,2 % | 0,287 s | 6 |
| General · 130 | 106/384 · 27,6 % | 95 | 89,6 % | 0,266 s | 4 |
| General, solo 6–8 s · 85 | 7/64 · 10,9 % | 4 | 57,1 % | 0,460 s | 0 |
| General, solo 6–8 s · 124 | 10/64 · 15,6 % | 3 | 30,0 % | 0,621 s | 1 |
| General, solo 6–8 s · 130 | 7/64 · 10,9 % | 3 | 42,9 % | 0,506 s | 0 |
| Desafío de 6–8 s · 85 | 59/384 · 15,4 % | 54 | 91,5 % | 0,282 s | 2 |
| Desafío de 6–8 s · 124 | 69/384 · 18,0 % | 58 | 84,1 % | 0,298 s | 4 |
| Desafío de 6–8 s · 130 | 62/384 · 16,1 % | 52 | 83,9 % | 0,302 s | 2 |
| Deriva · 85 | 9/96 · 9,4 % | 9 | 100 % | 0,126 s | 0 |
| Deriva · 124 | 12/96 · 12,5 % | 10 | 83,3 % | 0,245 s | 0 |
| Deriva · 130 | 9/96 · 9,4 % | 8 | 88,9 % | 0,254 s | 0 |

El subgrupo general de 64 es parte de las 384 recuperaciones del primer banco. El desafío independiente usa 96 manos y cuatro condiciones por mano. Los bancos de deriva y general perdieron el perfil en 4 y 20 tomas. Se conservaron las 1.920 en el análisis.

**Seguridad observada.** Los lectores 82B, 85 y 130 tuvieron un falso entre 576 controles generales, cero entre 384 del desafío y cero entre 96 de deriva. El 124 tuvo además un falso en deriva. El [falso compartido](r131/Errores.json) corresponde a la mano 5800008, variante 1. El simulador detuvo la recuperación al 89,56 % y el 130 entregó 3,335 s. Los cuatro lectores coincidieron en un cruce inexistente. Esta prueba no garantiza ausencia de errores futuros.

**Incertidumbre.** En el banco general, el cambio frente al 85 en precisión fue de +5,0 puntos porcentuales, con intervalo descriptivo del 95 % de +0,27 a +10,14. El cambio de error medio fue de −0,022 s, intervalo de −0,048 a +0,004 s. En el desafío, la cobertura cambió +0,78 puntos, intervalo de −0,26 a +2,08. La precisión cayó 7,65 puntos, intervalo de −14,66 a −1,70. Los intervalos se calcularon por mano y no corrigen comparaciones múltiples. [Resultados por mano y por tramo](r131/Factorial.json).

## Qué separaron los cinco ciclos

1. **126.** Al cambiar solo la fecha de 7,699 a 7,701 s, el 124 cambiaba la decisión en 9 de las 34 propuestas históricas cercanas al límite. El criterio se volvía menos exigente justo al entrar en el tramo tardío.
2. **127.** El selector se aisló de la fecha propuesta. Se conservaron dos votos previos porque el detector sin ellos descartaba demasiadas recuperaciones. Se usa la misma regla para todas las duraciones. Esto elimina el salto explícito y deja abierta la posibilidad de que los votos y la señal contengan sesgo temporal.
3. **128.** Se entrenaron doce redes con 36.000 pasos para separar la existencia del cruce, su fecha y la dinámica del color residual en 13 zonas. En las 384 parejas del desafío, el promedio del detector de existencia puntuó más alto a la recuperación en 371. En uso individual se desconoce el gemelo. Esta comparación mide ordenación entre pares y no equivale a sensibilidad ni a precisión.
4. **129.** Se compararon doce combinaciones de evidencia y seis relojes sobre desarrollo. Se eligió una corrección general combinada con el 85 y se descartó la regresión adicional de soporte. Al sustituir las fechas en ocho escenarios sobre 955 perfiles del 125 hubo cero cambios de admisión. Al desplazar un segundo el perfil de la rama 128, manteniendo las otras ramas fijas, la propuesta de 6–8 s se desplazó en promedio −0,080 s. Se observaron dos cambios de admisión en casos rápidos. La respuesta de la mezcla al tiempo requiere más estudio. [Intervención](r129/Desplazamiento.json).
5. **130.** Se congeló la política en Git antes de calcular las lecturas del examen 131 y los dos retos. La ganancia global se concentró fuera de la banda objetivo. Entre los 102 casos comunes del examen general, seis errores pasaron a aciertos y un acierto pasó a error. En los siete casos comunes de 6–8 s se perdió un acierto.

## Por qué cayó el rendimiento entre 6 y 8 s

| Condición del desafío | Aciertos / válidas del 85 | Aciertos / válidas del 130 | Sesgo del 130 |
|---|---:|---:|---:|
| Sin perturbación añadida | 22/23 | 23/24 | −0,022 s |
| Luz móvil | 5/5 | 6/6 | −0,022 s |
| Movimiento | 23/26 | 21/28 | −0,247 s |
| Luz y movimiento | 4/5 | 2/4 | −0,329 s |

Cada fila incluye 96 recuperaciones y 96 detenciones. La luz móvil reduce mucho la cobertura. Con movimiento, el 130 se adelanta en los casos que acepta. En las 20 manos con cifra tanto en la versión limpia como con movimiento, la cifra se adelantó en promedio 0,159 s, intervalo descriptivo de −0,329 a −0,016 s. La comparación de las propuestas internas de las 96 manos, incluso si el lector se abstuvo, da un desplazamiento de −0,631 s. Una diferencia entre estas propuestas no equivale a un error emitido. [Análisis pareado exploratorio](r131/Movimiento.json).

**El selector y el reloj aportaron efectos distintos.** Frente al 85 hubo 58 lecturas compartidas y se pasó de 53 a 49 aciertos en ellas. Se añadieron cuatro cifras, tres correctas, y se perdió una correcta. Frente al 124, el selector del 130 conservó 62 de sus 69 tomas. Con las mismas 62, el reloj anterior acertó 55 con error medio de 0,257 s y el nuevo acertó 52 con 0,302 s. La sustitución retrospectiva ayuda a explicar el fallo y no modifica el candidato. Al retirar las redes nuevas y repetir la selección histórica, hubo 53 aciertos en 59 cifras y tres errores de al menos un segundo. Sin votos heredados quedaron 29 aciertos en 36 cifras.

**La rama especializada merece una prueba independiente.** Si se obliga a producir una propuesta en las 384 recuperaciones del desafío, la familia con deriva y énfasis en siete segundos acertó 209 frente a 171 del reloj elegido. El error medio fue de 0,597 y 0,725 s, respectivamente. Se conocen aquí las recuperaciones por construcción. Ese recuento no indica cuántos controles aceptaría un lector. [Resultados de las ramas](r131/Evidencia.json).

**La compresión también importa.** En cinco parejas extremas el MP4 original mantuvo los mismos píxeles hasta medio segundo después del cruce de la recuperación. Al recodificar con CRF 18 o 12 aparecieron diferencias antes, pero las cinco recuperaciones quedaron sin cifra. Tanto en YUV con CRF 0 como en RGB sin pérdida se recuperó una sola mano, la misma en ambas versiones. Ninguno de los 25 controles recodificados obtuvo cifra. Son cinco manos reutilizadas, no 25 controles independientes. [Prueba de señal](compresion/README.md) y [lecturas de los 50 archivos](r131/Compresion.json).

## Recursos y límites

Se usaron dos regiones de Google Cloud. Las seis tareas NVIDIA L4 se solaparon durante 5,31 s. El coste estimado fue de USD 0,53 por ejecución y USD 0,79 incluyendo esperas y compilación, con USD 17,35 acumulados desde el ciclo 77. Son estimaciones técnicas. Queda sin verificar el cargo facturado y el consumo efectivo de créditos. Se retiraron los recursos temporales y se verificó la restauración de servicios y permisos. [Ejecución](Nube.json) · [Reproducción](nube/README.md).

La señal de color es una representación simulada del fenómeno. Queda pendiente contrastarla con mediciones reales independientes. Los resultados no validan un uso clínico ni una ventaja sobre observadores humanos.

## Relectura y siguiente hipótesis

El [registro individual](r131/RelecturaTotal.json) contiene los 960 MP4 generales. Las decisiones de los cuatro lectores coincidieron con el procesamiento por lotes en todos los videos. La discrepancia máxima en las fechas fue de 0,00000175 s, redondeada hacia arriba. Esto comprueba la reproducibilidad de la ejecución, no la exactitud del T90.

La próxima prueba debe mantener fijo el selector del 130 y comparar en las mismas tomas el reloj del 124, el del 130 y el ajuste retrospectivo de la familia especializada con deriva. El candidato tiene que mejorar el error y los aciertos de 6–8 s con y sin movimiento en manos nuevas, además de respetar los controles. Si el supuesto beneficio desaparece al igualar las tomas, la ventaja observada sin filtro no basta para justificar la sustitución. Para ampliar la cobertura hace falta una prueba distinta de la puerta de admisión con controles limítrofes y cambios de iluminación.

### ¿La ventaja de la especialista se mantiene en los casos aceptados?

La [revisión de Gemini Neon](r130/Neon.md) sugirió comprobar si la ventaja observada podía pertenecer solo a las tomas descartadas. La [comparación exploratoria posterior al examen](r131/Especialista.json) mantuvo fijas las decisiones del 130 y comparó las fechas en los mismos videos.

| Casos aceptados | Aciertos del 130 | Aciertos de la especialista | Error medio del 130 | Error medio de la especialista |
|---|---:|---:|---:|---:|
| General | 95/106 | 87/106 | 0,266 s | 0,331 s |
| Subgrupo general de 6–8 s | 3/7 | 4/7 | 0,506 s | 0,483 s |
| Desafío de 6–8 s | 52/62 | 57/62 | 0,302 s | 0,239 s |
| Deriva | 8/9 | 9/9 | 0,254 s | 0,217 s |

En el desafío la especialista evitó los dos errores de al menos un segundo del reloj combinado. En el banco general perdió ocho aciertos. Se eligió esta comparación después de conocer el examen, por lo que su ventaja podría desaparecer en manos nuevas. El tiempo verdadero no estará disponible para escoger una rama. El siguiente ensayo debe estimar la fiabilidad relativa con observaciones de movimiento y color, fijar esa decisión antes de evaluar y contrastarla con los dos relojes por separado.
