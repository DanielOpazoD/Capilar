# Capilar 144–148 · Referencias de iluminación del pulpejo

[Abrir el laboratorio interactivo](Panel.html) · [Tablas por tramo, cámara y condición](Tablas.md) · [Cómo se midió](Metodo.md) · [Criterios previos](Protocolo.md)

**Decisión.** El lector 148 reduce el error medio entre las cifras que entrega, pero pierde cobertura. La variante 148-R recupera ocho lecturas en seis manos nuevas y acierta las ocho. Su error medio sube 0,0065 s respecto al 148 en la réplica. Ninguna versión cumple todas sus condiciones de avance. Sigue el 85 como referencia experimental. No cambiaron las aplicaciones de Mac ni iPhone.

**Seguridad.** Todos los métodos obtuvieron cero falsos en los controles originales. En un ensayo adicional que aplica una deriva común artificial al perfil ya registrado, el 148 aceptó un control. La variante 148-R conserva las emisiones del 148. No resuelve esa vulnerabilidad. La mejora de cobertura se debe estudiar junto a esa limitación.

## Examen 149 · Política cerrada antes de inferir

Se entrenaron 12 redes y se evaluaron las mismas 240 manos nuevas con los seis lectores. Hubo 1.920 videos, 864 recuperaciones y 1.056 controles. Los once videos sin seguimiento siguieron en los denominadores. Los ejemplos son sintéticos. La familia del simulador es compartida entre desarrollo y examen.

Un acierto exige un error absoluto menor de 0,50 s. La precisión se calcula sobre cifras válidas, la cobertura sobre todas las recuperaciones y el error medio absoluto sobre las cifras válidas. Una cifra en un control o un anuncio anterior al cruce cuenta como falso. Se conserva la referencia temporal de la retirada y se comunica la banda 8–10 s para el extremo superior.

| Lector | Cobertura global | Aciertos y precisión | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|
| 85 | 169/864 · 19,6 % | 142/169 · 84,0 % | 0,290 s | 4 | 0 |
| 136 | 191/864 · 22,1 % | 164/191 · 85,9 % | 0,277 s | 4 | 0 |
| 142 | 147/864 · 17,0 % | 124/147 · 84,4 % | 0,251 s | 3 | 0 |
| 148 | 145/864 · 16,8 % | 124/145 · 85,5 % | 0,237 s | 2 | 0 |

Estos totales describen la mezcla de los bancos, con una proporción deliberadamente alta de tiempos lentos. El 148 tuvo dos errores grandes. Estimó 5,44 s para 3,46 s en una recuperación rápida y 6,03 s para 7,25 s con foco y movimiento.

### Reto de 6 a menos de 8 segundos

| Lector | Cobertura | Aciertos y precisión | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|
| 85 | 64/384 · 16,7 % | 55/64 · 85,9 % | 0,272 s | 0 | 0/384 |
| 136 | 78/384 · 20,3 % | 66/78 · 84,6 % | 0,290 s | 1 | 0/384 |
| 142 | 53/384 · 13,8 % | 48/53 · 90,6 % | 0,232 s | 2 | 0/384 |
| 148 | 51/384 · 13,3 % | 46/51 · 90,2 % | 0,216 s | 1 | 0/384 |

En 47 lecturas compartidas, tanto 142 como 148 acertaron 43. El 148 perdió seis lecturas, cinco correctas, y añadió cuatro, tres correctas. Frente al 136 se perdieron 34 lecturas. En 30 de ellas el motivo fue el margen de seguridad. Entre las mismas 51 admitidas por el 148, la corrección temporal anterior reajustada en desarrollo y el reloj nuevo acertaron 46. La diferencia de error medio frente al 142 fue −0,016 s, con intervalo descriptivo del 95 % de −0,058 a +0,020 s por remuestreo de manos. La mejora de error medio es incierta.

[Dictamen original](r149/Dictamen.json) · [Motivos de rechazo, relojes y comparación por mano](r149/Contraste.json) · [Seguimiento y ausencias](simulador/Ausencias.json)

## Qué enseñaron las cuatro reconstrucciones

La primera [revisión de Gemini Neon](r144/Neon.md) motivó aislar referencias y medir errores compartidos. El [ensayo de aislamiento](r145/Intervenciones.json) confirmó que cambiar una referencia excluida deja inalteradas las salidas de la rama correspondiente. Los modelos siguen compartiendo la anatomía registrada, el reposo interior y los artefactos del video.

En las 384 recuperaciones lentas del reto, la correlación de los errores terminales del halo y de la falange fue **0,966**. En las últimas tres ventanas el error medio de la fracción de recuperación fue de 4,22 puntos porcentuales con halo, 4,25 con falange, 4,12 con tejido solo, 4,15 con ambas referencias y 4,16 con la mezcla ponderada. La incertidumbre sí ordenó parte de la dificultad. El cuarto de menor incertidumbre presentó 2,9 puntos de error y el de mayor, 4,9. [Resultados ópticos](r149/Optica.json).

Al intercambiar las dos referencias entre versiones con y sin foco de la misma recuperación, el cambio medio de la mezcla fue −0,003 puntos porcentuales, con intervalo de −0,016 a +0,010. El resultado no permite atribuir una mejora al uso de referencias externas. [Intercambio](r149/Intercambio.json).

