# Capilar · Modelo actual de investigación

**674** es el lector de las exportaciones de Directa 570. **588B** sigue como referencia para dos luces por su balance global en la [comparación retrospectiva de siete bancos simulados](Comparacion588B.csv). El [selector](actual.py) identifica el modelo vigente y ejecuta su lector. El número de ciclo indica el orden de los experimentos.

## Política de promoción

En cada ronda se compara al candidato con el modelo actual en las mismas tomas. **Se promueve el candidato si la mejora global compensa claramente las pérdidas**, incluso cuando una métrica o un subgrupo empeoran un poco. Una falsa alarma nueva se investiga y se incluye en el balance. Cuando una ronda exige cero alarmas nuevas, la comparación por identidad es un requisito de promoción.

- Comparar aciertos con error absoluto menor de 0,5 s sobre todas las recuperaciones, cobertura de cifras, error en los casos medidos por ambos, falsos positivos totales y nuevos, anticipaciones y falsas prolongaciones cuando se estimen.
- Mostrar las diferencias por banco, duración y tipo de captura, con atención a los 6–8 s. Valorar magnitud, incertidumbre y repetición en otras familias. Un banco numeroso con tomas duplicadas puede dominar el promedio.
- Explicar qué gana y qué pierde el candidato y por qué el balance justifica la decisión. Si se promueve, actualizar el selector, la portada del proyecto y el registro de evidencia. Conservar los resultados anteriores y su protocolo original.

La aplicación del iPhone requiere un modelo compatible con sus entradas. La promoción experimental no instala software ni acredita exactitud clínica.

## Decisión entre 582, 588, 588B y 594

En los siete bancos de la serie 588 hay 2.096 recuperaciones, 11.864 controles sin cruce y 2.032 casos que cruzan después de 8 s. Cada fila representa el sistema con las señales de que dispone.

| Modelo | Aciertos | Error medio en recuperaciones con cifra | Falsos positivos | Anticipaciones |
|---|---:|---:|---:|---:|
| 582 | 285 | 0,088 s | 1.474 | 118 |
| 588 | 886 | 0,085 s | 369 | 0 |
| **588B** | **886** | **0,085 s** | **181** | **0** |
| 594 | 243 | 0,072 s | 1.232 | 100 |

588B conserva los aciertos de 588 y evita 188 falsos positivos. Una de las pruebas inspiró la corrección. En las dos réplicas posteriores, ambos acertaron 186 de 360 y los falsos bajaron de 173 a 89 de 1.992. Frente a 582, 588B introdujo 148 falsos en tomas antes rechazadas, aun cuando el total cayó de 1.474 a 181. La mejora en aciertos, falsos totales y anticipaciones justifica la promoción global.

[588B](../Ciclos584/README.md) usa dos iluminadores virtuales. Algunas familias tienen exactamente el mismo video pasivo para distintas causas. [594](../Ciclos590/README.md) trabaja con la señal pasiva y midió muchas menos recuperaciones. Su menor error condicionado a dar una cifra no basta para preferirlo globalmente. Estas pruebas estudian en parte la ventaja de los sensores. Queda abierta la comparación en grabaciones reales de iPhone.

## Revisión tras 596–600

Se mantiene 588B como referencia global. En las [cuatro series emparejadas](../Ciclos596/README.md), el nuevo 600 ganó 532 aciertos netos frente al profesor y su balance con tasas normalizadas fue mejor. También introdujo 547 falsas alarmas en controles que el profesor había rechazado y evitó 21. Con el número de controles del experimento, descontando una cifra errónea y dos puntos por cada falsa alarma o anticipación, el recuento favorece a 588B por 780 a 195.

