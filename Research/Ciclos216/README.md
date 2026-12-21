# Capilar 216–220 · ¿Cuándo confiar en una medición?

[Panel interactivo](Panel.html) · [Resultados por video](Tomas.csv) · [Lecturas progresivas](Cierres.csv) · [Protocolo](Protocolo.md) · [Reproducción](Reproducir.md)

**Decisión del examen 221. Conservar el motor distribuido de Mac y iPhone.** La versión 220 redujo en 4,3 milisegundos el error absoluto medio de las mediciones válidas. Entregó una cifra válida menos y acertó en un caso menos que la versión 214. Ambas mantuvieron cero falsos positivos en el examen principal y fallaron en el mismo control histórico. El 220 sigue en investigación. El resultado más prometedor es la detección de movimiento cuando el video empieza bajo presión, todavía sin capacidad demostrada de medir T90 en esas condiciones.

## Comparación sobre las mismas 240 manos simuladas

En 864 de los 1.920 videos el pulpejo alcanzó el 90 % de recuperación de color. Los otros 1.056 son controles. El tiempo se cuenta desde la retirada del operador. El programa agrupa la salida superior como ≥8 s y conserva internamente las fechas para evaluar el error. Una cifra en un control o una confirmación antes del cruce cuenta como falso positivo. La precisión temporal se calcula solo entre las cifras válidas. Las abstenciones reducen la cobertura.

| Lector | Cifras válidas | Cobertura | Aciertos con error <0,50 s | Precisión temporal | Error absoluto medio | Errores ≥1 s | Falsos positivos |
|---|---:|---:|---:|---:|---:|---:|---:|
| 214 | 218 | 25,23 % | 205 | 94,04 % | 0,1875 s | 0 | 0 |
| 220 | 217 | 25,12 % | 204 | 94,01 % | 0,1832 s | 0 | 0 |

El 220 acertó en 204 de las 864 recuperaciones, un **23,6 % del total**. Cubrió al menos una toma de 84 de las 240 manos. En el examen anterior el 214 había medido 173 de 864. Comparar directamente esas 173 con las 217 del nuevo banco atribuiría al lector una diferencia causada en buena parte por las manos y las escenas.

| T90 simulado | Recuperaciones | Aciertos 214 | Aciertos 220 | Medidas 220 | Cobertura 220 |
|---|---:|---:|---:|---:|---:|
| Menos de 3 s | 130 | 65 | 65 | 69 | 53,1 % |
| 3 a menos de 6 s | 158 | 39 | 37 | 41 | 25,9 % |
| 6 a menos de 8 s | 480 | 101 | 101 | 106 | 22,1 % |
| Desde 8 s | 96 | 0 | 1 | 1 | 1,0 % |

**El contraste merece prioridad.** En el reto lento con contraste basal hubo 7 aciertos de 192 recuperaciones. Con contraste aumentado hubo 84 de 192. Los dos lectores empataron en cada condición. Con menos de 2 s de margen nominal entre el T90 real y el límite de 9,9 s, el 220 solo midió una de 120 recuperaciones. Ese margen se confunde con la duración del fenómeno. El experimento no aísla el efecto de grabar durante más tiempo.

**Rescates y pérdidas.** En desarrollo, al excluir por turnos cuatro campañas, hubo 25 rescates correctos y 14 vetos, once de ellos sobre fechas acertadas. En el examen hubo dos rescates correctos y tres vetos, dos de ellos sobre fechas acertadas. Entre las 215 mediciones comunes, los aciertos pasaron de 203 a 202 aunque el error medio disminuyó de 0,1862 a 0,1833 s. De las 647 recuperaciones omitidas, 630 se clasificaron como abstenciones, 14 por geometría y tres por veto. De haber mostrado indiscriminadamente las propuestas internas de las omitidas, 331 habrían acertado y 143 habrían fallado por al menos 1 s.

