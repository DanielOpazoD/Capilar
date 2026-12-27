# Capilar 614–619 · Cuando cambia el color de la cámara

[Visor de 618](Capilar618.html) · [Tabla por duración](Resumen618.csv) · [Resultados e intervalos](Resultados618.json) · [Confirmación](Resumen619.csv) · [Selector](../ModeloActual/actual.py)

## Pregunta y alcance

¿Se mantiene la lectura cuando la cámara modifica la imagen y el pulpejo sigue exactamente la misma trayectoria? Comparamos dos procesamientos de una misma escena, incluidas recuperaciones incompletas que se parecen a una completa. La hipótesis es que la distribución del contraste y su evolución ayudan a distinguir esas situaciones.

El primer movimiento de retirada y la localización del tejido vienen dados. El objetivo es el primer paso del 90 % **programado en el tejido**, entre 0 y 8 s. Se analizan retrospectivamente 10 s desde la retirada. El lector puede abstenerse sin clasificar el caso como prolongado. La cobertura es la proporción de recuperaciones con T90 de hasta 8 s que reciben cifra, incluyendo en el denominador las rechazadas por el extractor. Se cuenta como acierto un error menor de 0,50 s. El CSV también conserva el margen flexible de 601, el mayor de 0,50 s y 10 % del T90 de referencia.

Las falsas alarmas son cifras en controles sin T90 del tejido. Los cruces posteriores a 8 s fechados dentro de la ventana se cuentan aparte como anticipaciones. «Nuevas» compara las mismas tomas contra 612R. Puede disminuir el total y aun así introducir falsas alarmas. Los umbrales se fijaron en el [plan](Plan.md) y el [criterio de 617](Criterio617.md) antes de evaluar 618. Todas las secuencias son sintéticas. Las familias son nuevas, los generadores tienen antecedentes comunes con el entrenamiento. No hubo evaluación en pacientes ni uso de la reserva 2.1.5.

## Qué aprendió 618

1. **614** proyecta el contraste y la textura de 13 zonas y ocho testigos en 96 variables por instante. Incorpora gradientes radiales, orientación aparente, cambios de forma y concordancia espacial. No se estima profundidad métrica.
2. **615** aprende una distribución temporal del cruce, la fase del tejido, su contraste medio R/G bajo iluminación fija y la evidencia de recuperación completa, parcial compensada o tardía. La reconstrucción por zona que se exporta en CSV sigue siendo la de la red 609. Los tres relojes espaciales de 615 comparten la misma señal de cámara.
3. **616** combina las discrepancias de esos relojes y 612R mediante una regresión robusta limitada a ±0,25 s y ordena la evidencia con una regresión logística. Para ajustar se reutilizaron las seis series de 612 ya abiertas y para comprobar márgenes las cuatro de 612R. [Resultados de desarrollo](Desarrollo617.json).
4. **617** conserva el control de calidad inicial. Estudia por separado corregir tiempos, retirar lecturas poco defendibles y rescatar algunas abstenciones con acuerdo de varios indicadores. La dispersión entre redes describe desacuerdo interno. No es un intervalo clínico.
5. **618** compara los lectores en 3.584 familias con 29.216 secuencias. Incluye 1.568 tomas simuladas que pasaron por el extractor Swift, de las que 27 fallaron al entrar. El reto adicional de cámara vuelve a procesar 12.288 de las secuencias y queda fuera del total.

Se entrenaron cuatro redes con cuatro NVIDIA L4 en Google Cloud. Las redes 0 y 1 compartieron muestras e inicialización para aislar el efecto de las entradas espaciales. Las redes 2 y 3 usaron otras muestras y pérdidas. En total fueron 18.432 familias de entrenamiento, 147.456 secuencias diferentes y 5.222.400 presentaciones con repetición. Se envió código de simulación. Los datos se generaron en los trabajadores. El [registro de ejecución](nube/Nube.json) estima unos 0,29 USD con espera para este ciclo, pendiente de la factura real. Se verificó la [retirada de los recursos temporales](nube/Restauracion.json).