En siete bancos históricos, 588B conserva más aciertos y evita miles de falsas alarmas frente a 600. Son pruebas deliberadas de ambigüedad con muchas señales pasivas duplicadas. En la serie Swift de 48 perfiles, 600 y el modo estricto sí consiguieron cifras donde 594 se abstenía. Los resultados se repiten en otros 32 perfiles. El modo estricto reduce mucho la cobertura y persisten falsos positivos al cambiar de simulador. Se conservan los [lectores experimentales](../Ciclos596/lector600.py) para evaluar exportaciones del iPhone. El selector general continúa apuntando a 588B.

## Decisión tras 602–607

Para la cámara del iPhone sin accesorios se elige **607**. En [cuatro pruebas sintéticas nuevas](../Ciclos602/README.md), frente a 600, la cobertura pasó de 34,5 % a 39,0 %. En los casos que ambos midieron el error absoluto medio bajó de 0,114 a 0,099 s. Se evitaron 211 falsas alarmas y aparecieron 47 nuevas. Bajo iluminación cambiante hubo cuatro alarmas más. Frente al candidato 606 se sacrificaron 68 aciertos a cambio de 52 alarmas menos. No se ha comprobado esta mejora en pacientes.

El selector usa 607 para el JSON de Directa 570 y 588B para el NPZ de dos luces. En los siete bancos históricos 588B mantiene una ventaja de 70 aciertos y evita 4.071 falsas alarmas netas frente a 607. [Comparación interactiva](../Ciclos602/Capilar607.html).

## Decisión tras 608–612

Se promueve [612R para Directa 570](../Ciclos608/README.md) tras la [confirmación independiente](../Ciclos608/Capilar612R.html). La versión 612 cometió una falsa alarma nueva bajo un cambio de iluminación en la prueba adicional. La revisión requiere retorno próximo al reposo en la cola para rescatar una abstención. En las nuevas familias se evitaron 26 alarmas de 607 y se añadieron cero. Los aciertos aumentaron de 1.446 a 1.482 en 4.160 llegadas y el error en casos comunes disminuyó de 0,115 a 0,087 s. La cobertura empeoró ligeramente en el extractor Swift y en el banco principal. Las pruebas son simuladas. El lector 588B sigue en uso para los registros de dos iluminadores modulados.

## Decisión tras 614–621

Se elige [621 para Directa 570](../Ciclos614/README.md). En esta ronda la petición de evitar nuevas falsas alarmas se incorporó a las reglas de selección. Una recuperación parcial compensada por la luz dejó fuera a 618 y 620 en la tercera evaluación, pese a sus buenos resultados globales. La última revisión exige también concordancia con el reposo observado para rescatar una toma. En la [confirmación final](../Ciclos614/Capilar621.html), con familias nuevas, 621 ganó 18 aciertos sobre 612R en condiciones ordinarias y 66 con ajuste local, sin nuevas alarmas ni anticipaciones en ninguno de los dos escenarios. Sobre 617S se acepta perder 0,0014 s en el error común ordinario a cambio de una mejora global. La cobertura en el tramo lento sigue limitada. El lector no está validado clínicamente.

## Decisión tras 623–629

Se elige [629 para Directa 570](../Ciclos623/README.md). Tras el falso positivo de 627 en una recuperación parcial disimulada por la luz se exigió concordancia entre la dirección del cambio observado y la del tejido reconstruido para recuperar abstenciones. En la [segunda evaluación](../Ciclos623/Capilar629.html) las cifras aumentaron en 32 y seis según el procesado. Los aciertos por debajo de 0,5 s aumentaron en 33 y 19. Se evitaron 11 y 16 falsas alarmas, sin nuevas alarmas ni anticipaciones. El error común ordinario subió 0,00045 s y con ajuste mejoró 0,01203 s. Las ganancias de cobertura se concentran en la simulación de dos luces ambientales. En el extractor Swift se acepta perder una lectura a cambio de dos falsas alarmas menos. La prueba es experimental y no acredita rendimiento en grabaciones clínicas.

## Decisión tras 630–636