**Incertidumbre.** En 30.000 remuestreos bayesianos pareados por mano y estratificados por grupo, los intervalos centrales del 95 % para el cambio del 220 frente al 214 fueron de −0,66 a +0,39 puntos porcentuales de cobertura y de −1,39 a +1,33 puntos de precisión temporal. Para el error absoluto medio, el intervalo fue de −11,0 a −0,2 milisegundos. El resultado pertenece a este banco y a los subconjuntos que cada motor admitió. No demuestra que la pequeña ventaja de error se conserve en otros bancos. [Criterios, estratos y remuestreos](Resultado.json).

## Qué aprendieron las redes antes de decidir si emitir una cifra

Se evaluó el error de la fecha condicional al cruce sobre las 864 recuperaciones con perfil y el error cuadrático de probabilidad de cruce (Brier) en los 1.918 perfiles. En las columnas de error y Brier una cifra menor indica mejor rendimiento.

| Familia 216 | Aciertos en las 864 recuperaciones | Error medio | Brier | Error medio entre 6 y 8 s |
|---|---:|---:|---:|---:|
| Base | 514 | 0,662 s | 0,1259 | 0,501 s |
| Contraste por pares | 509 | 0,667 s | 0,1251 | 0,489 s |
| Degradación de la señal | 508 | 0,648 s | 0,1240 | 0,483 s |
| Ambos | 496 | 0,661 s | 0,1244 | 0,460 s |
| Promedio de las familias | 514 | 0,639 s | 0,1223 | 0,467 s |

En 6 a menos de 8 s, combinar las dos intervenciones redujo el error medio frente a la base, pero los aciertos bajaron de 317 a 309. El promedio consiguió 320. Una fecha más cercana en promedio no garantiza más aciertos con el margen clínico de trabajo elegido. Tampoco demuestra que pueda descartarse una detención justo antes del cruce.

## Pruebas adicionales y regresiones

| Banco | Recuperaciones / controles | Aciertos 214 → 220 | Falsos positivos 214 → 220 | Errores ≥1 s del 220 |
|---|---:|---:|---:|---:|
| 221 · Compresión baja | 32 / 96 | 16 → 16 | 0 → 0 | 0 |
| 221 · Original | 32 / 96 | 12 → 12 | 0 → 0 | 0 |
| 221 · Compresión fuerte | 32 / 96 | 6 → 6 | 1 → 0 | 0 |
| 185 | 96 / 96 | 19 → 19 | 0 → 0 | 0 |
| 203 | 864 / 1.056 | 156 → 157 | 1 → 1 | 3 |
| 209 | 864 / 1.056 | 178 → 181 | 0 → 0 | 0 |
| 215 | 864 / 1.056 | 163 → 163 | 0 → 0 | 2 |
| 215 · Compresión baja | 64 / 192 | 28 → 28 | 0 → 0 | 0 |
| 215 · Original | 64 / 192 | 24 → 24 | 0 → 0 | 0 |
| 215 · Compresión fuerte | 64 / 192 | 8 → 9 | 0 → 0 | 2 |

En la repetición del 215 el 220 rescató dos fechas de una misma mano con T90 de 3,305 s y estimó 1,971 y 1,963 s. El algoritmo conservó cero falsos positivos en esta serie, pero esos dos errores por encima de 1 s impiden considerar inocua la ampliación de cobertura.

## Dos controles que cambiaron la interpretación

**La misma escena, tres codificaciones.** En la mano 12000019 el lector 214 emitió una cifra falsa de 1,675 s en la versión muy comprimida de una detención al 89,8 %. El 220 la vetó. La evidencia adicional obtuvo 2,58 en la escala del modelo y necesitaba superar 3. En las otras codificaciones los dos se abstuvieron. En la recuperación verdadera de esa mano la compresión fuerte produjo una fecha del 214 de 1,902 s frente a un T90 simulado de 2,420 s. El mero hecho de tener más cifras tras degradar el archivo podría ocultar un error.

