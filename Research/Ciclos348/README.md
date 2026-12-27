# Capilar 348–352 · Separar intensidad y tiempo

**El lector combinado redujo el error absoluto medio un 28,5 % a igual cobertura en simulación.** Sigue siendo experimental. Lo conservaría como comparador en paralelo con 334R. La ganancia de aciertos se concentró en el examen y en la réplica hubo empate. Ninguna alternativa cumplió todas las condiciones del [plan previo](Plan.md). El lector de referencia sigue siendo 334R.

[Abrir el laboratorio](Capilar352.html) · [Reproducir el análisis](Reproducir.md) · [Ver las alarmas por video](Alarmas352.csv)

## Qué se cuenta

El T90 es la duración desde el inicio de la retirada del operador hasta que el déficit ponderado programado en el simulador cae al 10 % o menos. En la inferencia se detecta la retirada a partir de las imágenes. La observación dura hasta diez segundos tras la retirada. La salida experimental agrupa las duraciones a partir de ocho segundos. El tiempo interno sin tope se usa exclusivamente para examinar el error. El análisis requiere el video completo.

Un **acierto útil** exige que la recuperación haya cruzado a tiempo, que el error absoluto sea menor de 0,5 s y que se acierte la categoría respecto a 8 s. El denominador incluye abstenciones. La cobertura cuenta lecturas sobre recuperaciones que alcanzaron el cruce, incluidas las de categoría incierta o incorrecta. Los falsos positivos son lecturas en controles o anticipaciones. Se contabilizan aparte las clasificaciones equivocadas respecto a 8 s. Una alarma nueva sigue contando aunque se retire otra.

## Resultado en las 100 manos nuevas

| Lector | Lecturas de 400 | Aciertos útiles | Error medio absoluto | Errores ≥1 s | Falsos positivos de 300 | Lado equivocado |
|---|---:|---:|---:|---:|---:|---:|
| 334R | 138 (34,5 %) | 47 | 0,910 s | 51 | 31 | 7 |
| Mezcla protegida | 138 (34,5 %) | 66 | 0,651 s | 27 | 31 | 7 |
| Filtro | 100 (25,0 %) | 53 | 0,569 s | 15 | 7 | 7 |
| Ampliación | 143 (35,8 %) | 68 | 0,654 s | 28 | 32 | 7 |

La mezcla ajustó 99 de las 138 lecturas. Ganó 29 aciertos y perdió 10. Corrigió 28 errores de al menos un segundo y generó cuatro nuevos. El sesgo medio pasó de −0,893 a −0,243 s. Con 10.000 remuestreos por mano, el 95 % central del cambio fue de +4 a +35 aciertos y de −0,392 a −0,115 s de error medio. Este intervalo mide variación dentro del simulador.

La mezcla conserva las admisiones, la marca de auditoría y la categoría de 334R por diseño. De ahí que conserve las 31 alarmas previas, repartidas entre 27 manos. Las 31 pertenecen a controles detenidos, 25 entre 89 % y 89,9 %. Los 100 controles nulos quedaron sin lectura. No hubo anticipaciones en esta evaluación. La ampliación admitió cinco recuperaciones más, aportó dos aciertos útiles adicionales y aceptó erróneamente una detención al 89,9 % con rebote de luz. Se descarta. El filtro eliminó 24 alarmas, con un coste de 38 lecturas sobre recuperaciones y 13 aciertos netos respecto de la mezcla.

| Grupo | Recuperaciones | Lecturas comunes | Aciertos 334R → mezcla | Error medio 334R → mezcla |
|---|---:|---:|---:|---:|
| Examen | 240 | 104 | 30 → 49 | 0,970 → 0,697 s |
| Réplica | 160 | 34 | 17 → 17 | 0,726 → 0,510 s |
| Intensidad 1× | 200 | 40 | 15 → 24 | 0,962 → 0,608 s |
| Intensidad 3,25× | 200 | 98 | 32 → 42 | 0,889 → 0,668 s |
| Menos de 3 s | 62 | 42 | 31 → 32 | 0,384 → 0,382 s |
| De 3 a menos de 6 s | 122 | 56 | 10 → 21 | 0,977 → 0,704 s |
| De 6 a menos de 7,5 s | 84 | 22 | 5 → 10 | 1,182 → 0,742 s |
| De 7,5 a menos de 8 s | 58 | 9 | 1 → 3 | 1,410 → 0,893 s |
| Desde 8 s | 74 | 9 | 0 → 0 | 1,785 → 1,110 s |
| Regresión histórica, separada | 280 | 77 | 34 → 41 | 1,069 → 0,691 s |

