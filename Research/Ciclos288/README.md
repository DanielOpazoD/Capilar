# Capilar 288–292 · El color del pulpejo bajo dos referencias de luz

[Resultados por video](Tomas293.csv) · [Análisis completo](Resultado293.json) · [Decisión previa](Decision.md) · [Reproducción](Reproducir.md)

**Se mantiene Capilar 244 como referencia.** En 192 manos simuladas nuevas, el candidato 292 añadió cuatro cifras y las cuatro acertaron. También se abstuvo en el control con movimiento que engañó a 286. En el archivo histórico apareció un error de 1,83 s que cambia la categoría de ≥8 s a 7,08 s. La política se conserva en el laboratorio y la aplicación sigue sin cambios.

## Examen 293

Se generaron 1.536 videos con 768 recuperaciones de 6 a menos de 8 s y 768 controles sin cruce. Cada mano aporta una recuperación y una detención en cada una de cuatro escenas. Un acierto exige error absoluto inferior a 0,5 s. La precisión se calcula sobre las cifras válidas y la cobertura sobre todas las recuperaciones. Dar una cifra en un control o decidir antes del cruce programado cuenta como falso positivo. Fechar mal un cruce que ya ocurrió cuenta como error temporal.

| Banco | Lector | Cifras | Aciertos | Precisión | Cobertura | Error medio absoluto | Falsos positivos |
|---|---:|---:|---:|---:|---:|---:|---:|
| Examen | 244 | 99 | 93 | 93,94 % | 25,78 % | 0,2017 s | 0 |
| Examen | 292 | 102 | 96 | 94,12 % | 26,56 % | 0,2014 s | 0 |
| Confirmación | 244 | 75 | 72 | 96,00 % | 19,53 % | 0,1781 s | 0 |
| Confirmación | 292 | 76 | 73 | 96,05 % | 19,79 % | 0,1762 s | 0 |
| Ambos | 244 | 174 | 165 | 94,83 % | 22,66 % | 0,1915 s | 0 |
| Ambos | 286 | 181 | 170 | 93,92 % | 23,57 % | 0,1945 s | 0 |
| Ambos | 292 | 178 | 169 | 94,94 % | 23,18 % | 0,1906 s | 0 |

292 acertó **169 de 768 recuperaciones** (22,01 %), erró en nueve y se abstuvo en 590. Las fechas comunes con 244 son idénticas. La diferencia de error medio se debe a las cuatro altas. En 30.000 reponderaciones por mano, el intervalo central del 95 % del cambio de error abarcó de −0,0045 a +0,0019 s. No se puede concluir una mejora estable de precisión temporal.

El intervalo de 292 incluyó la referencia en 95/102 cifras del examen y 74/76 de confirmación. Su anchura mediana conjunta fue de 1,08 s. En 57 de 63 manos con alguna cifra quedaron cubiertas todas sus fechas. El objetivo de cobertura de intervalos fue del 90 % en cada banco. La calibración usó un cuantil más amplio, del 95 %, por mano en 167. El intervalo describe error temporal entre las cifras emitidas. No afirma que exista recuperación.

## Dónde sigue fallando

| Condición simulada | Cifras 292 / recuperaciones | Aciertos | Aciertos adicionales frente a 244 |
|---|---:|---:|---:|
| Contraste base | 20/384 | 16 | 2 |
| Contraste aumentado | 158/384 | 153 | 2 |
| Con guante | 79/368 | 77 | 0 |
| Sin guante | 99/400 | 92 | 4 |
| De 6 a <7 s | 98/384 | 95 | 4 |
| De 7 a <8 s | 80/384 | 74 | 0 |

Los cortes se solapan. Con contraste base la cobertura fue del 5,21 %, frente al 41,15 % con contraste aumentado. La exposición también cambia en el simulador y los grupos corresponden a manos distintas. Este contraste entre grupos no aísla una causa. Las cuatro altas fueron sin guante, dos en escenas limpias y dos con movimiento. El conjunto de manos con cifras creció de 60 a 63.

La [comparación por parejas](Separacion293.json) mide si el déficit óptico es menor en la recuperación que en el control emparejado. Cada empate cuenta medio punto. Con contraste base, la señal de verde respecto al rojo corregida por la falange ordenó bien el 73,0 % al T90, el 84,1 % un segundo después y el 88,0 % a los 9,5 s. Es un diagnóstico retrospectivo que conoce el instante simulado y dispone de dos tomas. El lector recibe una sola. La separación tardía merece estudiarse como evidencia de confirmación sin mover la fecha del cruce.

## Qué cambió en los cinco ciclos