**El caso histórico no resuelto.** El [control de la serie 203](Pareja.json) se detuvo al 89,65 %. El 214 anunció 1,633 s y el 220 anunció 1,661 s. La corroboración alcanzó 3,95 y superó el umbral. Las cuatro familias del 216 estimaron probabilidades de cruce del 99,06 al 99,58 %. En el gemelo completo, que cruzó a los 1,771 s, el 220 estimó 1,785 s. El patrón de fallo es compatible con información compartida entre redes. La concordancia de respuestas no acredita que hayan observado cuatro indicios físicamente independientes. No se cambió el umbral después de revisar estos casos.

### Alerta por pérdida de información

En 32 manos nuevas, cada una evaluada bajo tres compresiones, hubo nueve ocasiones en las que la recuperación era indistinguible por sus píxeles de algún control hasta 0,25 s después de su T90. Todas ocurrieron con compresión intensa. El indicador del 218 detectó ocho de las nueve y también alertó en 33 de las otras 87. En la serie anterior detectó 22/24, con 64 alertas entre 168 casos distinguibles. Son falsas alarmas del indicador de información, separadas de los falsos positivos de T90.

El área bajo la curva ROC agrupada fue 0,851 y descendió a 0,749 al comparar solo las tomas con compresión fuerte. Parte del rendimiento agrupado procede de separar niveles de compresión. El indicador no tiene suficiente especificidad para excluir automáticamente una toma. [Evaluación y remuestreo de manos](frontera/README.md).

## Qué sabemos de los videos reales

La [auditoría de compatibilidad](Publicos.json) conservó 70 archivos públicos de desarrollo previamente autorizados para esa comparación. El conjunto incluye materiales de distinta anatomía y formato. En 54 el lector pedía video vertical 9∶16. De los 16 restantes, diez no pasaron la detección de retirada y seis no pasaron la comprobación de reposo o compresión. La recodificación a CRF 17 y 35 dejó sin cambios los 16 motivos, y ninguna toma llegó a una trayectoria utilizable. No se pudo realizar la congelación posterior a la retirada prevista en ese grupo.

Se hizo una [exploración adicional](Transiciones.json) sin cambiar los criterios. El algoritmo encontró una transición en diez de los 16 originales, con cero respaldadas por el rastreador. En orden inverso encontró once, una respaldada. No propuso movimiento en las 16 imágenes iniciales congeladas. El cambio por sí solo no establece si entra o sale un dedo. Con estos archivos no podemos estimar exactitud ni sensibilidad en personas, ni inferir el rendimiento en grabaciones hechas conforme al protocolo. Las pruebas de la grabación privada se mantienen fuera del paquete.

## ¿Sirve contar antes de tener el archivo completo?

Los mismos 768 archivos aportaron 320 recuperaciones y 448 controles. Con la extracción progresiva común, la regla del 211 acertó en sus 19 cifras y la del 219 en sus 16. Ambas dieron cero falsos positivos en los archivos originales. A los 5 s ambas habían dado cinco cifras válidas. El 219 confirmó en promedio a los 6,98 s de la retirada estimada frente a los 6,89 s del 211 en sus respectivas selecciones. No hay ventaja observada de cobertura ni de rapidez.

* La prueba truncó las imágenes en 112 puntos de 28 manos. La fecha de inicio y los perfiles ya cerrados coincidieron exactamente con los obtenidos del archivo completo. Todos los archivos sin recortar permitían 38 cierres. El resultado no demuestra rendimiento en vivo en un dispositivo.
* Al sustituir los 127 puntos del tejido por repeticiones de los ocho puntos del anillo periférico, el 219 dio dos cifras en 768 pruebas. Fueron dos versiones de la misma mano, ambas con recuperación simulada en el tejido original. Con los 15 puntos más próximos a la falange dio cero. El anillo podría contener parte del fenómeno o artefactos comunes. No está demostrado que sea una referencia independiente. Estas dos alarmas de sustitución se informan separadas de los falsos positivos en controles originales.
* En 80 recortes que comenzaban bajo presión, el diagnóstico de transición encontró movimiento en 70 y localizó los 70 con menos de 0,10 s de error. El error medio en esos recortes fue 0,0105 s. La anatomía respaldó 69. En los recortes invertidos encontró 64 movimientos y respaldó cero. En los congelados encontró cero. El recorte utiliza la retirada verdadera para construir el fragmento. Detectar el cambio en ese fragmento es una prueba más fácil que localizar la maniobra dentro de una grabación arbitraria.