## Primera evaluación

| Lector | Cifras de 3.840 | Aciertos | Error medio con cifra | FP de 21.792 | FP nuevos | Anticipaciones de 3.584 | U2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 612R | 1.395 | 1.382 | 0,0855 s | 220 | 0 | 8 | 33,19 |
| 617T, solo reloj | 1.395 | 1.387 | 0,0714 s | 220 | 0 | 8 | 33,45 |
| 617S, añade veto | 1.388 | 1.381 | 0,0707 s | 204 | 0 | 6 | 33,57 |
| **618, rescate selectivo** | **1.437** | **1.430** | **0,0692 s** | **204** | **0** | **6** | **34,85** |
| 617B, exploratorio | 1.581 | 1.574 | 0,0674 s | 208 | 4 | 6 | 38,56 |

En las 1.388 recuperaciones compartidas el error medio de 612R pasó de 0,0850 a 0,0707 s con 618. La diferencia es −0,0143 s, con intervalo de remuestreo del 95 % de −0,0173 a −0,0111 s. La cobertura subió de 36,33 % a 37,42 %, diferencia de 1,09 puntos (0,73 a 1,46). Son 49 cifras ganadas y 7 perdidas. La diferencia de aciertos fue de 1,25 puntos (0,86 a 1,64). Se hicieron 2.000 remuestreos de familias completas dentro de cada serie. Estos intervalos solo describen variación simulada. En utilidad con penalizaciones 1, 2 y 4, 618 obtuvo 35,95, 34,85 y 32,64 frente a 34,42, 33,19 y 30,72. La opción amplia 617B produjo cuatro falsas alarmas nuevas y otras cuatro en el reto emparejado, por lo que quedó fuera de la selección.

| Duración programada | Recuperaciones | Cifras 612R → 618 | Aciertos 612R → 618 | Error en comunes 612R → 618 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 528 | 246 → 255 | 244 → 254 | 0,067 → 0,053 s |
| 3 a menos de 6 s | 960 | 407 → 433 | 406 → 433 | 0,079 → 0,067 s |
| 6 a 8 s | 2.352 | 742 → 749 | 732 → 743 | 0,094 → 0,079 s |
| De ellas, 7,5 a 8 s | 960 | 207 → 206 | 205 → 205 | 0,090 → 0,073 s |

La ganancia de cobertura se concentró en la serie con dos fuentes de luz (338 → 386). En la general bajó de 857 a 851 y en Swift se mantuvo en 194 de 384, con 29 → 27 falsas alarmas. En el banco de copias se midieron solo 6 de 384. Una recuperación completa y su copia óptica tienen entradas idénticas y exigen la misma decisión. Los 204 falsos positivos restantes se reparten en 146 recuperaciones parciales compensadas, 33 sombras, 23 copias y 2 giros.

### Cuánto aporta la geometría

Comparación de una sola red con y sin el conjunto de señales espaciales y de orientación. El error usa todas las recuperaciones que llegaron al lector, sin seleccionar por confianza. El área bajo la curva ROC compara completas con parciales compensadas.

| Serie | Error global → espacial | Área ROC global → espacial |
|---|---:|---:|
| General | 0,164 → 0,150 s | 0,885 → 0,897 |
| Dos fuentes | 0,073 → 0,079 s | 0,967 → 0,970 |
| Copias | 0,147 → 0,159 s | 0,773 → 0,729 |
| Extractor Swift | 0,126 → 0,093 s | 0,830 → 0,851 |
| Ajuste local de cámara | 0,322 → 0,306 s | 0,962 → 0,965 |

Es una comparación de dos entrenamientos emparejados. La geometría añade información en varias series y empeora en otras. No se puede asignar toda la mejora final a los gradientes.

### El problema de la memoria del color