Los cortes por banco, intensidad y tiempo describen los mismos videos. En las 216 recuperaciones a partir de seis segundos solo se obtuvieron 40 lecturas. El error bajó de 1,369 a 0,859 s y los aciertos pasaron de 6 a 13. En el extremo ≥8 s hubo 65 abstenciones, siete lecturas por debajo de ocho y dos inciertas. Proteger la categoría también protege errores previos. La evidencia actual es insuficiente para confiar en la categoría prolongada.

En la réplica, dos casos ganados y dos perdidos dejaron el total igual. En los 660 videos históricos de regresión, la mezcla conservó las 50 falsas alarmas y los cuatro errores de categoría de 334R. Las 850 películas del selector son datos de desarrollo y quedan fuera de todas estas cifras.

## Qué aprendió el reloj y qué sigue fallando

**348.** Se cruzaron tiempo e intensidad en 400 manos simuladas. Cada mano aportó cuatro recuperaciones, dos detenciones y un control nulo. Se asignaron 240 manos a entrenamiento, 60 a calibración, 60 a examen y 40 a réplica. La [auditoría](Auditoria348.json) comprobó las identidades y 800 comparaciones de los fotogramas iniciales. En entrenamiento tres archivos carecían de seguimiento suficiente y dos tenían etiquetas incompatibles con idéntica entrada. Quedaron 1.675 ejemplos con peso en el ajuste. En la calibración hubo 417 perfiles de 420.

**349.** Se agruparon 127 puntos del pulpejo en 13 zonas. En cada una se estimó la amplitud temprana con cuatro ventanas entre 0,50 y 1,25 s. La escala incluye ruido para evitar que una zona casi sin señal domine al normalizar. La corrección de la luz aprovecha las referencias exterior y de falange de 342. La señal se resume en 38 ventanas con 33 variables más la coordenada temporal.

**350.** Se entrenaron 15 redes temporales, cinco variantes con tres semillas comunes. La pérdida emparejada penaliza que cambie el tiempo si solo varía la intensidad y que se ignore un cambio temporal real. La rama física usa el error de ajustar 13 formas exponenciales o de Hill con amplitud positiva libre por zona, origen fijo y 38 tiempos candidatos. El conjunto fijado incluye las seis redes de las ramas pareada y física. La linealización aproximada es exploratoria. El [diseño previo](Decision.md) especifica qué candidatos entran en la decisión.

| Reloj interno | Error del T90 | Cambio absoluto al intensificar | Error al cambiar el tiempo | Dirección acertada |
|---|---:|---:|---:|---:|
| 346 congelado | 1,188 s | 1,356 s | 0,809 s | 97,5 % |
| Escala fija reentrenada | 0,807 s | 0,657 s | 0,652 s | 96,5 % |
| Forma local | 0,855 s | 0,688 s | 0,656 s | 97,5 % |
| Pareada | 0,880 s | 0,651 s | 0,577 s | 97,5 % |
| Física | 0,861 s | 0,637 s | 0,581 s | 98,0 % |
| Conjunto 350 | 0,869 s | 0,640 s | 0,578 s | 98,0 % |
| Potencia 2,2 exploratoria | 1,098 s | 0,881 s | 0,776 s | 87,4 % |
| Constante de 5 s | 2,106 s | 0,000 s | 1,616 s | 0,0 % |

Se analizan 396 recuperaciones en 99 manos con seguimiento en las cuatro tomas, independientemente de que el lector se atreva a dar un tiempo. La deriva absoluta cayó un 52,8 %. El reloj 350 acertó el sentido del cambio temporal en 194 de 198 pares. La pendiente ideal del tiempo predicho frente al real es 1. Fue 0,74 a intensidad nominal y 0,87 a intensidad alta. Persiste una tendencia a comprimir el rango de duraciones. La red de escala fija reentrenada obtuvo el menor error temporal global. El entrenamiento con varias intensidades parece explicar buena parte del avance. La comparación con 346 también cambia la representación y las tareas, por lo que no permite aislar cuánto corresponde a cada componente.

**351.** El [selector](Confianza351.json) usó 111 lecturas con soporte procedentes de 37 de las 50 manos del archivo de desarrollo. La validación cruzada por mano prefirió una regresión robusta con penalización 30 frente a otros dos ajustes y tres combinaciones constantes. La red ordenó por encima a la recuperación completa frente a su detención en 191 de 199 pares de prueba. En uso individual nunca se dispone de la otra versión de la mano. En las 262 recuperaciones sin lectura de 334R, dos carecían de perfil, 63 de respaldo, 49 de calidad suficiente y 143 no superaron el límite de evidencia. Las cinco restantes corresponden a las admisiones nuevas de la variante descartada.