[Resultados por prefijo](Prefijos.json) · [Transiciones simuladas](Movimiento.json)

## Qué se puso a prueba

**216 · Contraste entre recuperaciones y detenciones.** Se entrenaron ocho redes recurrentes bidireccionales con el mismo orden de ejemplos por réplica. Cada red tiene 299.833 parámetros. Cada una recibe 38 ventanas con 13 zonas de tejido y dos referencias ópticas. Las cuatro familias permiten separar el efecto de penalizar que un control reciba más evidencia de cruce que su gemelo positivo del efecto de degradar la señal en el entrenamiento. La pérdida emparejada se aplica solo durante entrenamiento. El lector opera sobre un archivo independiente. Ver [entrenamiento y pruebas de estabilidad](nube/README.md).

**217 · Aprender a respaldar una cifra.** El 214 aporta la fecha inicial, cuatro estimaciones y sus puntuaciones. El segundo modelo examina cómo cambia el color respecto a cada referencia, diferencias entre zonas y entre dos tramos contiguos de la cola, el desacuerdo entre los relojes y la amplitud de las distribuciones de fecha. Aprende por separado tres eventos. Primero, si hubo cruce. Segundo y tercero, si la fecha inicial está a menos de 0,50 y 1 s del T90 cuando sí hubo cruce.

Se compararon 216 reglas sobre 7.605 perfiles de desarrollo, excluyendo por turnos las campañas 149, 155, 161 y 167. Los resultados internos dependen del 214, que ya había visto estas campañas. Se penalizaron la peor pérdida por campaña, la pérdida de aciertos rápidos o lentos y los errores grandes. La regla elegida da el 15 % de peso al cambio propuesto por las redes 216, con un desplazamiento máximo de 0,15 s. Un rescate exige concordancia con el reloj inicial dentro de 0,30 s y respaldo de las cuatro familias. Las decisiones heredadas también pasan un control de cruce. No se suman las probabilidades de los relojes como si fuesen observaciones independientes. Ver [regla seleccionada](Regla217.json) y [desarrollo](Desarrollo217.json).

**218 · Información que queda en la imagen.** La señal diagnóstica se calcula sobre un solo video sin consultar su pareja. La prueba compara su capacidad de advertir pérdidas con la igualdad de píxeles de recuperaciones y controles conocidos. Se estudió en paralelo al motor de fechas. No se usó como criterio de admisión. [Protocolo y resultados del indicador](frontera/README.md).

**219 · Lectura de una grabación incompleta.** Se analiza desde el reposo disponible hasta el último cierre utilizable. Cada ventana cierra 125 ms después de su muestra central. El primer cierre es a los 0,625 s tras la retirada. Se congela la primera emisión y se interrumpe la trayectoria si se pierde la geometría durante tres muestras consecutivas. El cálculo matricial rellena las entradas posteriores repitiendo la última ventana únicamente para conservar la forma de los tensores. Esas posiciones no son admisibles. La evaluación incluye una comprobación de invariancia numérica y un recorte independiente de las imágenes.

La red de fecha secuencial del 211 se conserva. El 219 exige estabilidad de la fecha en cuatro cierres, medio segundo desde el cruce estimado, poca dispersión y una cota para la peor evidencia local. El umbral se calibra en el máximo de todas las oportunidades inseguras del video. El [ensayo interno](Cierres219.json) mostró un anuncio inseguro al dejar campañas fuera en cada variante. Esta definición interna incluye 0,25 s de protección adicional después del cruce. La calibración con todas las campañas eliminó ese fallo en desarrollo. No ofrece una garantía de error secuencial en otras poblaciones.