En 350 recuperaciones que 618 midió tanto en la imagen original como en la ajustada, el error medio pasó de 0,054 a 0,280 s. En los 12.288 casos, cambiar solo la cámara hizo aparecer seis falsas alarmas y 32 anticipaciones de 618 que no estaban antes del cambio. Eso es distinto de comparar **dos lectores bajo la misma cámara**. En ese segundo contraste, con ajuste local, 612R → 618 pasó de 30 a 28 falsas alarmas y mantuvo 37 anticipaciones, sin ninguna nueva. La cámara sintética incorpora parte del contraste reciente a la referencia local. No se conoce cuánto ocurre en el iPhone físico.

El [visor](Capilar618.html) presenta ocho ejemplos escogidos después del análisis. Su primer ejemplo es el mayor adelanto observado en las recuperaciones compartidas. Las curvas muestran contraste, no porcentaje de perfusión. El tejido ideal procede del simulador y nunca es entrada del lector.

## Segunda evaluación y entrenamiento del corrector

[Criterio de 619](Criterio619.md) · [Tabla 619](Resumen619.csv) · [Comparaciones pareadas](Resultados619.json)

Se generaron 13.072 señales nuevas de 1.600 familias y otras 6.144 versiones con ajuste local de las mismas escenas de dos fuentes. Entre las 784 pruebas de Swift hubo 14 rechazos iniciales. La comparación ordinaria confirmó el resultado de 618 frente a 612R. Entre 1.728 recuperaciones las cifras aumentaron de 697 a 711 y los aciertos de 689 a 705. En 9.744 controles los falsos positivos bajaron de 130 a 116. En 1.600 cruces tardíos las anticipaciones pasaron de 6 a 4. Ambas clases tuvieron cero errores nuevos. En 7,5–8 s bajaron de 95 a 93 aciertos en 432 casos. La mejora conjunta no se repitió en todos los subgrupos.

Una extensión local aprendió el desplazamiento del reloj espacial al modificar la exposición de una misma secuencia. Se usaron 10.486 señales de desarrollo de 612, con y sin dos intervenciones que mezclan memorias rápida y lenta, para 31.458 entradas. Cuatro redes pequeñas estiman el indicio de procesamiento y su magnitud. No reciben los ajustes internos de la cámara ni una toma de referencia al medir. El procesador de la evaluación usa otra ley de adaptación, con difusión espacial y una memoria.

En la serie con ajuste local, 619 redujo el error de 0,293 a 0,221 s y el sesgo de −0,290 a +0,012 s frente a 618. Hubo 213 aciertos frente a 193 y 9 anticipaciones frente a 17. Perdió cinco cifras correctas que estaban cerca del límite. En el escenario ordinario el error en comunes subió 0,0104 s (intervalo de remuestreo del 95 % de +0,0056 a +0,0168 s) y perdió siete aciertos. Se superó el margen prefijado de 0,005 s. La interpretación que motivó 620 es que el adelanto aprendido en el reloj espacial ya se había corregido en parte al combinar los relojes.

La tercera evaluación compara una corrección parcial con las anteriores. Para elegir su magnitud, 619 pasó a ser desarrollo. La [decisión y los límites de 620](Criterio620.md) se fijaron antes de evaluar familias nuevas. Se comparan dos escenarios. El primero reúne señales generales, Swift y dos fuentes de luz. El segundo sustituye solo la última serie por sus imágenes con adaptación local. El promedio de los dos valores de U2 es una preferencia de investigación. Se desconoce la frecuencia y magnitud reales de ese efecto en el iPhone.

## Tercera evaluación · una alarma compartida

[Visor para variar el peso de la adaptación local](Capilar620.html) · [Tabla 620](Resumen620.csv) · [Resultados](Resultados620.json)

Con 12.876 secuencias de 1.584 familias, en el conjunto ordinario 620 produjo 698 aciertos frente a 673 de 612R, 112 falsos positivos frente a 123 y 4 anticipaciones frente a 5. La compensación parcial añadió 0,0021 s de error en comunes frente a 618 y recortó 0,1005 s en la serie con cámara adaptativa. En esta última añadió 17 aciertos frente a 618.

