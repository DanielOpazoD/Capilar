# Capilar 45 · ¿Se detuvo justo antes del 90 %?

**16 de diciembre de 2026.** Conservo 45E como experimento. En su prueba final, confirmó seis cruces más que 44. Los dos lectores sumaron nueve falsos positivos, aunque uno de los nueve de 44 fue un cierre prematuro en una recuperación que después sí cruzaba. En videos que nunca llegaron al umbral, los falsos aumentaron de ocho a nueve. El error medio y la demora también empeoraron. Las aplicaciones de Mac y iPhone conservan su motor.

La ronda generó **1.728 videos de 672 manos simuladas**. Cada política se compara solo en las series que no había utilizado para desarrollarse. El lector cuenta desde que el operador empieza a retirar el dedo hasta que el pulpejo recupera el 90 % del color. Puede necesitar varios segundos más para confirmar ese instante. Todos los resultados son de simulación y carecen de validación clínica.

## Examen final de la frontera

Se probaron los lectores en los mismos 384 videos de 192 manos nuevas. En cada pareja un pulpejo se detiene al 88 o 89 % y el otro al 90 o 91 %. Se mide cada archivo por separado. El lector desconoce a qué grupo pertenece el video.

| Indicador | Capilar 44 | Capilar 45E |
|---|---:|---:|
| Cifras confirmadas tras el cruce | 13 de 192 | 19 de 192 |
| Cobertura | 6,8 % | 9,9 % |
| Cifras con error inferior a 0,50 s | 2 | 4 |
| Error absoluto medio entre cifras válidas | 1,59 s | 2,14 s |
| Error medio en las cinco tomas comunes | 1,19 s | 1,29 s |
| Falsos al detenerse en 88 % | 2 de 96 | 2 de 96 |
| Falsos al detenerse en 89 % | 6 de 96 | 7 de 96 |
| Cierres prematuros en casos con cruce posterior | 1 | 0 |
| Falsos positivos totales | 9 | 9 |
| Cifras correctamente confirmadas con menos de 5 s extra | 7 | 2 |
| Espera mediana después del T90 real | 4,93 s | 9,75 s |

**La cifra de cobertura no equivale a precisión.** De las 19 cifras de 45E confirmadas después del cruce, cuatro tuvieron menos de medio segundo de error, 14 se desviaron al menos un segundo y cinco se desviaron tres o más. Solo una de las cuatro acertadas se obtuvo con menos de 5 s adicionales. La banda descriptiva incluyó el tiempo verdadero en 18 de 19, pero su ancho mediano fue de 11,11 s.

El aumento observado de cobertura fue de 3,13 puntos porcentuales. El intervalo de remuestreo por mano del 95 % va de −1,56 a +7,81 puntos. 45E ganó 14 lecturas y perdió ocho. Los nueve falsos de cada lector tampoco son los mismos. Se corrigieron seis, aparecieron seis y se compartieron tres. El empate en el total no demuestra que el riesgo se mantenga en otros videos.

| Subgrupo final | 44 | 45E |
|---|---:|---:|
| Confirma una detención exactamente en 90 % | 3 de 96 | 7 de 96 |
| Confirma una detención en 91 % | 10 de 96 | 12 de 96 |
| Confirma con guante | 5 de 89 | 7 de 89 |
| Confirma sin guante | 8 de 103 | 12 de 103 |
| Confirma con T90 mayor de 18 s | 1 de 84 | 4 de 84 |

Cuando se detienen exactamente en 90 %, solo dos cifras de 45E quedan a menos de 0,50 s. En las 84 recuperaciones de más de 18 s ninguna de las cuatro cifras alcanza esa precisión. Hubo cuatro falsos con guante y cinco sin guante para cada lector contando las anticipaciones.

### La comparación que exige distinguir un punto porcentual

| Parejas con el mismo pulpejo | Resueltas por 44 | Resueltas por 45E |
|---|---:|---:|
| 88 % frente a 90 % | 2 de 48 | 4 de 48 |
| 89 % frente a 90 % | 0 de 48 | 1 de 48 |
| Ambas combinaciones | 2 de 96 | 5 de 96 |