**220 · Grabaciones reales y maniobras incompletas.** El programa local admite el archivo completo y una duración máxima de prefijo. Se distinguen el lector retrospectivo, la vía por cierres y una indicación de movimiento para investigar posibles comienzos bajo presión. Esta última contrasta la apariencia de los dos lados de la transición e informa si la visibilidad sube según el rastreador. Usa observaciones posteriores al cambio. No se usa como sustituto de un reposo previo ni como prueba de cruce.

## Garantías y límites

Las [sugerencias de Gemini Neon](Neon.md) motivaron la exclusión por campañas, la evaluación de pares detenidos, la separación por tiempo restante y la sustitución por referencias. La prueba de recortes se añadió tras observar una grabación que empezaba bajo presión. Su alcance es exploratorio y quedó definido antes de evaluar el 221. El [sello](Sello.json) conserva las huellas de los pesos, reglas y programas decisivos. El estimador de compresión tiene su propio protocolo. La reserva 2.1.5 no participó en selección ni evaluación.

Las simulaciones fijan el color objetivo por construcción. La presencia de cambios de color no identifica su causa fisiológica en una grabación no controlada. Una distribución con otras cámaras, ritmos de perfusión o errores de maniobra puede cambiar tanto la cobertura como el error. Este estudio no permite comparar Capilar con personal clínico ni avala su uso para tomar decisiones asistenciales.
## Trazabilidad y alcance

El 221 incluye 240 manos nuevas en el banco principal y otras 32 en la prueba de compresión. Se conservaron los errores de seguimiento en el denominador. El [informe de integridad](banco/README.md) describe las comprobaciones sobre los datos de entrada. En el reto lento, la estimación retrospectiva del reposo varió en 268 de 384 pares al cambiar la iluminación posterior y en los 384 al alterar el movimiento. Este resultado limita la interpretación prospectiva de los métodos retrospectivos. La vía por cierres se probó aparte.

El paquete contiene 9.024 lecturas de 8.256 escenarios. El total incluye las recodificaciones de una misma escena y las repeticiones de los bancos 185, 203, 209 y 215. Las 768 lecturas progresivas proceden de una parte de los videos nuevos. No se suman las repeticiones al examen principal ni se cuentan como personas diferentes.

Las cuatro GPU L4 completaron 25.600 pasos de entrenamiento y 2.457.600 presentaciones de perfiles con repeticiones. [Auditoría de Google Cloud](nube/Nube.json). Coste de la ronda estimado incluyendo espera de 0,418 USD. Acumulado estimado de 25,08 USD sobre el límite de 100 USD, pendiente de conciliación con la factura. Se verificó la retirada de los recursos temporales y la restauración de servicios y permisos. Se enviaron únicamente el entrenador, el código del modelo y matrices sintéticas. Los videos personales no se usaron para entrenar.

### Comprobaciones y corrección de lectura

Los 1.920 videos principales produjeron 1.918 perfiles. Dos pares de recuperación y detención del reto lento comparten exactamente el MP4. Se conservaron los cuatro casos. En 23 [relecturas individuales desde MP4](Relectura.json), incluidas las cinco decisiones que cambiaron, coincidió la admisión y la mayor diferencia con el lote fue inferior a 0,000001 s.

El [sello inicial](SelloInicial.json) y el [de ejecución](Sello.json) difieren solo en progresivo221.py. La primera exportación de prefijos se detuvo al solicitar un identificador de posición ausente en los inventarios originales. Se omitió ese dato descriptivo y se repitió la exportación, sin modificar ninguna predicción, regla, peso ni criterio de evaluación.

## Próximo experimento

Priorizar el mismo pulpejo grabado con y sin reposo visible. En la misma toma se pueden ocultar los primeros cuadros y comparar la retirada con marcas independientes, conservando la referencia de reposo solo para evaluar. Medir la respuesta en el centro, el anillo y la falange siguiendo el tejido al moverse la cámara. Incluir casos con guantes, varios dedos, cámara quieta y movimiento sin compresión. Separar las personas y dispositivos de desarrollo de los del examen. El primer objetivo sería recuperar la maniobra correcta en videos reales. La ausencia de una referencia de color fiable debe seguir siendo motivo de abstención.