Tras [descartar 633A en confirmación](../Ciclos630/Notas635.md), se evaluó una regla de corroboración fijada en un nuevo ciclo. **636** obtuvo el mejor balance en [dos réplicas nuevas](../Ciclos630/README.md) y no incorporó falsos positivos ni anticipaciones en ninguna de las seis comparaciones. Frente a 629, hubo 53, 44 y 23 aciertos netos más en las tres exposiciones de las mismas 4.096 familias. Con deriva cromática el error común bajó de 0,1412 a 0,1181 s. El beneficio de cobertura se concentró en escenas con mezcla de luces. En el tramo de 7,5 a 8 s con ajuste de cámara se perdieron cinco aciertos. No se probó una cámara física nueva. El lector de dos luces moduladas sigue siendo 588B.

## Decisión tras 637–643

Se adopta [641S para Directa 570](../Ciclos637/README.md). Se compararon seis alternativas con 636 en dos réplicas. Las tres que superaron la selección repitieron la prueba en otras dos réplicas, manteniendo el orden original. 641S encabezó ambas etapas. El lector solo puede informar T90 hasta 8 s desde la retirada indicada. Las tres redes extendidas estudian también los dos segundos posteriores para reconocer cruces tardíos.

En la confirmación se añadieron 70 cifras y se retiraron 15, incluidas 14 correctas. No hubo falsos positivos ni anticipaciones nuevos en las condiciones simuladas. Con deriva la cobertura siguió siendo baja. La mejora se concentró en familias con dos fuentes de iluminación ambiental. En la prueba del extractor Swift se conservó la cobertura, hubo una falsa alarma menos y el error medio aumentó unos 4 ms. [Balance por duración, cámara y origen](../Ciclos637/Balance643.csv).

## Ejecución

Desde la raíz de Capilar, la primera instrucción consulta la referencia. Los ejemplos requieren NumPy y PyTorch. En el último comando, 4000000 corresponde al instante de retirada en microsegundos del ejemplo. En otra grabación hay que usar su propia marca cameraUS.

```bash
python3 Research/ModeloActual/actual.py
python3 Research/ModeloActual/actual.py Research/Ciclos584/ejemplos/llega.npz
python3 -B Research/ModeloActual/actual.py Research/Ciclos590/ejemplos/par-identico.json --retirada-us 4000000
```

Con una exportación JSON se puede añadir `--guardar-componentes componentes.csv` para exportar la descomposición del contraste y `--guardar-color zonas.csv` para obtener la reconstrucción de 609. La opción `--guardar-luz-constante luz.csv` exporta 1.313 estimaciones de la red 654 con coordenadas de cada zona. Usar archivos nuevos.

## Ciclos 644–652 · Dos búsquedas para Directa 570

Se adopta [648S](../Ciclos644/README.md). La lectura usa un único JSON. Durante el entrenamiento, las redes compararon recuperaciones completas con escenas de la misma familia que imitaban el cambio de color. 648D ganó la primera selección y confirmación, pero se descartó al producir una anticipación en una segunda búsqueda con familias nuevas. 648S pasó los cuatro bancos de evaluación y los controles del extractor Swift. El criterio global y los vetos se fijaron antes de cada búsqueda.

En las [8.192 familias de la segunda búsqueda](../Ciclos644/Familias652.csv), la cobertura por exposición pasó de 28,00 % a 29,85 %. Hubo 456 aciertos netos adicionales a menos de medio segundo y se mantuvieron 906 falsos positivos y 99 anticipaciones sin identidades nuevas. En el grupo general, 4.027 cifras pasaron a 4.036 sobre 9.216 llegadas. Se ganaron cuatro familias antes sin lectura y el error común bajó de 0,1059 a 0,1042 s. En 7,5–8 s la cobertura no cambió. El error aumentó ligeramente en la cámara sin ajuste y en el extractor Swift. La mayor parte de la ganancia global procede de otras fuentes de luz. El aumento del grupo general es pequeño e incierto. Datos simulados sin validación clínica.