Una pareja resuelta exige emitir una cifra después del cruce verdadero y abstenerse en el otro video. En las 48 parejas de 89 % frente a 90 %, 45E distinguió una, emitió en ambas tomas de otra, tomó la decisión inversa en una y se abstuvo en ambas tomas de las 45 restantes. En el conjunto de 192 parejas, incluyendo las que llegan al 91 %, resolvió 12, dio cifra en ambas tomas de siete, invirtió la decisión en dos y se abstuvo doblemente en 171.

El panel incluye los archivos que corresponden a una decisión acertada, una inversa y una doble emisión. Por ejemplo, en la mano 1455181, 45E descartó el 89 % y midió el 90 % con aproximadamente 0,01 s de error. En la 1455003 hizo lo contrario. Estos ejemplos ilustran los resultados del simulador.

## Las tres pruebas de 45D

El filtro D comprueba la persistencia de la huella de presión después de sustraer cambios de luz comunes al pulpejo y la falange. Se congeló antes de examinar las primeras 96 parejas. Luego se repitió en dos series nuevas, con 192 parejas cada una. La última también es el examen independiente de 45E.

| Serie | Cruces de 44 | Cruces de 45D | Falsos de 44 | Falsos de 45D |
|---|---:|---:|---:|---:|
| Primeras 96 parejas | 12 | 15 | 9 | 5 |
| Réplica de 192 | 21 | 15 | 18 | 5 |
| Últimas 192 | 13 | 14 | 9 | 7 |
| Total de 480 | 46 | 44 | 36 | 17 |

45D resolvió 30 parejas frente a 22 de 44 y produjo ocho cifras a menos de medio segundo frente a cinco. Eliminó 25 falsos previos y añadió seis nuevos. Su error medio subió de 1,72 a 2,14 s y solo confirmó ocho casos antes de los 5 s adicionales, frente a 23 de 44. Quitar la comprobación de huella produjo 79 cierres válidos con 39 falsos. La mejora de especificidad de D tiene un coste de cobertura.

## Examen general de la política original

Los cuatro videos de cada mano simulan una recuperación continua, una detención en 88–89 %, una detención en 90–91 % y una reanudación o un control sin blanqueamiento. En las 192 manos hay 480 cruces y 288 videos sin cruce. Las 768 grabaciones incluyen dos o tres dedos. Los tiempos con recuperación continua van de 10 a 24 s.

| Indicador | 44 | 45 |
|---|---:|---:|
| Cifras confirmadas tras el T90 | 60 de 480 | 105 de 480 |
| Cobertura | 12,5 % | 21,9 % |
| Aciertos con error inferior a 0,50 s | 5 | 13 |
| Error absoluto medio en las cifras válidas | 2,21 s | 2,67 s |
| Error medio en las mismas 39 tomas | 2,12 s | 2,09 s |
| Cifras sin cruce | 9 | 4 |
| Cierres prematuros | 2 | 0 |
| Falsos positivos totales | 11 | 4 |
| Cifras con menos de 5 s adicionales | 34 | 23 |
| Cifras con hasta 10 s adicionales | 55 | 73 |
| Espera mediana tras el T90 | 4,70 s | 7,95 s |

La diferencia de cobertura frente a 44 fue de +9,38 puntos porcentuales, con un intervalo descriptivo del 95 % de +4,81 a +13,96 al remuestrear manos. Se incorporaron 66 lecturas y se perdieron 21. El error promedio en las tomas comunes apenas cambió. Los casos añadidos fueron más difíciles. Se eliminaron nueve falsos anteriores y aparecieron dos nuevos. Los cuatro restantes se detuvieron al 89 %. En la segunda serie con guante hubo dos falsos donde 44 no tuvo ninguno. Un menor total no garantiza que cada situación mejore.

| Trayectoria | 44 | 45 |
|---|---:|---:|
| Continua | 31 de 192 | 67 de 192 |
| Pausa y reanudación | 12 de 96 | 26 de 96 |
| Meseta en 90–91 % | 17 de 192 | 12 de 192 |