La [segunda revisión de Neon](r148/Neon.md) propuso desplazar a la vez las referencias y el tejido. Se aplicó una rampa cromática en los descriptores logarítmicos de los 768 videos del reto. La magnitud se derivó de la variación histórica de cada canal. Se conservó el desenlace y se evaluó la confirmación antes de fechar.

| Rampa | Recuperaciones aceptadas de 384 | Controles aceptados de 384 |
|---|---:|---:|
| Sin cambio | 51 | 0 |
| Sentido positivo | 13 | 0 |
| Sentido negativo | 123 | 1 |

La falsa confirmación fue la toma con movimiento de la mano 6900009, con guante y sin cruce. Es una prueba de sensibilidad de los descriptores, sin volver a renderizar los videos. Esos resultados no se suman al examen de MP4. [Registro de la perturbación](r149/Comun.json).

## Cuando la compresión borra la diferencia

En la segunda pareja del laboratorio, la mano 6900052 tiene un T90 de 6,015 s en una versión y se detiene en el 88,114 % en la otra. Sus MP4 del examen son idénticos. El 148 se abstuvo en ambas. Se codificaron de nuevo las señales de origen.

| Codificación | Fotogramas distintos de 444 | Recuperación terminal estimada en A y B | Decisión |
|---|---:|---:|---|
| CRF 27 | 0 | 89,21 % y 89,21 % | Dos abstenciones |
| CRF 18 | 181 | 92,07 % y 90,25 % | Dos abstenciones |
| RGB sin pérdida | 185 | 93,28 % y 89,97 % | Sólo A superó persistencia. Falló su margen final. |

Se muestra el mínimo estimado en las tres ventanas finales. En RGB sin pérdida se preserva exactamente la señal original de esta pareja. En CRF 18 el máximo diferencial se amplificó de 1 a 17 niveles. Preservar diferencias y reproducir fielmente el color son exigencias distintas. [Prueba de compresión](reto/Compresion.md) · [Relectura de las seis variantes](r149/Compresion.json).

## Réplica de 148-R · Hipótesis posterior

Tras observar el examen anterior, se formuló y [congeló una regla adicional](r148r/Hipotesis.md) antes de evaluar otras 96 manos. Sólo se reconsidera una abstención por margen si hay persistencia, corroboración del 136 y baja incertidumbre al retirar la pendiente lineal común de la luz. La corrección participa en la evaluación del riesgo. El tiempo sigue saliendo del reloj 148. El margen y el umbral de la variante son exploratorios.

| Lector | Cobertura de 384 recuperaciones | Aciertos y precisión | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|
| 85 | 53 · 13,8 % | 49/53 · 92,5 % | 0,193 s | 0 | 0/384 |
| 130 | 58 · 15,1 % | 56/58 · 96,6 % | 0,181 s | 0 | 0/384 |
| 136 | 78 · 20,3 % | 73/78 · 93,6 % | 0,209 s | 1 | 0/384 |
| 142 | 57 · 14,8 % | 52/57 · 91,2 % | 0,231 s | 1 | 0/384 |
| 148 | 55 · 14,3 % | 53/55 · 96,4 % | 0,188 s | 0 | 0/384 |
| 148-R | 63 · 16,4 % | 61/63 · 96,8 % | 0,195 s | 0 | 0/384 |

La réplica incorporó cuatro tomas sin seguimiento y una pareja idéntica. Las ocho lecturas adicionales fueron correctas en seis manos. Cinco fueron sin intervención añadida, dos con movimiento y una con movimiento y foco. No hubo ganancia con el foco aislado. La cobertura aumentó 2,08 puntos porcentuales frente al 148, con intervalo del 95 % de +0,52 a +3,91. El error medio aumentó 0,0065 s, con intervalo de −0,0059 a +0,0223. El criterio previo exigía que no aumentara. No se sustituye el 85.

El aumento frente a 142 en la réplica no se puede extrapolar a pacientes ni a otros tiempos de recuperación. El 136 conservó el mayor número de aciertos, con un error de al menos un segundo. Para la siguiente ronda priorizaría medir cuánto del cambio de iluminación se puede identificar antes de usarlo. Compararía la captura sin pérdida con varias compresiones y exigiría que la misma escena mantenga el veredicto ante cambios comunes de exposición, además del control de falsos.

[Auditoría de la réplica](r148r/Resultado.json) · [Banco independiente](replica/README.md) · [Verificación de las ocho lecturas y el par idéntico](r148r/Relectura.json). Para repetir la auditoría dentro del paquete se usa `python3.12 -B auditar_replica.py`.

## Recursos y reproducibilidad

Las seis NVIDIA L4 ejecutaron 36.000 pasos sobre el banco de desarrollo. Costo estimado con esperas de USD 0,49, acumulado de USD 19,12 desde el ciclo 77. No es el importe facturado. Se retiraron los recursos temporales y se restauraron los servicios y permisos. [Registro](Nube.json) · [Método de cómputo](nube/README.md).

Las 329 relecturas del examen desde MP4, incluidas todas las cifras del 142 y 148, reprodujeron las decisiones por lotes con diferencia temporal máxima de menos de un microsegundo en el mismo Mac. El paquete contiene 36 ejemplos del examen y las ocho lecturas adicionales, los pesos y las auditorías. La inferencia de videos propios requiere el repositorio y las dependencias anteriores. Sin validación clínica.