1. **288** registró por separado el núcleo, un anillo, cuatro cuadrantes, el halo y tres regiones de falange sobre 150 puntos. Se ponderaron los canales según el registro y se excluyeron los valores recortados.
2. **289** entrenó dos modelos de árboles con 51 variables y 216.942 ventanas de 5.709 perfiles. Uno estima el cambio común con la mediana de la falange y el otro usa el halo. No se les proporciona un reloj absoluto. Las señales y el filtrado son retrospectivos.
3. **290** exige tres cuadrantes con cambio sostenido, dos tramos de 0,75 s y cruces concordantes para añadir una cifra. Los modelos comparten cámara y tejido. En desarrollo, en 5.550 de las 20.416 ventanas cercanas al umbral donde diferían menos de un punto porcentual, ambos quedaron del lado incorrecto. Son ventanas correlacionadas. La [auditoría](Auditoria293.json) también separa el soporte de color de la calidad del registro local. Las cuatro altas pasaron la comprobación adicional de seguimiento.
4. **291** conservó las fechas de 244, sustituyó el requisito regional para las ampliaciones y añadió una abstención por deriva cromática común. Las [variantes de desarrollo](Desarrollo291.json) muestran que quitar el requisito regional sin otras comprobaciones añadía seis falsas alarmas.
5. **292** integró la regla y los intervalos en el [lector experimental](lector292.py). El código y los pesos se fijaron en el [sello](Sello292.json) antes de ejecutar el examen. Se usa el T90 desde la primera retirada estimada y se decide a 9,9 s. El resultado visible se limita a ≥8 s. Una abstención no equivale a un relleno prolongado.

## Regresiones y controles

En 49 series de 33.984 videos históricos, 244 tuvo 3.603 cifras válidas, 3.343 aciertos, 21 errores de al menos un segundo y cinco falsos positivos. 292 tuvo 3.654 cifras, 3.385 aciertos, 22 errores grandes y los mismos cinco falsos positivos. De 53 altas acertó 44 y descartó dos aciertos anteriores. Conservó los 909 aciertos rápidos. El error medio histórico subió de 0,2022 a 0,2039 s.

En el control detenido de la pareja 303, las dos referencias dieron 6,07 y 6,01 s, ambas equivocadas. El desacuerdo con la propuesta de 7,08 s impidió emitir. La coincidencia mutua de los modelos habría sido engañosa.

### El límite de 8 s

En el historial, 244 asignó una fecha menor de 8 s a 12 recuperaciones que alcanzaron el umbral a los 8 s o después. En 292 fueron 15. Un análisis exploratorio posterior comprobó qué pasaría si se descartara toda cifra adicional cuyo intervalo alcanzara los 8 s. Habría evitado los tres nuevos errores de categoría a costa de retener 22 cifras, entre ellas 18 aciertos. Las cuatro altas de las manos nuevas se habrían conservado. El examen 293 solo incluye tiempos de referencia inferiores a 8 s y por ello no comprueba esta posible protección. Se requiere otra prueba que incluya ambos lados del límite.

### Pruebas de iluminación

Se recodificaron 96 videos de 12 manos de la confirmación de 287 en tres condiciones. Cada condición contiene 48 controles detenidos y 48 recuperaciones. Las 288 copias son pruebas de estrés separadas. El cambio global sube progresivamente el rojo y baja el verde hasta un 4 %. La variante local atenúa ese mismo cambio hacia los bordes de la imagen.

| Condición | Falsos positivos 244 | Falsos positivos 292 | Cifras en recuperaciones 292 | Aciertos 292 |
|---|---:|---:|---:|---:|
| Recodificación neutra | 0 | 0 | 2 | 2 |
| Cambio global | 8 | 0 | 0 | 0 |
| Cambio localizado | 3 | 2 | 4 | 0 |

La protección global actuó por abstención. También importa que la recodificación neutra haya cambiado dos decisiones frente a los originales, en los que 292 no emitió ninguna cifra. Los dos falsos positivos residuales se concentraron en la misma mano, 22400011, con y sin movimiento. Las referencias no detectaron el cambio cromático opuesto entre canales. Ambos errores ya ocurrían en 244. La regla fijada exigía cero en estos controles.

### Comprobaciones

Se verificaron las huellas de los 1.536 MP4 y la separación de manos y claves respecto del historial. La [relectura directa de 28 videos](Paridad293.json) reprodujo las decisiones por matriz con diferencia máxima inferior a 0,000001 s. La [auditoría](Auditoria293.json) distingue el apoyo anatómico del color utilizable. Exigir seguimiento local fuerte en tres cuadrantes en todas las cifras habría retirado 72, entre ellas 70 aciertos. La comprobación queda como diagnóstico.

## Alcance

Se usó el entorno científico local en el Mac, incluidas las redes previas de Capilar. No se usaron GPU de Google Cloud ni se generó gasto nuevo en la nube en esta ronda. La reserva 2.1.5 quedó fuera. Los datos provienen del simulador. La generalización a pacientes y la superioridad frente al conteo humano quedan sin establecer.