**352.** El [sello](Sello352.json) fijó pesos, código y umbrales antes de unir las decisiones con las etiquetas. En ambos bancos hubo menor error interno, menor error del cambio temporal, reducción de la deriva a menos de la mitad y más de 80 % de aciertos de dirección. La decisión final falló el criterio de aumentar los aciertos en cada banco. Los 16 videos de la [comprobación individual](Paridad352.json) coincidieron con el lote en sus decisiones. La diferencia temporal máxima fue inferior a una millonésima de segundo.

## Tres pruebas que cambian la interpretación

1. **El color y el déficit programado tienen cruces diferentes.** El [control ideal](Optica348.csv) excluye cámara, ruido y movimiento. La diferencia verde menos rojo fue invariable en las 200 parejas al multiplicar el contraste por 3,25, pero se adelantó en promedio 0,535 s. El logaritmo del cociente verde/rojo tuvo solo 0,062 s de error a intensidad nominal. A intensidad alta se retrasó 0,680 s respecto de la nominal entre las 184 parejas completas. En otras 16 no cruzó en diez segundos. El recorte digital no explica esta diferencia. La transformación óptica simulada puede introducir sesgo antes de cualquier red.
2. **Dos desenlaces pueden dejar el mismo archivo.** En [una mano de entrenamiento](Caso348.json) el T90 fue de 9,53 s en una variante y la otra se detuvo en 89,5 %. Las entradas al codificador diferían en 22 fotogramas desde los 9,30 s, con un máximo de dos niveles RGB por canal. En H.264 con CRF 25 los dos archivos eran idénticos byte a byte. Se regeneró el caso y se repitió con seis ajustes. A CRF 0, 14, 19, 22, 25 y 28 quedaron respectivamente 22, 21, 20, 13, 0 y 11 fotogramas distintos después de decodificar. El conteo no mide cuánta información fisiológica queda. Este caso documenta una ambigüedad posible en el generador y codificador empleados.
3. **Una corrección puede empeorar una buena lectura.** Después del examen se repitieron las [16 manos con iluminación inversa](SinRampa352.csv) suprimiendo solo la ganancia añadida. Se verificó igualdad del RGB previo a la cámara, tiempos, movimiento programado y compresión. Con ambas luces hubo seguimiento en las mismas 62 de 64 recuperaciones. El error interno de 350 bajó de 1,265 a 0,736 s al quitar la deriva. Las lecturas admitidas pasaron de cero a 16, sin alarmas entre 48 controles en ambas condiciones. En esas 16 lecturas, 334R obtuvo 14 aciertos y 0,230 s de error. La mezcla obtuvo 10 y 0,429 s. Este diagnóstico posterior muestra una interacción con la iluminación. No se usó para reajustar el candidato ni se sumó a los resultados de confirmación.

## Siguiente experimento

La siguiente comparación debería medir si la **corrección prevista gana frente a dejar intacto 334R**. Para ello conviene cruzar en las mismas manos la iluminación estable, la deriva en ambos sentidos y el rebote. Separaría el aprendizaje de admisión del ajuste del tiempo, con un objetivo específico de reconocer detenciones y una categoría ≥8 s evaluada por separado. Conservaría la red de escala fija como competidora y reservaría cámaras y familias de recuperación nuevas. La prueba real de mayor valor es comparar una captura directa del iPhone con el archivo comprimido de la misma maniobra, con autorización y una referencia temporal independiente.

## Alcance

Los resultados proceden del mismo generador con dos familias cinéticas y condiciones de luz y compresión separadas del entrenamiento de esta serie. Se inspeccionó la óptica ideal de las manos de prueba antes de añadir la rama lineal exploratoria, que quedó fuera del lector. Las manos independientes dentro del generador no equivalen a personas ni a cámaras independientes. El MOV real breve disponible dio «sin retirada» en el seguimiento y ambos lectores se abstuvieron. No se incorporó una nueva captura directa de iPhone. La reserva 2.1.5 y el motor Swift permanecieron intactos. No hay validación clínica ni comparación con humanos en estos resultados.

El trabajo se ejecutó localmente en CPU, sin lanzar GPU de Google Cloud. Se consultó a Gemini Neon con esfuerzo xhigh sobre sensibilidad y sesgo por regresión a la media. La consulta a Claude con identificador Opus 5.6 y esfuerzo máximo sugirió comprobar el color ideal y ajustar una amplitud libre. El cliente también avisó que no reconocía ese identificador, por lo que la versión efectiva de Claude queda sin confirmar. Ambas consultas usaron un resumen técnico sin videos ni datos personales.