El primer aumento de cobertura se concentró en los videos que siguieron recuperando color. Ante las pausas, 45 confirmó el cruce más tarde y estimó su fecha demasiado pronto. En este grupo el error medio fue de 4,77 s y ninguna de sus 26 cifras tuvo error inferior a 0,50 s. Por eso se evaluaron las correcciones B y C y se diseñaron pruebas adicionales específicas para las mesetas.

## ¿Cuánto ayuda el reloj de 45B?

Solo se usa la segunda serie general de 384 videos. Los del primer banco sirvieron para desarrollar este reloj.

| Lector | Confirmaciones sobre 240 | Error inferior a 0,50 s | Error medio | Falsos |
|---|---:|---:|---:|---:|
| 44 | 23 | 2 | 2,32 s | 3 |
| 45 | 52 | 5 | 2,46 s | 3 |
| 45B | 52 | 13 | 2,00 s | 3 |
| 45C | 53 | 13 | 2,07 s | 3 |

45B conserva los mismos instantes de confirmación que 45. La diferencia de error absoluto medio fue de −0,47 s, con intervalo descriptivo del 95 % de −0,70 a −0,23 s. En las 52 cifras el control con solo dos tiempos logró 11 aciertos y un error medio de 2,07 s. Los rasgos ópticos con el desacuerdo de relojes consiguieron 13 y 2,00 s. Añadir los dos tiempos explícitos apenas aportó más. La variante C sumó una cifra y ningún acierto adicional.

En 73 parejas de frontera de la serie gradual se pudieron contrastar las señales en una visita común tardía. El indicador de 45 ordenó correctamente 61 y el contraste entrenado de C ordenó 64. El resto de las 96 parejas no entró en ese cálculo. Una clasificación relativa acertada entre dos ejemplos conocidos no permite saber si un solo video pasó el 90 %.

## Controles históricos

En 540 videos breves de la ronda 44 había 180 cruces. Se pasó de 27 a 28 lecturas y se mantuvieron 19 aciertos y cero falsos positivos. El error medio aumentó de 0,386 a 0,427 s. En el banco de calibración con duraciones mixtas se pasó de 66 a 92 confirmaciones de 330, de 19 a 24 aciertos y de 7 a 2 falsos, con error medio de 1,35 a 1,59 s. Son controles de desarrollo y regresión.

## Auditoría y decisión

- En 960 comparaciones de parejas se verificaron 516.904 cuadros comunes. El lector principal tomó las mismas decisiones hasta que se separaron las trayectorias.
- Se reabrieron 381 emisiones de los distintos candidatos. Este recuento incluye lecturas del mismo archivo por varios motores. Se reprodujeron las 381 al volver a leer el MP4, al cortarlo físicamente en la confirmación y al sustituir los fotogramas posteriores por blanco. La diferencia máxima de T90 fue inferior a 0,000002 s.
- En las 381 emisiones, la posición inicial medida pertenecía al dedo objetivo según el simulador. Esto incluye todos los falsos de 45E. La prueba no excluye errores dentro del pulpejo ni demuestra que el área observada se conserve en videos de personas.
- Fable 5.2 con esfuerzo máximo recomendó diferenciar el momento medido del instante de confirmación y comprobar la huella de color. Gemini Neon con esfuerzo máximo propuso las parejas con prefijos iguales, el contraste espacial de rango uno y las particiones por mano. Se incorporaron esas ideas y se contrastaron con sus alternativas. Las decisiones y los resultados son del laboratorio local.

**Conclusión.** Separar la retirada, el cambio de tejido y la confirmación mejora algunos escenarios. Falta una referencia de color suficientemente precisa para distinguir de forma fiable un 89 % de un 90 % con una sola grabación. El siguiente experimento de mayor valor es filmar el mismo pulpejo con iluminación controlada y una referencia óptica sincronizada independiente. Conviene conservar los casos difíciles y comparar la estimación a 3, 5 y 10 s de seguimiento, antes de trasladar los cambios al teléfono.

[Método y reproducción](Metodo45.md) · [Resultados completos](datos/Resultados45.json) · [Protocolo inicial](Protocolo.md) · [Reloj B](PlanB.md) · [Doble comprobación](PlanD.md) · [Ensayo final](Final.md)