## Ciclos 653–659 · Color bajo luz constante

[657P](../Ciclos653/README.md) fue el único lector que superó los dos exámenes por identidad. La decisión usa una exportación JSON de Directa 570 con el sitio y la retirada identificados. Los resultados son experimentales y proceden de simulaciones. La aplicación del teléfono permanece igual.

En 24.576 exposiciones con T90 simulado hasta 8 s hubo 38 lecturas nuevas y 37 aciertos adicionales, con 944 falsos positivos y 117 anticipaciones, los mismos que con 648S. En el grupo general la cobertura aumentó 0,18 puntos porcentuales y el error absoluto medio sobre lecturas comunes bajó 0,00061 s. Cuatro familias más tuvieron alguna lectura acertada tras carecer de cifra. Cinco aciertos individuales anteriores pasaron a error en ese grupo. Los intervalos descriptivos del cambio de balance general incluyen cero. [Totales](../Ciclos653/Totales659.csv) · [Adopción](../Ciclos653/Adopcion659.json) · [Límites de la reconstrucción](../Ciclos653/Historico659.csv).

Se mantiene 609 para la exportación histórica de color. La reconstrucción de 654 mejoró el color de las llegadas, pero aumentó el error medio de la combinación de todos los escenarios, en especial sombras y reflejos.

## Ciclos 660–665 · Color residual y trayectorias alternativas

[663C](../Ciclos660/README.md) superó a 657P en selección y confirmación por identidad. Se mantiene la entrada Directa 570 con sitio y retirada identificados. En 9.216 llegadas generales simuladas sumó 16 lecturas correctas y 15 aciertos netos. El error común pasó de 0,10241 s a 0,10130 s. Persistieron 739 alarmas sobre 55.296 controles y 40 anticipaciones. Entre 6 y 8 s mejoró ligeramente el error y se mantuvo la cobertura. El avance total es pequeño. Queda pendiente la evaluación en grabaciones humanas independientes.

El selector permite exportar la reconstrucción adaptativa de las 13 zonas con `--guardar-fusion` y dos trayectorias hipotéticas con `--guardar-hipotesis`. [Balance por cámara](../Ciclos660/Balance665.csv) · [Control de errores por identidad](../Ciclos660/Capilar665.html) · [Análisis del residuo final](../Ciclos660/Residuo665.csv).


## Ciclos 666–674 · Corrección temporal condicionada por los mapas

El [lector 674](../Ciclos667/lector674.py) aplica a 663C una corrección máxima de 0,25 s usando el acuerdo entre las redes 668 y 669. Conserva el tiempo anterior en `T90_663C_s` y la diferencia en `correccion_s`. El modelo no emite una cifra cuando 663C se abstiene. Se mantienen las exportaciones históricas.

La [réplica](../Ciclos667/Replica674.csv) añadió 7 aciertos y perdió 3. El [balance conjunto](../Ciclos667/Conjunto674.csv) favorece a 674 por 17 aciertos y una reducción media de error de 5,26 ms. Los dos lectores conservan las mismas 321 falsas alarmas y 39 anticipaciones. La cobertura sigue en 3.069 de 11.520 llegadas. El [detalle por toma](../Ciclos667/Cambios674.csv) incluye los cambios de la marca informativa de cercanía a 8 s.

En el [examen con familias nuevas](../Ciclos667/Balance674.csv) hubo 13 aciertos adicionales, ocho de ellos de 6 a 8 s, sin retirar ningún acierto ni cambiar las falsas alarmas. La reducción media global fue de 0,00529 s. En otras luces aumentó el error medio en 0,00238 s sin pérdida de aciertos. La mejora se concentró en las condiciones de luz nueva. El [informe](../Ciclos667/README.md) detalla la heterogeneidad de los bancos, los experimentos descartados, las verificaciones y los límites de esta evaluación sintética.