El resultado que cambió la elección fue la toma **7203091.6**. La recuperación programada en el tejido no superó el 77,79 %. Un cambio local de luz redujo el contraste que faltaba. Bajo ambas cámaras, 612R se abstuvo, 618 introdujo una cifra y 620 la mantuvo. Este último informó 6,26 y 6,33 s. Es una única falsa alarma nueva en dos versiones de la misma escena. Varios relojes concordaban en un fenómeno óptico sin cruce del tejido. La [selección de 620](seleccion620.py) dejó **617S** como referencia en esta etapa. El visor de 620 documenta esta decisión histórica.

## Cuarta evaluación · confirmar el retorno al reposo

[Reglas de 621](Criterio621.md) · [Visor de la confirmación](Capilar621.html) · [Resumen](Resumen621.csv) · [Resultados por duración e intervalos](Resultados621.json) · [Decisión](Decision621.json)

Para recuperar una abstención anterior, 621 comprueba además que la proyección del contraste observado, las dos reconstrucciones y el desacuerdo residual estén dentro del margen fijado. La regla retiró la cifra de 7203091.6. Las comprobaciones sobre 618–620 son retrospectivas. Se hicieron antes de la corrección parcial de la cámara, una operación que solo puede retirar cifras o ajustar tiempos. Una falsa alarma retirada no demuestra que se puedan identificar todas las recuperaciones aparentes.

Se reservó una cuarta muestra de 2.352 familias y 19.020 señales originales. Incluye 588 pruebas del extractor Swift con 12 fallos iniciales y 1.536 familias de dos fuentes. El escenario de cámara con ajuste sustituye las 12.288 señales de esas familias. Se conservan geometría, pose, textura y referencias. El ajuste se aplica al campo de color almacenado en precisión simple.

### Decisión final

**621 queda como lector de investigación de Directa 570**. 588B conserva las entradas NPZ de dos iluminadores. En la última muestra se eligió el mayor U2 medio entre las opciones que superaban los criterios. 621 obtuvo 32,09, 621S 31,30, 617S 29,84, 617T 29,74 y 612R 28,84. Es una elección condicionada a las reglas previas. En la última muestra aislada 618 consiguió más aciertos con cámara ordinaria y 619B más con cámara adaptada. Su historial de nuevas falsas alarmas o de pérdida de precisión en cámara ordinaria había descartado esas opciones.

| Escenario | Lector | Cifras sobre 2.448 | Aciertos | Error medio con cifra | FP de 14.220 | Anticipaciones de 2.352 |
|---|---|---:|---:|---:|---:|---:|
| Ordinario | 612R | 864 (35,29 %) | 862 | 0,0796 s | 118 | 14 |
| Ordinario | 617S | 862 (35,21 %) | 860 | 0,0632 s | 106 | 13 |
| Ordinario | **621** | **883 (36,07 %)** | **880** | **0,0637 s** | **106** | **13** |
| Con ajuste local | 612R | 911 (37,21 %) | 831 | 0,1865 s | 121 | 42 |
| Con ajuste local | 617S | 908 (37,09 %) | 850 | 0,1630 s | 111 | 42 |
| Con ajuste local | **621** | **925 (37,79 %)** | **897** | **0,1187 s** | **111** | **35** |

Para 621, frente a 612R en ambas condiciones hubo cero falsas alarmas nuevas y cero anticipaciones nuevas. En el conjunto ordinario el error en 862 casos comunes bajó de 0,0795 a 0,0647 s. La diferencia fue −0,0148 s (intervalo de remuestreo del 95 % de −0,0189 a −0,0108). La diferencia de cobertura fue de +0,78 puntos (0,41 a 1,18). Con ajuste local, en 907 casos comunes, el error bajó de 0,1854 a 0,1179 s. La diferencia fue −0,0675 s (−0,0749 a −0,0601). La cobertura ganó 0,57 puntos (0,20 a 0,94). Respecto a 617S se aceptó un aumento de 0,0014 s en el error común ordinario a cambio de 20 aciertos adicionales y una reducción de 0,1038 s en el error común de la serie con ajuste de cámara.

| Duración y escenario | Cifras 612R → 621 | Aciertos 612R → 621 | Error medio en comunes 612R → 621 |
|---|---:|---:|---:|
| 6–8 s ordinario, 1.512 casos | 445 → 444 | 443 → 441 | 0,088 → 0,077 s |
| 6–8 s con ajuste, 1.512 casos | 487 → 484 | 431 → 464 | 0,211 → 0,131 s |
| 7,5–8 s ordinario, 612 casos | 116 → 116 | 116 → 116 | 0,081 → 0,063 s |
| 7,5–8 s con ajuste, 612 casos | 140 → 139 | 121 → 133 | 0,226 → 0,137 s |

El principal déficit sigue siendo la cobertura. En condiciones ordinarias 1.565 recuperaciones quedaron sin cifra. De las 106 falsas alarmas restantes 91 fueron recuperaciones parciales compensadas por la luz, 8 copias, 6 sombras y una rotación. En las 144 recuperaciones de Swift se conservaron 90 aciertos y el error de esas 90 bajó de 0,071 a 0,056 s. Las falsas alarmas pasaron de 18 a 16 en 396 controles. En los once casos comunes de Swift de 7,5 a 8 s el error subió de 0,089 a 0,103 s.

La intervención de cámara todavía genera sesgo. En la serie aislada de dos luces con ajuste, 621 se adelanta en promedio 0,137 s y da 30 cifras prematuras en 1.536 cruces tardíos. Para discriminar qué ocurre en el iPhone hace falta contrastar imágenes y exportaciones de una misma captura con una referencia independiente de exposición y T90. El simulador presupone la retirada marcada y el pulpejo ya seleccionado. El ensayo no comprueba la localización automática frente a varios dedos y guantes, ni compara el desempeño con médicos.

## Uso y reproducción

Desde la raíz de Capilar, con Python 3.12, PyTorch y NumPy, una exportación JSON de Directa 570 y la marca de retirada en el reloj de cámara. 4000000 corresponde solo a este ejemplo sintético deliberadamente ambiguo. El destino opcional de color debe ser nuevo. Un MOV corriente no contiene estas señales.

```bash
python3 -B Research/ModeloActual/actual.py
python3 -B Research/ModeloActual/actual.py Research/Ciclos590/ejemplos/par-identico.json --retirada-us 4000000 --guardar-color zonas.csv
```

La reproducción de las evaluaciones con los pesos guardados es local. Se necesita además SciPy para evaluar y macOS Apple Silicon con Xcode para generar los bancos Swift. Usar una copia limpia con unos 15 GB libres para los bancos. Desde Research/Ciclos614 se puede ejecutar solo la batería de pruebas o repetir los cuatro ensayos y generar los visores.

```bash
bash reproducir618.sh --pruebas
CAPILAR_610=mps CAPILAR_616=mps bash reproducir618.sh
```

Las salidas completas y los CSV por toma se guardan en build/ciclos614. La hoja Resumen621.csv contiene ambos escenarios y sus partes. No se deben sumar las filas. Para repetir el ajuste de 616 y 619 se necesitan las seis series de 612 y las cuatro confirmaciones previas, sus señales y predicciones, SciPy y scikit-learn. Los pasos se encuentran en inferir616.py, ajustar616.py y aprender619.py. Las fuentes para volver a entrenar 615 y sus huellas de integridad se encuentran en nube/. Las últimas cifras pueden variar entre dispositivos. El paquete de investigación no instala una aplicación en el teléfono.

En una copia limpia se omiten las pruebas que requieren señales locales aún no generadas. Cuatro módulos históricos de regresión solo se activan si están presentes también los bancos de 596. No se necesitan para ejecutar el lector ni para repetir 618–621.
