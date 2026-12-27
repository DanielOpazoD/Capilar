# Capilar 2.1.16 · Pulpejo

Aplicación experimental para macOS 14 o posterior con Apple Silicon. Funciona localmente. La versión distribuida tiene firma local y carece de notarización de Apple. No se ha validado para diagnóstico ni para orientar decisiones asistenciales.

## Modelo actual de investigación

**Capilar 674** es el [lector experimental actual](Research/ModeloActual/actual.py) para JSON de Directa 570 del iPhone sin accesorios. Se debe señalar el pulpejo comprimido y el inicio de la retirada. Mantiene las admisiones de 663C y corrige el tiempo de las mediciones aceptadas con mapas de 21 zonas. En dos exámenes con 82.944 tomas simuladas, 3.069 de 11.520 llegadas recibieron una cifra en ambos lectores (26,64 %). Los errores de al menos 0,5 s bajaron de 77 a 60. Persistieron las mismas 321 falsas alarmas y 39 anticipaciones. La mayor parte de la ganancia se concentró en un nuevo simulador de luz. Con otras luces el error medio aumentó 0,0027 s. El conjunto difiere del de 665. No hay validación clínica ni cambio de la aplicación instalada. [Decisión y límites](Research/Ciclos667/README.md) · [Comparación interactiva](Research/Ciclos667/Capilar674.html) · [Resultados por grupo](Research/Ciclos667/Conjunto674.csv).

**Capilar 663C** fue el lector experimental anterior para exportaciones JSON de Directa 570 del iPhone sin accesorios. Requiere el sitio de compresión y la retirada identificados. En 9.216 llegadas generales simuladas, la cobertura subió del 45,08 % al 45,26 % frente a 657P. Hubo 15 aciertos netos más y las mismas 739 alarmas en 55.296 controles. Se mantuvieron las 40 anticipaciones. Las lecturas adicionales fueron de menos de 6 s. Falta validar el método en grabaciones humanas independientes. La aplicación instalada permanece igual. [Resultados y límites](Research/Ciclos660/README.md) · [Comparar decisiones](Research/Ciclos660/Capilar665.html) · [Color del pulpejo](Research/Ciclos660/Luz665.html) · [Seis ejemplos](Research/Ciclos660/Contraste664.html)

**Capilar 657P** fue el lector de investigación anterior para una exportación JSON de Directa 570 del iPhone sin accesorios. Reconstruye el cambio de color de 13 zonas bajo luz fija y lo contrasta con ocho referencias. En 9.216 exposiciones generales simuladas, la cobertura pasó del 45,43 % al 45,62 %. Las 17 mediciones añadidas quedaron a menos de 0,5 s de la referencia. Persistieron 716 falsos positivos en 55.296 controles generales y 57 anticipaciones. Ninguno fue nuevo frente a 648S. El avance es pequeño e incierto en familias nuevas. La aplicación instalada permanece igual. [Resultados, método y límites](Research/Ciclos653/README.md) · [Explorar el color y las sombras](Research/Ciclos653/Luz659.html) · [Explorar los tiempos](Research/Ciclos653/Capilar659.html)

**Capilar 648S** fue el lector experimental anterior para un JSON de Directa 570 del iPhone sin accesorios. En la segunda evaluación con 8.192 familias simuladas, la cobertura de todas las exposiciones pasó de 28,00 % a 29,85 %. En el grupo general el cambio fue de 43,70 % a 43,79 %. Se añadieron nueve mediciones en ese grupo y se recuperaron cuatro familias antes sin cifra. No aparecieron falsos positivos ni anticipaciones nuevos frente a 641S. Persisten errores y el avance del grupo general es incierto. El sitio y la retirada deben estar identificados. La app instalada se mantiene sin cambios. [Resultados y límites](Research/Ciclos644/README.md) · [Comparación interactiva](Research/Ciclos644/Capilar652.html) · [Cómo engaña la luz](Research/Ciclos644/Casos650.html).

**Capilar 641S** fue el lector anterior de Directa 570. Superó a 636 en [selección y confirmación con 8.192 familias simuladas](Research/Ciclos637/README.md). La cobertura pasó de 35,78 % a 36,63 % sin ajuste, de 38,23 % a 38,90 % con ajuste local y de 10,19 % a 10,38 % con deriva cromática. No se observaron alarmas ni anticipaciones nuevas. Persisten falsos positivos. Las cifras adicionales se concentran en simulaciones con dos fuentes ambientales. El grupo general perdió algo de cobertura y no hubo ganancia de cobertura en el extractor Swift. Se requiere indicar el pulpejo y la retirada. La aplicación instalada no cambió. [Explorar Capilar 643](Research/Ciclos637/Capilar643.html) · [Tabla de resultados](Research/Ciclos637/Balance643.csv).

**Capilar 636** fue el lector anterior para exportaciones JSON de Directa 570 del iPhone sin accesorios. En [dos réplicas con 4.096 familias simuladas](Research/Ciclos630/README.md) la cobertura frente a 629 pasó de 35,16 % a 36,38 % sin ajuste, de 37,74 % a 38,75 % con ajuste de cámara y de 10,45 % a 10,82 % con deriva cromática. No hubo falsos positivos ni anticipaciones nuevos en esas pruebas. Persisten falsos positivos anteriores y con ajuste se perdieron cinco aciertos de 7,5 a 8 s. Las nuevas mediciones se concentran en una familia de simulación con dos fuentes ambientales. Requiere señalar el pulpejo y la retirada. La aplicación instalada se mantiene sin cambios. [Explorar 636](Research/Ciclos630/Capilar636.html) · [Ver el fallo de la selección anterior](Research/Ciclos630/Capilar635.html).

**Capilar 629** fue el lector experimental anterior para JSON de Directa 570 del iPhone sin accesorios. Modela por separado el contraste del tejido, del entorno óptico y del procesado de cámara. Frente a 621, en [27.212 secuencias simuladas por escenario](Research/Ciclos623/README.md), la cobertura ordinaria pasó de 33,87 % a 34,79 % y las falsas alarmas de 146 a 135. Con ajuste local el error medio en casos comunes bajó de 0,128 a 0,116 s. En ambos escenarios hubo cero falsas alarmas y anticipaciones nuevas. El extractor Swift perdió una medición. Requiere señalar la retirada y el sitio. Esta decisión no modifica la aplicación instalada. [Comparar resultados](Research/Ciclos623/Capilar629.html) · [Inspeccionar el color](Research/Ciclos623/Capilar627-Optica.html).

**Capilar 621** fue el lector experimental anterior para exportaciones de Directa 570 del iPhone sin accesorios. Requiere señalar la retirada. En una [confirmación con 19.020 secuencias sintéticas](Research/Ciclos614/README.md), frente a 612R la cobertura subió de 35,29 % a 36,07 %, el error absoluto en casos comunes bajó de 0,0795 a 0,0647 s y hubo 106 falsas alarmas frente a 118, sin introducir nuevas. La serie de 6 a 8 s perdió dos aciertos con procesado ordinario y ganó 33 con ajuste local. [Comparar cámaras y duraciones](Research/Ciclos614/Capilar621.html). Esta promoción no actualiza el motor instalado en el teléfono.

**Capilar 612R** fue el lector anterior de las exportaciones de Directa 570 del iPhone sin accesorios. Reconstruye el contraste de 13 zonas bajo iluminación constante. En una [confirmación simulada de 32.528 secuencias](Research/Ciclos608/README.md), frente a 607, el error medio bajó de 0,116 a 0,087 s, la cobertura pasó de 35,26 % a 35,91 % y las falsas alarmas bajaron de 262 a 236 sin nuevas alarmas. Con el extractor Swift emitió tres cifras menos. Se requiere anotar la retirada y la prueba sigue siendo experimental. [Explorar el caso que motivó la revisión y la confirmación](Research/Ciclos608/Capilar612R.html).

**Capilar 607** fue el lector anterior para las exportaciones de Directa 570. Requiere la marca de retirada anotada. En [cuatro series nuevas simuladas](Research/Ciclos602/README.md) consiguió 1.281 aciertos frente a 1.119 de 600 sobre 3.328 recuperaciones. Las falsas alarmas bajaron de 417 a 253 en 18.720 controles, aunque 47 fueron nuevas. [Explorar los resultados por duración, iluminación y tipo de captura](Research/Ciclos602/Capilar607.html).

**Capilar 588B** es la [referencia global del laboratorio](Research/ModeloActual/README.md). Se actualiza cuando otro candidato ofrece una mejora global clara, aunque tenga pérdidas pequeñas en algunas áreas. El [selector del modelo actual](Research/ModeloActual/actual.py) permite consultar y ejecutar la referencia. 588B requiere dos luces moduladas simuladas. El [estudio 596–600](Research/Ciclos596/README.md) continuó el entrenamiento de [594](Research/Ciclos590/README.md) para la captura sin accesorios. [Comparar los lectores por tipo de señal y duración](Research/Ciclos596/Capilar600.html). El ensayo no cambia el motor del teléfono.

La [evaluación de Capilar 601](Research/Ciclos601/README.md) compara el margen de 0,50 s con una tolerancia proporcional, separa las falsas detecciones del error de tiempo y estima la confianza en cada evento simulado. [Explorar los resultados y probar otros tiempos](Research/Ciclos601/Capilar601.html).

## Prototipo para iPhone

El [proyecto de Xcode](Capilar.xcodeproj) comparte el motor Pulpejo de la versión 2.1.16. Permite grabar o abrir videos desde Fotos y Archivos y revisar la trayectoria, el T90 y la incertidumbre. Consulta la [guía de instalación y uso](iPhone/README.md) y las [diferencias de decodificación entre equipos](iPhone/Tests/RGB.md). Se requiere una prueba en el teléfono físico. El [comparador sin conexión](Research/CompararIOS/README.md) revisa los dos CSV de una misma toma.

Los [ciclos 570–574](Research/Ciclos570/README.md) añaden [giro sincronizado y luz continua opcional](iPhone/Directa570.md) a la captura directa. El [visor de pares](Research/Ciclos570/Capilar574.html) muestra en qué condiciones puede confundirse la luz con el tejido. Se conservó el lector habitual tras encontrar falsos positivos en las simulaciones de cámara.

Los [ciclos 564–568](Research/Ciclos564/README.md) incorporan la [captura directa de 13 zonas y 8 testigos exteriores](iPhone/Directa564.md) al laboratorio, con exportación sin video. El candidato automático produjo un falso positivo y quedó fuera del cálculo de T90. [Explorar las 144 escenas sintéticas](Research/Ciclos564/Capilar568.html).

## Revisión experimental de 0,50 s

En **Ver T90 y motores** en Mac o bajo la gráfica en iPhone, la revisión muestra cuántas zonas del pulpejo coinciden y si faltan cambios de color alrededor del cruce. El objetivo de error inferior a 0,50 s se estudió con videos simulados. El error de la toma concreta es desconocido. Un reflejo puede simular la recuperación en varias zonas a la vez. [Resultados de concordancia y compresión](Research/Local21/README.md) · [Ronda anterior](Research/Cruce20/README.md).

## Laboratorio de representación del pulpejo

Los [ciclos 216–220](Research/Ciclos216/README.md) estudiaron el contraste entre recuperaciones y controles, los prefijos cortos y el movimiento sin reposo visible. En los mismos 1.920 videos simulados del examen 221, el 220 acertó en 204 de 864 recuperaciones frente a 205 del 214. No hubo falsos positivos en los 1.056 controles nuevos. Persistió un falso positivo histórico. No se modificó la aplicación. [Panel interactivo](Research/Ciclos216/Panel.html).

Los [ciclos 210–214](Research/Ciclos210/README.md) combinaron cuatro estimadores del T90 y separaron la fecha del cruce de su confirmación. En el examen 215, el 214 midió 173 de 864 recuperaciones simuladas y acertó en 163 con error menor de 0,50 s. Hubo cero falsos positivos en los 1.056 controles nuevos y uno al repetir la serie 203. El lector sigue en investigación. El [panel local](Research/Ciclos210/Panel.html) permite comparar tres codificaciones de las mismas escenas.

Los [ciclos 204–208](Research/Ciclos204/README.md) estudiaron la incertidumbre del color, las detenciones cercanas al T90 y el efecto de la codificación. En 1.920 videos simulados del examen 209, el 208 obtuvo 152 aciertos entre 170 cifras válidas de 864 recuperaciones y cero falsos en 1.056 controles. Mejoró el número de aciertos en el reto lento, pero perdió cobertura y precisión global frente al 202. Se mantiene en investigación. [Panel](Research/Ciclos204/Panel.html) · [Datos](Research/Ciclos204/Tomas.csv).

Los [ciclos 198–202](Research/Ciclos198/README.md) evaluaron seguimiento por ventanas, señales débiles y varias distribuciones temporales. El 202 acertó 148 de 158 tiempos válidos en 864 recuperaciones simuladas. Tuvo un falso en 1.056 controles, compartido con los lectores anteriores. Se conserva 178 como referencia. [Laboratorio interactivo](Research/Ciclos198/Panel.html) · [Tabla por video](Research/Ciclos198/Tomas.csv).

Los [ciclos 192–196](Research/Ciclos192/README.md) compararon ocho redes, seis formas de recuperación y un filtro de confianza. En el examen 197 simulado, 196 y 190 midieron las mismas 178 de 864 recuperaciones, con 153 y 155 aciertos respectivamente y cero falsos en 1.056 controles. Se conserva 178 como referencia. [Laboratorio interactivo](Research/Ciclos192/Panel.html) · [Tabla de 1.920 videos](Research/Ciclos192/Tomas.csv).

Los [ciclos 186–190](Research/Ciclos186/README.md) estudiaron detenciones emparejadas, pronóstico del color, intervalos de 125 ms y gradientes orientados. En 864 recuperaciones simuladas el 190 acertó en 153 de 165 cifras frente a 137 de 143 del 178, con cero falsos observados en 1.056 controles. La precisión bajó del 95,8 % al 92,7 % y aumentaron los errores de un segundo o más. Se conserva el lector anterior. [Explorar las curvas y el sesgo temporal](Research/Ciclos186/Panel.html) · [Resultados por video](Research/Ciclos186/Tomas.csv).

Los [ciclos 180–184](Research/Ciclos180/README.md) compararon ocho redes y la corroboración óptica en 240 manos simuladas nuevas. El 184 acertó en 149 de 168 cifras y el 178 en 142 de 159. Ambos dieron cero falsos en 1.056 controles y en los 96 controles de un ensayo adicional. El 184 perdió precisión entre cifras y un acierto en el reto lento. Se conserva el lector anterior. [Explorar el contraste y los errores](Research/Ciclos180/Panel.html) · [Ver el examen 185](Research/Ciclos180/Resultado.json).

Los [ciclos 174–178](Research/Ciclos174/README.md) combinaron ocho redes de predicción temporal con un filtro de 1.387 trayectorias y probaron el valor de seguir observando. En 864 recuperaciones simuladas el 178 acertó en 152 de 175 cifras, frente a 132 de 156 del 172. Ambos dieron cero falsos en 1.056 controles nuevos. El 178 queda como candidato de investigación. En el banco principal la precisión entre cifras bajó. Falta verificarlo en grabaciones físicas. [Explorar las predicciones](Research/Ciclos174/Panel.html) · [Consultar el examen 179](Research/Ciclos174/Resultado.json).

Los [ciclos 168–172](Research/Ciclos168/README.md) separaron la reconstrucción de la curva de la confirmación de un T90. En 864 recuperaciones simuladas el 172 dio 170 cifras con 151 aciertos frente a 165 y 147 del 166. Ambos tuvieron cero falsos en 1.056 controles nuevos. El error medio aumentó de 0,232 a 0,261 s y el veto temporal dejó pasar nueve adelantos de al menos medio segundo. Se mantiene el lector habitual. [Explorar los pares y sus curvas](Research/Ciclos168/Panel.html) · [Ver los resultados por condición](Research/Ciclos168/Tablas.md).

Los [ciclos 162–166](Research/Ciclos162/README.md) probaron 1.920 escenarios en 240 manos simuladas. Capilar 166 mantuvo los 132 aciertos del 160 en 864 recuperaciones y repitió el mismo falso en 1.056 controles. Se conserva el lector habitual. En 96 recuperaciones lentas, el RGB sin pérdidas dio 16 aciertos frente a 11 con H.264. [Laboratorio interactivo](Research/Ciclos162/Panel.html) · [Captura experimental del iPhone](Research/Ciclos162/captura/README.md). Falta la prueba física y la validación clínica.

Los [ciclos 156–160](Research/Ciclos156/README.md) compararon captura, compresión y seguimiento en 240 manos simuladas nuevas. El 160 redujo el error medio de 0,208 a 0,195 s frente al 154. Sus aciertos por debajo de medio segundo bajaron de 114 a 113 sobre 864 recuperaciones. Los dos dieron el mismo falso en 1.056 controles. Se conserva el lector habitual. [Explorar los resultados](Research/Ciclos156/Panel.html) · [Patrón de cámara para iPhone](Research/Ciclos156/captura/README.md). La prueba física y la validación clínica siguen pendientes.

En los [ciclos 150–154](Research/Ciclos150/README.md), el 154 obtuvo 132 aciertos en 155 cifras válidas sobre 864 recuperaciones simuladas y cero falsos en 1.056 controles. No superó todas las condiciones de promoción. En las mismas 96 recuperaciones lentas, el lector entregó 8 cifras con H.264 CRF 27 y 18 con RGB sin pérdidas. [Explorar las parejas](Research/Ciclos150/Panel.html). El iPhone incorpora una [prueba opcional de cámara](Research/Ciclos150/captura/README.md) sin T90, pendiente de comprobar en un teléfono físico.

En los [ciclos 144–148](Research/Ciclos144/README.md) se separaron las referencias de halo y falange. En el examen 149 el 148 redujo el error medio y perdió cobertura. En una réplica posterior con 96 manos nuevas el 148-R recuperó ocho aciertos sin añadir falsos y aumentó su error medio en 0,0065 s frente al 148. Una deriva artificial provocó un falso en el detector 148. Se conserva el 85 como referencia experimental. [Laboratorio](Research/Ciclos144/Panel.html) · [Resultados por tramo](Research/Ciclos144/Tablas.md).

En los [ciclos 138–142](Research/Ciclos138/README.md) el lector exige recuperación sostenida antes de combinar una proyección exponencial y una red para estimar el T90. En 1.920 videos simulados mantuvo un falso compartido y no añadió otros. En el reto lento acertó 38 de 42 cifras, frente a 49 de 60 del 85. La pérdida de cobertura impidió sustituir la referencia. [Laboratorio de 34 videos](Research/Ciclos138/Panel.html) · [Tablas](Research/Ciclos138/Tablas.md).

En los [ciclos 132–136](Research/Ciclos132/README.md) se estudiaron los últimos diez puntos de recuperación y la confianza en nueve estimaciones del T90. En el reto de luz y movimiento el 136 acertó 50 de 64 lecturas frente a 43 de 53 del 85. Aumentaron los errores grandes y apareció un falso nuevo en el banco de deriva. Se mantiene el 85 como referencia de investigación. [Laboratorio de 34 videos](Research/Ciclos132/Panel.html) · [Pronóstico del color](Research/Ciclos132/Pronostico.md).

En los [ciclos 126–130](Research/Ciclos126/README.md) se separó la admisión de la fecha propuesta. El 130 acertó 95 de 106 cifras en la prueba general, frente a 88 de 104 del 85. En el desafío de 6 a menos de 8 s acertó 52 de 62 frente a 54 de 59. No añadió falsos y se mantuvo una detención mal interpretada. Sigue el 85 como referencia de investigación. [Laboratorio de los tres bancos](Research/Ciclos126/Panel.html) · [Resultados por tramo](Research/Ciclos126/Tablas.md).

En los [ciclos 120–124](Research/Ciclos120/README.md) se estimó el color residual en trece zonas. El candidato 124 obtuvo 15 aciertos en 19 cifras frente a 10 en 11 del 85 entre 128 recuperaciones lentas simuladas. Se mantuvieron los dos falsos del 85 y uno lo evitaba el 82B. La proporción de aciertos bajó y se mantiene el lector 85 como referencia de investigación. [Abrir laboratorio con 32 videos](Research/Ciclos120/Panel.html).

Los [ciclos 114–118](Research/Ciclos114/README.md) compararon el seguimiento del tejido, las referencias de luz y los errores compartidos de dos relojes. En 384 recuperaciones simuladas, el candidato 117 pasó de 69 a 74 aciertos frente al 85. Conservó los dos falsos del 85 y uno de ellos lo evitaba el 82B. Se mantiene el 85 como referencia de investigación. La guía previa de luz en iPhone es independiente del motor. [Laboratorio local con 28 videos](Research/Ciclos114/Panel.html).

Los [ciclos 108–112](Research/Ciclos108/README.md) probaron referencias de luz, vecindarios del tejido y errores compartidos de dos relojes. El 110 obtuvo 108 aciertos frente a 103 del 85 entre 384 recuperaciones simuladas. Conservó un falso por iluminación que el 82B evitó. Se mantiene el 85 como referencia de investigación. El [laboratorio](Research/Ciclos108/Panel.html) muestra ese fallo y dos desenlaces que dieron archivos idénticos tras la compresión.

Los [ciclos 102–106](Research/Ciclos102/README.md) analizaron qué evidencia había al fechar cada cruce. En calibración, una regla de seguridad bloqueó el 106 por un falso nuevo. Sin ese bloqueo, habría sumado seis aciertos en 384 recuperaciones de la confirmación, todos antes de 4 s, con los mismos cuatro falsos en 576 controles y menor precisión entre las cifras válidas. El [laboratorio de prefijos](Research/Ciclos102/Panel.html) permite ocultar el futuro y comparar la misma detención con y sin deriva cromática. Se mantiene el 85 como referencia experimental.

Los [ciclos 96–100](Research/Ciclos96/README.md) reconstruyeron el cambio de color bajo luz constante en 13 zonas del pulpejo. En 384 recuperaciones simuladas, el 99 obtuvo 88 aciertos frente a 83 del 85. Añadió un falso en 576 controles y empeoró el error desde 6 s. Se conserva el 85 como referencia de investigación. El [laboratorio interactivo](Research/Ciclos96/Panel.html) muestra el falso junto a la misma detención sin el cambio de luz.

Los [ciclos 90–94](Research/Ciclos90/README.md) separaron luz y movimiento en un [laboratorio de 60 ejemplos](Research/Ciclos90/Panel.html). La prueba de confirmación conservó 81 aciertos de 384 recuperaciones y los mismos dos falsos en 576 controles. El error medio de 91 fue de 0,269 s frente a 0,266 s en 85. Se mantiene 85 como comparador de investigación. En el reto factorial, añadir luz móvil redujo de 14 a 5 las cifras obtenidas de las mismas 48 recuperaciones. Las aplicaciones no cambian.

Los [cinco ciclos 84–88 y su confirmación](Research/Ciclos84/README.md) entrenaron 60 redes y compararon siete lectores sobre las mismas 96 manos simuladas nuevas. El 85 dio 109 cifras válidas y 95 aciertos frente a 105 y 92 del 82B en 384 videos positivos. El error subió de 0,256 a 0,265 s. Los dos falsos se mantuvieron en los mismos controles de 576. No se confirmó una mejora conjunta ni se cambió la app. [Laboratorio interactivo](Research/Ciclos84/Panel.html).

La [ronda 83](Research/Optica83/README.md) evaluó la separación de luz y tejido y el anuncio por prefijos. Aumentó la cobertura en rápidos, sustituyó un falso por otro y no superó el protocolo. El diagnóstico de [entrada en grabaciones cortas](Research/Ciclos84/entrada/README.md) distingue el movimiento inicial de una medición completa.

La [ronda 82](Research/Invariancia82/README.md) separó el clasificador del reloj y entrenó con parejas con y sin rebote. En el examen simulado obtuvo 94 aciertos de 480 frente a 75 de 81. El error medio subió de 0,276 a 0,299 s. En lentos ambos mantuvieron 11 aciertos de 160. Compartieron un falso en 720 controles. La aplicación no cambió. [Panel comparativo de 82](Research/Invariancia82/Panel.html).

La [ronda 81](Research/Competencia81/README.md) comparó dos pronósticos de color en 13 zonas del pulpejo. En 240 cruces simulados pasó de 18 a 29 cifras, con 22 aciertos frente a 13 y sin falsos en 480 controles. El error medio en lentos subió de 0,350 a 0,368 s. La versión sigue en investigación. [Panel de pronósticos y prueba sin rebote](Research/Competencia81/Panel.html).

La [ronda 80](Research/Autonomia80/README.md) probó 18 redes en dos cohortes de 100 manos simuladas. El lector ampliado ganó cobertura, pero añadió falsos. En la segunda cohorte 80C redujo el error medio de 0,236 a 0,223 s sobre las mismas nueve cifras, sin aumentar la cobertura. No se modificó la app. [Panel con videos y confirmación](Research/Autonomia80/Panel.html).

La [ronda 79](Research/Temporal79/README.md) comparó relojes temporales y espaciales en 300 manos simuladas nuevas. En lentos consiguió 15 aciertos en 19 mediciones y conservó los nueve falsos del banco completo. El único acierto adicional dependió del rebote posterior. Al quitar las primeras decisiones archivadas, quedaron 7 aciertos en 8 mediciones lentas. La app sigue intacta. [Panel y películas sincronizadas](Research/Temporal79/Panel.html).

La [ronda 78](Research/Observacion78/README.md) evaluó 27 redes en 200 manos simuladas nuevas. Frente a 77C ganó un acierto en 400 cruces y conservó los cinco falsos positivos, pero aumentó el error medio en 0,001 s. El lector sigue en investigación. [Panel de la ronda 78](Research/Observacion78/Panel.html).

La [ronda 77](Research/Frontera77/README.md) ensayó 27 redes sobre dos bancos independientes de 360 manos simuladas en total. La opción conservadora pasó de 54 a 57 aciertos en 720 cruces y de 76 a 79 cifras. Conservó los 19 falsos positivos. Las tres cifras nuevas fueron rápidas. La regla completa no cumplió los criterios de aprobación y la app sigue intacta. [Panel de resultados](Research/Frontera77/Panel.html).

La [ronda 76](Research/Luz76/README.md) separó la luz vecina del color del pulpejo y calibró cuatro relojes. En 640 cruces simulados pasó de 44 a 47 aciertos a menos de medio segundo con las mismas 68 cifras. En la comprobación de 76B, con otros 240 cruces, mantuvo 25 cifras y bajó de 18 a 17 aciertos. No hubo falsos nuevos en 44.320 registros. La cobertura no mejoró en las manos independientes y el lector instalado sigue igual.

La [ronda 75](Research/Especialistas75/README.md) comparó cuatro relojes y un selector aprendido. En 720 cruces simulados conservó las 83 cifras válidas de 74B y pasó de 57 a 58 aciertos sin nuevos falsos. La prueba adicional de 75C mantuvo 32 de 320 cifras válidas. No se confirmó un aumento de cobertura y se conserva la aplicación sin cambios.

La [ronda 74](Research/Revision74/README.md) entrenó 33 redes con tiempos mixtos y añadió una prueba temprana de luz. En la confirmación con 240 cruces simulados, 74B mantuvo las 20 cifras válidas de 73R y pasó de 9 a 11 aciertos a menos de medio segundo. El error medio bajó de 0,576 a 0,496 s. No añadió falsos positivos, pero la cobertura se mantuvo en 8,33 %. El lector continúa en investigación.

La [ronda 73](Research/Trayectorias73/README.md) entrenó 33 redes. En una confirmación independiente con 640 cruces simulados de 6 a 9,5 s, 73B pasó de 39 a 41 cifras válidas y de 21 a 23 aciertos a menos de medio segundo. Conservó cero falsos en 1.280 controles ordinarios y los mismos siete en 1.024 perturbaciones de cámara. Por separado, una segunda lectura de las 39 cifras previas redujo el error medio de 0,690 a 0,475 s. La cobertura de 73B sigue en el 6,41 %. Investigación separada de las aplicaciones Swift.

La [ronda 72](Research/Espectro72/README.md) entrenó nueve redes para comparar las bandas de color del pulpejo. En la confirmación con manos simuladas nuevas, 71 y 72B coincidieron en 37 cifras válidas de 640 rellenos lentos, 21 aciertos con error inferior a 0,50 s y un falso positivo en 1.280 controles. 72A añadió tres cifras y un falso positivo en las pruebas adicionales de iluminación. Ambas variantes permanecen en investigación.

La [ronda 71](Research/Contrastes71/README.md) estudia el registro por textura, el rebote y la separación del tejido y la iluminación. En 640 rellenos lentos nuevos y 1.280 controles simulados, las cifras válidas pasaron de 30 a 37 y los aciertos con menos de 0,5 s de error de 11 a 17. Se conservaron tres falsos positivos. No hubo cifras en los 82 cruces desde los nueve segundos. El prototipo continúa en investigación.

La [ronda 70](Research/Incertidumbre70/README.md) estima la incertidumbre del color que aún falta recuperar. En 640 rellenos lentos simulados, 70C elevó las cifras válidas de 22 a 23 y mantuvo los tres falsos positivos en 1.280 controles. La banda de verde cubrió el 89 % de las manos legibles, pero cayó al 33 % al variar los niveles de detención. El candidato permanece en investigación.

La [ronda 69](Research/Reposo69/README.md) separa la referencia de color de la compresión y mide el tiempo desde la retirada. En la confirmación independiente con 1.536 videos simulados, el candidato 69B añadió tres mediciones con error inferior a 0,5 s sin falsos positivos nuevos. No hubo ganancias en los rellenos de seis segundos o más. Sigue en investigación.

El [laboratorio 61](Research/Secuencias61/README.md) entrenó redes con secuencias de imágenes en tres GPU. En 1.420 rellenos lentos simulados, frente a 60 pasó de 73 a 85 aciertos a menos de medio segundo. Hubo cuatro falsos positivos en ambos lectores sobre 1.136 controles. La versión 61 quedó en investigación porque falló el banco de estrés.

La [ronda 60](Research/Trayectorias60/README.md) sigue 25 zonas del pulpejo y aprende a ponderar once estimaciones del T90. En 4.344 escenarios simulados, frente a 59 en los mismos archivos, las válidas pasaron de 654 a 665 y los aciertos de 439 a 458. El error medio bajó de 0,506 a 0,483 s, con los mismos 23 falsos. Entre 8 y 10 s hubo un único acierto de 238 cruces. El [lector de investigación](Research/Trayectorias60/Metodo.md) permanece separado de las aplicaciones Swift.

La [ronda 59](Research/Huella59/README.md) reconstruye la huella de compresión en 25 zonas y mide cuánto persiste. En 4.344 MP4 simulados, las válidas pasaron de 618 a 621 y los aciertos de 426 a 429, con los mismos 13 falsos de 58B. Las tres incorporaciones se concentraron en el primer examen. La réplica no añadió cifras. El [tratado](Research/Huella59/Tratado.md) compara las políticas 50 a 59, cinco arquitecturas y [fuentes externas](Research/Huella59/datos/Referencias.json). El laboratorio es independiente de las aplicaciones Swift.

La [ronda 58](Research/Final58/README.md) estudia [cómo cambian los gradientes](Research/Final58/Gradientes.md) entre 25 zonas del pulpejo. En 3.904 videos simulados, el reloj redujo el error medio de 0,451 a 0,445 s con las mismas 521 válidas y nueve falsos. En otra serie de 1.584 videos, 58B pasó de 218 a 219 válidas y de 151 a 152 aciertos con los mismos dos falsos que 57. La ganancia de cobertura depende de un solo caso. Prototipo local de investigación sin validación clínica.

La [ronda 57](Research/Contrafactual57/README.md) reconstruye cómo habría cambiado el contraste del pulpejo sin el destello. En 4.880 videos simulados las válidas pasaron de 569 a 575, los aciertos a menos de medio segundo de 405 a 408 y el error medio de 0,444 a 0,437 s. Persistieron los mismos ocho falsos positivos. El [estudio de gradientes](Research/Contrafactual57/Densidad.md) compara 25, 49 y 81 puntos, con un ensayo independiente que incluye recuperación parcial. La detección de cambio por sí sola no autoriza un T90. Solo investigación local.

La [ronda 56](Research/Persistencia56/README.md) compara un cambio persistente con un brillo que se desplaza. En 5.056 videos simulados, las lecturas válidas pasaron de 569 a 583 y los aciertos con error inferior a medio segundo de 395 a 417. Los mismos 13 videos produjeron falsos positivos. La [inversión de la luz](Research/Persistencia56/Optica.md) todavía altera el T90. Es un lector local de investigación, separado de las aplicaciones de macOS y iPhone.

La [ronda 55](Research/Propagacion55/README.md) estudia cómo se propaga el color entre 25 zonas. En cinco exámenes con 5.216 videos simulados, las cifras válidas pasaron de 607 a 625 y los aciertos de 403 a 425, con los mismos 12 falsos positivos. Al invertir un reflejo sin cambiar el tejido, [la dirección estimada cambió con la luz](Research/Propagacion55/Gradientes.md) en 34 de 36 manos comparables con onda. La versión de investigación se distribuye por separado de las aplicaciones.

La [ronda 54](Research/Eleccion54/README.md) compara la estimación de 53 con una lectura anatómica del centro y el borde del pulpejo. En el examen principal de 2.880 simulaciones pasó de 453 a 470 cifras válidas y de 294 a 337 aciertos con error absoluto inferior a 0,50 s. Se mantuvieron los mismos cinco falsos positivos. El primer ensayo de transferencia empeoró en error medio y su réplica mejoró. El [estudio de gradientes](Research/Eleccion54/Hallazgos.md) separa la velocidad local de la propagación entre vecinos. Estos experimentos se ejecutan fuera de las aplicaciones y carecen de validación clínica.

La [ronda 53](Research/Confianza53/README.md) aprende qué relojes combinar y cuándo volver a mirar el mismo tejido. En 2.880 videos simulados, las cifras válidas subieron de 396 a 417 y los aciertos con error menor de 0,50 s de 244 a 273, con los mismos cinco falsos positivos. El error medio absoluto bajó de 0,540 a 0,506 s. En la prueba de transferencia subió de 0,525 a 0,546 s. Entre 8 y 10 s no se logró ningún acierto de 53 en los cuatro bancos de prueba. Prototipo local de investigación sin validación clínica ni cambios en las apps nativas.

La [ronda 52](Research/Espera52/README.md) reconoce la forma de recuperación del pulpejo, combina relojes y puede aplazar la primera decisión sobre el mismo tejido. En 2.304 videos simulados, frente a 51, las válidas pasaron de 349 a 380, los aciertos con error menor de 0,50 s de 213 a 246 y los falsos de 21 a 3. Los aciertos antes de cinco segundos adicionales bajaron de 195 a 189. En una prueba separada de otros 384 videos se conservaron dos falsos. No hubo aciertos entre los 201 cruces de 8 a 10 s de ambas pruebas. Es un [lector local de investigación](Research/Espera52/Metodo.md) sin validación clínica. Las aplicaciones nativas mantienen sus motores.

La [ronda 51](Research/Centro51/README.md) incorpora al T90 el centro óptico del blanqueamiento y sigue la misma región estimada de piel. En 2.880 videos simulados obtuvo 406 mediciones válidas entre 1.920 cruces, frente a 384 con 50. El error absoluto medio bajó de 0,705 a 0,612 s y los aciertos bajo 0,50 s subieron de 209 a 242. Persistieron los mismos nueve falsos. La [auditoría de los errores](Research/Centro51/datos/errores.json) encontró dos pares de videos con píxeles idénticos al responder y desenlaces distintos. Es un prototipo local de investigación separado de las apps nativas.

La [ronda 50](Research/Densidad50/README.md) compara entre 9 y 1.089 posiciones sobre el pulpejo, tres cadencias y hasta 153 referencias de luz. En 1.152 videos simulados añadió 19 mediciones y 13 aciertos con los mismos dos falsos que 49. El error medio pasó de 0,517 a 0,524 s. En otras 576 tomas se detectó una limitación de localización con presión lateral. El [centro basado en el cambio de color](Research/Densidad50/PlanCentro.md) se evalúa por separado y todavía no interviene en el T90.

La [ronda 49](Research/Optica49/README.md) incorpora una red correctora del brillo, una comparación de relojes y pruebas controladas de compresión. En 3.696 escenarios simulados de 1.032 manos añadió 31 mediciones y 26 aciertos con los mismos 38 falsos que 48T. Los lectores experimentales de 49 y 50 se ejecutan localmente en Python. Las aplicaciones instaladas conservan sus motores.

La [ronda 48](Research/Huella48/README.md) estudia los primeros 10 s con 25 puntos de contacto, controles de luz y una segunda lectura de los 9 puntos interiores. Las pruebas separan la precisión del reloj, la cobertura y los cierres falsos. El [método](Research/Huella48/Metodo.md) y los lectores experimentales se ejecutan localmente en Python. Las aplicaciones de Mac e iPhone conservan su motor.

La [ronda 47](Research/Innovacion47/README.md) centra la evaluación en los primeros 10 s desde la retirada. En dos series con 1.920 videos simulados, 47 confirmó 251 de 960 cruces frente a 244 con 46. Hubo 140 y 132 aciertos con error inferior a 0,50 s y los mismos 13 cierres falsos. Tras una pausa solo 2 de 288 casos alcanzaron esa precisión con 47. El [mapa y los límites de la medición](Research/Innovacion47/Criterio.md) explican qué podemos inferir a partir del color. El pronóstico de 47 permanece en investigación.

El resumen del pulpejo en el código de Mac e iPhone limita los tiempos prolongados a **≥10 s** o **≥8 s** si el registro termina entre los dos plazos. Solo se muestra ese límite si lo respaldan el cruce y el ajuste, con meseta y señal aceptadas. Una lectura sin confirmar no implica que se haya superado el plazo. Los detalles de la curva y el CSV conservan los datos técnicos. Esta presentación no cambia las indicaciones de grabación.

La [ronda 46](Research/Frontera46/README.md) separa el pronóstico de la confirmación del T90. En 192 parejas simuladas al 89 y 90 %, el reloj conservó la cobertura y los falsos de 45E, pero el error medio pasó de 1,54 a 1,59 s. En otras 60 mediciones comunes bajó de 2,03 a 1,92 s. La variante rápida perdió cobertura y produjo cierres prematuros. El [estudio del criterio visual](Research/Frontera46/Evidencia.md) incluye un protocolo para registrar el fotograma en que una persona detiene el cronómetro. Las aplicaciones mantienen su motor.

La [ronda 45](Research/Umbral45/README.md) estudia recuperaciones lentas que se detienen entre el 88 y el 91 %. En la última prueba con 192 pares simulados, 45E confirmó 19 cruces frente a 13 de 44. Ambos sumaron nueve falsos positivos. Al considerar solo videos sin cruce, los falsos pasaron de ocho a nueve. El error absoluto medio aumentó de 1,59 a 2,14 s. En 48 parejas que se diferenciaban únicamente entre 89 % y 90 %, 45E distinguió una. Los lectores permanecen en investigación.

La [ronda 44](Research/Tejido44/README.md) fija la región del pulpejo y añade un reloj para recuperaciones rápidas. En 2.280 videos sintéticos obtuvo 82 aciertos con error menor de 0,50 s y 10 falsos cierres frente a 76 y 12 de 41C. La cobertura global pasó de 190 a 188 mediciones válidas entre 1.020 cruces. En las dos series rápidas, con hasta 4,5 s adicionales, los aciertos pasaron de 10 a 24. Sigue en investigación y no modifica la app.

La [ronda 43](Research/Evidencia43/README.md) compara el cambio de color con el simple paso del tiempo en 1.248 videos sintéticos. Los cierres falsos bajaron de 12 a 6, con 70 mediciones válidas frente a 81 y 21 aciertos por debajo de 0,50 s frente a 25. Se conserva 41C como referencia de laboratorio. La nueva lógica sigue en investigación y carece de validación clínica.

El [piloto de la ronda 42](Research/Pausas42/README.md) compara tres reglas para distinguir pausas de recuperación completa en 180 videos simulados. 41C y la regla combinada obtuvieron tres aciertos con error menor de 0,50 s y ningún cierre falso. La combinación perdió una medición válida. Se conserva 41C como referencia experimental.

La [ronda 41](Research/Color41/README.md) estima el color final del pulpejo y su incertidumbre. En 528 videos simulados, 41C redujo el error medio de 1,48 a 1,13 s en los 22 rellenos de 10 a 18 s que ambos motores midieron con hasta 4,5 s adicionales. En el video completo pasó de 61 a 59 cifras válidas sobre 280 y de 19 a 21 aciertos con error menor de 0,50 s. Persistió un cierre falso. El resultado es experimental y no modifica las aplicaciones.

La [ronda 40](Research/Estados40/README.md) estima si el pulpejo sigue recuperando color, alcanzó el 90 % o está en pausa. En 368 videos simulados de réplica, 40B redujo las etiquetas erróneas de «terminado» de 8 a 1 en 6.256 observaciones regulares. Dio 39 cifras y acertó en 5 con error inferior a 0,50 s. En una revisión retrospectiva de 1.220 videos anteriores, 40C permitió medir 131 de 620 recuperaciones tras el cruce frente a 112 con 39C. Ambos dieron dos cifras falsas. El error no bajó en los videos largos compartidos. Los lectores de esta ronda permanecen en el laboratorio.

La [ronda 39](Research/Anclaje39/README.md) fija juntos la retirada y el T90 para que prolongar una toma no cambie una cifra confirmada. En la tercera prueba, al añadir de 1 a 4,5 s tras el 99 % de recuperación simulada, se midieron 40 de 142 videos prolongados frente a 19 con el lector 38 con confirmación. Ambos acertaron al menos una vez en 10 videos. El error medio por corte medido subió de 0,837 a 1,130 s. Hubo la misma lectura prematura en ambos lectores en 6.466 cortes negativos. Los lectores de esta ronda siguen en el laboratorio.

La [ronda 38](Research/Prolongado38/README.md) estudia T90 mayores de 10 s en videos simulados. Con 1, 3 y 4,5 s adicionales después del T90, el error absoluto medio bajó de 2,100 a 1,215 s en los mismos 147 cortes medidos de 960. Los aciertos con error inferior a 0,50 s pasaron de 11 a 43. En el examen y la réplica se conservaron las cuatro lecturas prematuras de 37. El selector experimental del Mac usa confirmación adicional, que bloqueó esas cuatro a costa de perder aciertos. La cobertura y la estabilidad al prolongar el video siguen siendo insuficientes para cambiar las aplicaciones.

La [ronda 37](Research/Lentos37/README.md) estudia rellenos de 6 a 12 s. Con 3 s adicionales después del T90, los aciertos con error menor de 0,50 s pasaron de 1 a 10 en 240 videos simulados. Con 3 s adicionales tras el T99 pasaron de 14 a 21 en 236 videos. No hubo falsas alarmas en 492 controles, emisiones previas al cruce ni cifras en 192 recuperaciones incompletas. Con 1 s adicional desde T90 fallaron las seis cifras emitidas. El lector sigue en el laboratorio sin modificar las aplicaciones ni la guía de grabación.

La [ronda 36](Research/Final36/README.md) prueba cuánto video adicional hace falta tras la recuperación. Conserva el T90 y usa T99 como aproximación al color recuperado solo en la evaluación. Con 3 s adicionales desde el T99, el nuevo lector midió 73 de 320 casos y acertó 55 con error inferior a 0,50 s. El lector 35 protegido midió 23 y acertó 8. En 36 no hubo alarmas en 320 controles simulados, pero la cobertura en rellenos lentos sigue baja. En otra prueba la parada automática acertó en 10 de 18 avisos sobre 80 recuperaciones. Continúa como experimento independiente de las aplicaciones.

La [ronda 35](Research/Tejido35/README.md) separa el reflejo móvil del cambio de color del tejido y observa hasta 21,25 s después de la retirada. En 960 recuperaciones simuladas, 35 y la variante de gemelos de 34 emitieron 587 cifras. Los aciertos con error inferior a 0,50 s pasaron de 204 a 217. En 392 lecturas de 6 s o más, el error absoluto medio bajó de 1,42 a 1,17 s. Ambos tuvieron 12 falsas alarmas en 1.120 controles. Con otros 560 controles de luz intensa, el total fue de 34 alarmas para el lector anterior y 32 para el nuevo. Los finales cercanos, las grabaciones breves y la pérdida de precisión en algunos bancos históricos siguen limitando su uso. La herramienta experimental se abstiene si falta la ventana completa. El motor de las aplicaciones no cambió.

La [ronda 34](Research/Espacio34/README.md) combina posición y tiempo en dos mallas del pulpejo. En 1.152 maniobras simuladas nuevas subió de 279 a 362 aciertos con error inferior a 0,50 s, sin alarmas en 1.440 controles. En una réplica independiente de 768 maniobras, la variante entrenada con pares de ruido pasó de 172 a 267 aciertos frente a 33. Ambos lectores tuvieron las mismas dos falsas alarmas en 896 controles. La pérdida de precisión en escenarios históricos y la baja sensibilidad a finales lentos próximos mantienen esta variante en investigación. Las aplicaciones conservan su motor anterior.

La [ronda 33](Research/Piloto33/README.md) compara siete representaciones de color y tiempo e investiga los finales lentos. En 1.152 recuperaciones simuladas nuevas subió de 422 a 479 aciertos con error inferior a 0,50 s. Ambos lectores dieron cero falsas alarmas en 1.568 controles. Al repetir el examen de la ronda 31 bajó de 725 a 663 aciertos. El piloto se conserva en investigación, separado del motor de las aplicaciones.

La [ronda 32](Research/Anatomia32/README.md) comprueba si el reloj comienza y termina sobre el pulpejo que recibió la presión. En 800 recuperaciones sintéticas con varios dedos, el lector de 31 emitió 501 cifras y acertó 236 con error inferior a 0,50 s. La nueva red con comprobación del contacto emitió 539 y acertó 363. Cuando solo cambiaba de color el vecino, las falsas alarmas bajaron de 385 a cero en 2.000 controles. Aun con el centro bien situado, una cuadrícula incluyó parte del vecino en 17 lecturas. La prueba es experimental y las aplicaciones mantienen el lector de 2.1.16.

La [ronda 31](Research/Estabilidad31/README.md) estudia la repetibilidad y qué parte del video usar para estimar el color de reposo. En el último examen sintético, sobre las mismas 877 lecturas de 1.344 recuperaciones, los aciertos con error inferior a 0,50 s pasaron de 398 con la referencia corta a 440 con una mezcla fija y 447 con la mezcla adaptativa. Las tres estrategias conservaron los mismos tres falsos positivos en 336 controles. La mayor ganancia se observó en tiempos de 8 s o más y se perdieron cuatro aciertos entre 6 y menos de 8 s frente a la referencia corta. El lector permanece en investigación.

La [ronda 30](Research/Ritmo30/README.md) estudia la recuperación tardía, la repetibilidad y el costo de cálculo. En dos exámenes simulados con 5.400 recuperaciones, los aciertos con error inferior a 0,50 s aumentaron de 1.479 a 1.593. En 3.264 controles, los falsos positivos bajaron de 291 a 62. La cobertura pasó del 63,1 % al 62,4 %. La ventaja en las recuperaciones lentas no se reprodujo de manera consistente. El lector permanece fuera de las aplicaciones de macOS y iPhone.

La [ronda 29](Research/Temporal29/README.md) estudia por qué se adelantaba la medición de rellenos lentos. En cuatro exámenes simulados, entre 2.181 señales de 6 s o más se leyeron las mismas 1.486. Los aciertos con error inferior a 0,50 s aumentaron de 391 a 543 y el error absoluto medio bajó de 1,288 a 1,113 s. Se conservaron los 95 falsos positivos en 1.548 controles. Por debajo de 6 s hubo 13 aciertos menos. El nuevo estimador sigue dependiendo del inicio de la recuperación y permanece en el laboratorio.

La [ronda 28](Research/Adaptacion28/README.md) adapta el uso de la luz de la falange a cada video. En el ensayo final de 1.440 simulaciones, 28D obtuvo 272 aciertos con error inferior a 0,50 s frente a 256 de 27, con las mismas 663 lecturas de 1.080 señales y 42 falsos positivos en 360 controles. La relectura de siete bancos detectó un retroceso en los tiempos de 6 s o más. El modelo sigue en investigación.

La [ronda 27](Research/Densidad27/README.md) incorpora densidad óptica aparente y zonas de comprobación en la falange. Sobre 815 lecturas de 1.200 señales simuladas, el error absoluto medio bajó de 0,556 a 0,484 s y los aciertos con error inferior a 0,50 s aumentaron de 467 a 529. Se conservaron los dos falsos positivos de 900 controles. En un reto separado de luz localizada, el filtro 27B dejó 70 falsos positivos en 240 controles. Ambos estimadores continúan en investigación.

La [ronda 26](Research/Temporal26/README.md) intercambia los tiempos de relleno y reflejo con ruido independiente. En 1.008 señales simuladas, 26C aumentó los aciertos con error inferior a medio segundo de 295 a 382. La sensibilidad al reflejo sigue por encima de la meta de 0,20 s. El laboratorio permanece separado de la app.

La [ronda 25](Research/Temporal25/README.md) analiza el cambio de color, la iluminación y el movimiento conjuntamente. La confirmación sintética mejoró los aciertos en las mismas lecturas. La sensibilidad al reflejo lento sigue por encima del objetivo. Se mantiene fuera de la app.

La [ronda 24](Research/Optica24/README.md) estima la orientación 3D, separa dos componentes de color y compara la compensación de cámara en dos bancos sintéticos. El error con reflejos lentos y la sensibilidad al lado de la luz mantienen el lector en investigación.

El [laboratorio de la ronda 23](Research/Optica23/README.md) simula la superficie 3D del dedo, la absorción de luz por el tejido y la respuesta de la cámara. Distingue el T90 del color del T90 de la sangre simulada. El lector experimental se mantiene fuera de la aplicación por los errores con reflejos.

El [laboratorio de la ronda 22](Research/Curva22/README.md) analiza nueve zonas, la luz, el movimiento y el dedo vecino. Incluye pruebas con intervenciones emparejadas y un estimador independiente que permanece fuera de la aplicación.

## Alcance de esta versión

La compilación 36 mantiene el **T90 del pulpejo**. El reloj arranca al empezar a retirarse el dedo que presiona. El cruce ocurre cuando el color recorre el 90 % del camino desde el tono más pálido visible hasta el color final estimado. Si el vídeo termina demasiado pronto puede parecer que el pulpejo se recuperó antes. Graba 1 a 2 s con el pulpejo descubierto antes de presionar y al menos 10 s después de soltar. Si a los 5 s sigue cambiando, graba 15 s después de soltar.

Cuando el único impedimento es que se repite el color en varios cuadros o que el cruce discrepa del ajuste, un modelo puede ofrecer una segunda lectura en **Ver T90 y motores → Comprobación experimental → Ver cruce de investigación**. Solo se ofrece para ciertos cruces observados de 5 a 10 s. El intervalo sigue siendo el resultado principal. Si dos comprobaciones detectan indicios de reflejo, la app destaca el aviso.

En [las pruebas simuladas de 2.1.16](Research/Cifras17/README.md) se conservaron las 66 cifras principales en 2.400 recuperaciones generales y los cinco falsos positivos en 1.200 controles. Un destello produjo una cifra falsa en ambas versiones. En dos series lentas separadas se mantuvieron 67 cifras en 480 recuperaciones y se pudieron consultar otros 19 cruces. Los 19 quedaron dentro del margen técnico. La ganancia en las series generales fue insuficiente para cambiar el resultado principal.

### Antecedente de 2.1.15

La compilación 35 mantiene el **T90 observado en el pulpejo desde el primer movimiento de retirada**. En **Ver T90 y motores** aparece un aviso si la evolución del color sugiere un reflejo fijo. Cuando hay datos suficientes puedes abrir **Rango experimental** y revisar los límites en el vídeo. El modelo se aplica después de seleccionar el dedo y cerrar la medición. El resultado principal, su intervalo y los criterios de rechazo se conservan.

En las [dos series generales simuladas](Research/Color16/README.md) se interpretaron 332 de 960 recuperaciones. Hubo 24 cifras, de las cuales 18 quedaron dentro del margen técnico. En las mismas 332 lecturas, el intervalo original incluía el tiempo de referencia en 303 casos. Usando la alternativa cuando estaba disponible, lo incluía en 315. Hubo 18 aciertos adicionales y 6 retrocesos. Se mantuvieron cuatro falsos positivos entre 480 controles, todos intervalos. **Puede haber reflejos sin aviso y el rango experimental puede excluir el tiempo real.**

## Simulador del pulpejo

El [laboratorio de la ronda 15](Research/Factores15/README.md) permite variar la luz, la compresión, los cuadros duplicados, el operador y los dedos vecinos. Incluye un visor local con dos tomas sincronizadas y conteo mental opcional. En la nueva serie general, la app interpretó 336 de 960 recuperaciones y dio 23 cifras, 21 en margen. En la serie específica de 5 a 10 s, la regla experimental para el color repetido habría añadido doce cifras y dos errores. Se mantiene fuera de la aplicación. Las dos series tienen diseños diferentes.

### Antecedente de 2.1.14

La compilación 34 mantiene el **T90 observado desde el inicio de la retirada**. «Ver T90 y motores» compara la predicción de fragmentos omitidos con curvas exponenciales, de potencia y de dos componentes cuando la discrepancia con el ajuste es el único impedimento y se cumplen los controles. Si hay indicios de retraso por luz, permite revisar el cruce del verde y el principal. La ausencia de aviso no garantiza exactitud.

En [2.400 escenas nuevas](Research/Curvas14/README.md), las dos propuestas de cifra adicional estuvieron dentro del margen técnico. Se exigían al menos diez para activar esa vía. Se mantienen las 66 cifras anteriores en 1.440 recuperaciones completas, con 7 fuera del margen. Hubo cuatro falsos positivos, todos intervalos, entre 720 controles. Ninguno de los 240 videos cortados recibió cifra. Las comparaciones nuevas se muestran como investigación y no modifican la zona ni el resultado principal.

### Antecedente de 2.1.13

La compilación 33 añade **T90 entre cambios** en **Ver T90 y motores**. Conserva el **cruce observado al 90 % desde el primer movimiento de retirada** como referencia principal. Si algunos píxeles permanecen iguales mientras otras zonas cambian, la app puede calcular una segunda estimación por interpolación. Los botones **Ver observado** y **Ver estimación** permiten comparar los dos momentos del mismo vídeo.

En el [ensayo de 1.600 escenas simuladas](Research/Sesgo13/README.md), el cálculo alternativo redujo el error medio y la tendencia a medir de más en los originales de las tres series. En las 320 escenas de cierre hubo 26 cifras entre 200 recuperaciones completas originales. El error absoluto medio pasó de 0,137 a 0,119 s al usar la estimación cuando estaba disponible. Dos cifras quedaron fuera del margen con ambos métodos. En una copia comprimida de la réplica, la estimación adelantó demasiado un cruce. Por eso se mantiene como comparación experimental. Usa el archivo original de la cámara.

### Antecedente de 2.1.12

La compilación 31 mantiene el **T90 observado en el pulpejo desde el primer movimiento de retirada del operador**. En **Ver T90 y motores → Color cerca del 90 %** se pueden revisar las pausas de color y las diferencias con el verde, la luminosidad y el tramo inicial de la recuperación. Si aparece un aviso sobre el cruce, revisa el archivo original de la cámara. La concordancia entre canales tampoco garantiza la exactitud.

En algunas recuperaciones de al menos 5 s con contraste desigual o cuadros repetidos, la app puede añadir una cifra al intervalo si coinciden las comprobaciones de identidad, color y tiempo. En la [confirmación con 320 escenas simuladas](Research/Cruce12/README.md), las cifras en 200 recuperaciones completas originales pasaron de 19 a 22. Las tres nuevas quedaron dentro del margen técnico y proceden de un grupo con varios dedos, luz estable y contraste desigual inducido. Se mantuvieron tres cifras fuera de margen y un falso positivo en 100 controles originales. La cobertura puntual del grupo general y de las copias recomprimidas se mantuvo igual. Aún falta medir el rendimiento con maniobras reales de referencia.

### Antecedente de 2.1.11

La compilación 29 conserva el **T90 observado en el pulpejo desde el primer movimiento de retirada**. Comprueba si los cambios en los canales rojo, verde y azul también son compatibles con un reflejo. Si aparece **Posible reflejo**, conviene repetir con luz difusa aunque el color se haya estabilizado. En **Ver T90 y motores** se puede revisar cuántas de las cuatro zonas activaron el aviso.

Para algunos cruces de 5 s o más con contraste desigual, la app vuelve a comprobar el tiempo con distintos grupos de cuadros y con las diagonales del mismo pulpejo. Si hay suficiente información, puede presentar una cifra junto al intervalo. **Usa el archivo original de la cámara.** La ventaja desapareció al volver a comprimir las tomas que ganaron una cifra.

En la [réplica de 1.600 simulaciones](Research/Optica11/README.md), ambas versiones dieron 412 lecturas en 720 recuperaciones completas. Las cifras pasaron de 73 a 80. Las siete nuevas quedaron en margen y proceden del grupo lento con varios dedos, luz estable, contraste desigual inducido y poca compresión. En el grupo general se mantuvieron 36 cifras en 480 recuperaciones. Quedaron 11 cifras fuera del margen y dos falsos positivos en 800 controles, ambos con aviso. El error medio puntual con guantes pasó de 0,1506 a 0,1519 s. Sigue sin demostrarse una mejora general de la exactitud o una ventaja sobre observadores humanos.

### Antecedente de 2.1.10

En **Ver T90 y motores** se puede revisar el seguimiento del pulpejo. La app comprueba si la punta coincide con la que se veía en reposo y cuántos dedos vecinos se distinguen al final. Si detecta dos retiradas opuestas, una trayectoria ambigua o una segunda recuperación compatible, se abstiene de medir. Se mantiene el inicio en el primer movimiento del operador.

En la [confirmación con 1.000 vídeos simulados](Research/Identidad/README.md), la compilación 26 conservó 352 lecturas entre 600 recuperaciones. Las cifras puntuales pasaron de 62 a 74. **Con varios dedos se pasó de 53 a 65 cifras en 480 recuperaciones**. Las doce incorporaciones quedaron en margen. Once proceden de un grupo con contraste desigual inducido. No hubo nuevas cifras en recuperaciones a partir de 5 s. En ambas versiones quedaron siete cifras fuera del margen, un falso positivo por doble destello entre 320 controles y cero cifras en 80 recortes.

El valor principal sigue siendo el cruce observado al 90 %. Si el único obstáculo es una diferencia de contraste entre zonas, se exige además una coincidencia clara con el reposo, concordancia entre las seis parejas de sectores y estabilidad al alternar cuadros. La app comprueba cuánto tiempo repiten el mismo color los cuatro sectores. Conserva el intervalo si las repeticiones, el muestreo y la discrepancia entre métodos dejan demasiada incertidumbre para una cifra.

### Antecedente de 2.1.9

La [prueba de cobertura de 2.1.9](Research/Cobertura/README.md) pasó de 218 a **221 lecturas en 480 recuperaciones simuladas**. Las tres nuevas fueron intervalos. Las 18 cifras puntuales y el único falso positivo entre 720 controles permanecieron idénticos. De las 221 bandas, 21 dejaron fuera la referencia. La cobertura y la precisión siguen siendo limitadas. No se ha demostrado una mejora de la exactitud.

**Ver T90 y motores** explica ahora todos los motivos que impiden una cifra. Tras ciertos rechazos se comprueba la geometría del dedo, el cambio de color por zonas o la iluminación vecina. Si la verificación tiene éxito, la app solo ofrece un intervalo. El análisis sigue siendo local.

### Antecedente de 2.1.8

En una prueba independiente anterior con 800 maniobras simuladas de 0,3 a 8 s se obtuvieron 153 lecturas y solo 9 cumplieron la regla interna para cifra puntual. **Siete de esas nueve superaron el margen de error del laboratorio**. En 41 de 153 lecturas, el intervalo tampoco contuvo el tiempo simulado. La presencia de una meseta o el acuerdo entre métodos no garantizan una duración precisa. Los resultados de esta rama se conservan para investigación.

El panel muestra primero el estado del color y las limitaciones de la toma. **Ver T90 y motores** abre la comparación experimental. El valor principal sigue siendo el cruce observado al 90 % desde el primer movimiento de retirada. Las posiciones del reproductor corresponden al vídeo y no son duraciones de relleno.

Consulta el [informe de seguimiento y codificación](Research/Seguimiento/README.md) y el [plan de pruebas](Research/Seguimiento/Plan.md). Todos los indicadores de rendimiento corresponden a simulaciones.

## Motores según el vídeo

En **Pulpejo**, pulsa **Ver T90 y motores** para revisar el cruce observado, el ajuste con asíntota libre y el ajuste con meseta fija. Capilar selecciona un método de contraste o explica por qué se abstuvo. El T90 principal, el reloj desde la retirada y los vetos anatómicos se conservan. Una selección experimental no autoriza por sí sola una cifra puntual.

El [estudio de 2.1.7](Research/Motores/README.md) compara los métodos en 2.080 vídeos simulados nuevos y revisa 3.280 simulaciones anteriores. La ventaja depende del tipo de curva y la duración del vídeo. La selección no ha demostrado superioridad general.

## Investigación del T90

La [evaluación del reloj y de la señal](Research/T90/README.md) incluye tiempos conocidos de 0,4 a 8 s, pruebas de truncamiento y dos rutas de lectura del vídeo. La aplicación conserva el cruce observado al 90 % como referencia principal. En **Ver T90 y motores** se puede consultar por separado el ajuste experimental de la curva y su intervalo. La [comparación de métodos y los límites de la versión 2.1.6](Research/Estabilidad/README.md) incluye las pruebas de meseta, temporización e incertidumbre. Consulta también el [protocolo de evaluación propuesto](Research/T90/Protocolo.md).

## Medir un video

1. Abre Capilar y conserva el modo **Pulpejo**. Puedes probar un ejemplo artificial con **Simular el pulpejo** o elegir un MOV o MP4.
2. Orienta la cara palmar de la punta del dedo hacia la cámara y muestra el primer pliegue. Si hay varios dedos, deja espacio entre ellos. Busca un fondo liso que contraste con la piel y una luz estable sin reflejos. Se admite orientación horizontal o vertical.
3. Graba **1–2 s de reposo** con el pulpejo descubierto y aplica la presión de tu protocolo. El operador puede cubrir el pulpejo con su dedo descubierto o enguantado. La piel del pulpejo examinado debe quedar expuesta tras la retirada. El programa necesita varios fotogramas iniciales cubiertos y un tramo final estable. No exige que se vea cuándo comenzó la presión ni un tiempo concreto de compresión.
4. Conserva el archivo original con la mayor calidad de captura disponible. Evita recomprimirlo. Usa el video a velocidad original, con un máximo de 40 s y al menos 15 cuadros/s. Es preferible disponer de 30 cuadros/s o más. Si es posible, fija la exposición y el balance de blancos. Tras soltar, graba **al menos 10 s** sin mover el dedo ni la cámara. Si a los 5 s el color aún no ha vuelto, graba **al menos 15 s en total tras soltar**. Una toma que termina mientras aún cambia puede dar un tiempo artificialmente corto. Se necesitan más de dos segundos de video y 33 muestras como mínimo. Una grabación muy larga o de frecuencia muy alta puede superar el presupuesto del decodificador.
5. Revisa las marcas del resultado. Los botones se refieren a la posición en el vídeo. La curva y la duración se cuentan desde la retirada. El primer botón muestra el inicio detectado de la retirada, el segundo el despeje, el tercero el máximo de palidez visible y el cuarto el retorno al 90 %. En el video, el círculo verde debe seguir la cara de la huella y el azul una zona cercana de la misma falange. Descarta la estimación si el círculo cambia de dedo o incluye el guante.
6. En **Lectura ciega** se marcan los tiempos antes de conocer la estimación automática. El retorno visual y el óptico pueden diferir. Una grabación del ejemplo exportado y reabierto como archivo puede no quedar marcada como simulada.

## Interpretar el resultado

La banda azul muestra el rango de color de los cuatro cuadrantes. El área ámbar marca el intervalo técnico del cruce, limitado en el gráfico al tiempo filmado. El fondo verde identifica el tramo de color estable. El botón **Color estable desde** permite revisar el cuadro correspondiente.

- Con meseta y suficiente precisión, se muestra el T90 desde la retirada con su intervalo.
- **Meseta no alcanzada** indica pendiente residual o desacuerdo con la asíntota. **Meseta sin confirmar** indica que faltó evidencia suficiente. **Precisión limitada** indica que el color se estabilizó pero no se justifica una cifra puntual.
- En estos casos los rangos son experimentales. Pueden excluir el tiempo real, sobre todo si la toma es breve o si hay una componente lenta. No se garantiza un límite inferior físico.
- **Motores** muestra la comparación con el ajuste experimental cuando se puede estimar. El reposo inicial solo sirve de comprobación. El ajuste no cambia el evento T90, la región ni la retirada.

La duración principal es el tiempo del retorno sostenido al 90 % menos el primer movimiento estimado de retirada. Durante la oclusión corre el reloj y no se asigna un color a la piel oculta. El primer movimiento puede diferir de la liberación física. La cámara no mide fuerza.

El contorno de la falange se sigue hacia atrás desde el final. Se verifican el pliegue palmar, la oclusión por el operador y la continuidad de la región. La red de uñas actúa como veto sobre el tejido destapado. Se intenta evitar una segunda maniobra o dos pulpejos activos. El seguimiento puede fallar con sombras, manos superpuestas, reflejos o fondos parecidos a la piel.

Tras el despeje, el recorrido hacia delante debe recuperar la misma trayectoria. Cuando hay más dedos, se comprueba su orden lateral y se compara el cambio de color de cada punta con el de su propia falange. Si se pierde la identidad, la app evita elegir otro dedo por tener una curva más limpia. Un vecino que la segmentación no distingue puede pasar inadvertido.

### Concordancia de cuatro zonas

Se conserva la señal central 100 × ln(verde / rojo) como control de calidad y para ubicar el pico visible. Los cambios locales de iluminación, la evolución de los tres canales y el color de la zona vecina se comprueban por separado. Cuando el control de iluminación es compatible con un cambio multiplicativo común de intensidad se corrigen los tres canales con una misma ganancia por cuadro.

El disco palmar se divide en cuatro cuadrantes disjuntos y orientados con el eje del dedo. Para cada uno se proyecta el color RGB sobre la dirección que une su referencia final, la mediana de los últimos 0,38 s, con el color del pico. La escala se normaliza por cuadrante. Así, el más brillante no domina. Se aplican una mediana temporal y un suavizado local de duración acotada. Cada zona se compara con la mediana de las otras tres. Se comprueban la amplitud, la estabilidad final, el desacuerdo entre curvas, la dispersión de cruces y los adelantos persistentes de una mitad frente a la otra. Si el azul sigue de cerca al verde y los círculos de control discrepan se requiere otra comprobación independiente de los tiempos.

La línea verde del gráfico representa la mediana de las cuatro señales ajustada por regresión isotónica después del pico. Se requiere un cruce del 90 % respaldado por la señal observada durante unos 0,16 s y un tramo posterior de al menos 0,33 s. La franja gris es anterior al pico. La banda azul representa el rango entre las cuatro zonas, sin imponerles monotonía individual en la visualización. El ancho muestra desacuerdo observado y carece de interpretación como intervalo de confianza. La dispersión se expresa en segundos como mediana de las diferencias absolutas entre los cruces de los cuadrantes y el cruce conjunto.

El indicador borde_inicial señala una sombra probable en el primer cuadro con contorno despejado. Solo cuando el pico central coincide con ese cuadro, hay acuerdo de los círculos y se observa una subida local abrupta en rojo y verde, se usa el siguiente cuadro como referencia óptica. El primero se conserva en el registro de RGB y en la comprobación del contorno. No se inicia el cronómetro de nuevo. La marca de pico indica entonces la referencia seleccionada para el contraste. La detección de sombra es una heurística y no identifica el material del guante.

En grabaciones que no muestran reposo antes de cubrir el dedo, se exige el doble del contraste mínimo del área central y se comprueba la variación conjunta de los canales también en el pico. Se conserva como referencia la meseta final. Una toma con buen contraste puede medirse aunque empiece con el pulpejo cubierto.

Se requiere una concordancia más estricta si discrepan los cruces de los círculos locales y además el contraste es débil o el despeje tarda más de 0,20 s. Entonces el desacuerdo máximo RMS debe estar por debajo de diez puntos porcentuales. Una subida simultánea de los tres canales con contraste bajo se rechaza también en grabaciones con reposo inicial. Los controles adicionales se aplican después de seleccionar un único dedo. No se elige un dedo alternativo al fallar una comprobación.

### Controles que se conservan

Se mantiene el primer movimiento de retirada como origen. Solo se interpola el instante final entre los dos cuadros consecutivos visibles que encierran el cruce del 90 %. El evento T90 del CSV identifica el cuadro de confirmación. Su tiempo puede ser ligeramente posterior a fin_s. El reloj no rellena imágenes ocultas. La medición de tu video puede variar por la exposición, la velocidad del archivo, el encuadre y la disponibilidad de color de referencia.

El motor evalúa las mitades en los dos ejes de la falange entre 0,10 y 0,40 s tras el pico. Si detecta una divergencia temprana en la proyección de color y en la amplitud residual, la contrasta con dos pequeños discos periféricos. Los discos solo pueden vetar la cifra y no intervienen en el tiempo. Pueden solaparse parcialmente con el disco central. Si el operador ya cubría el dedo al comienzo, se comprueba además si los tres canales se mueven juntos en el pico y durante la recuperación. Se mantiene el veto específico en oclusiones prolongadas. Una abstención por posible destello expresa incertidumbre.

Si falla la proyección RGB de los sectores, se permite una segunda comprobación local. Dentro de cada cuadrante se combina el cambio normalizado de logaritmo verde/rojo (65 %) y el de verde (35 %). Cada zona debe comprobar su propia amplitud y estabilidad. Se exigen al menos cuatro de cinco círculos de apoyo, un pico temprano, proximidad del cruce central y tránsito breve del 80 % al 90 %. Se descarta si hay asimetría inicial, sombra del operador o exceso de componente azul. En otro grupo de casos se exige concordancia reforzada si el rojo es estable, hay reposo y el azul sigue de cerca al verde. El resultado se marca como contraste_local.

No hay clasificación del guante por color. La retirada se identifica con el movimiento y el despeje del mismo extremo digital. La red que ayuda a excluir uñas se conserva. No se ha reentrenado con estas pruebas.

### CSV

La versión 2.1.16 añade [dos campos de investigación](Research/Cifras17/README.md#exportación) al final. El CSV técnico del pulpejo tiene 136 columnas y el de revisión, 121. El indicador de cifra principal se mantiene en su posición anterior.

La versión 2.1.15 añade [cuatro campos de color](Research/Color16/README.md#exportación) al final del CSV técnico del pulpejo y del de revisión. Pasan de 130 a 134 columnas y de 115 a 119, respectivamente.

La versión 2.1.14 conserva las primeras 122 columnas y añade [ocho campos de revisión](Research/Curvas14/README.md#exportación). El CSV técnico tiene 130 columnas y la app añade el modo y el indicador de simulación.

La versión 2.1.13 conserva las primeras 117 columnas del CSV técnico y añade [cinco campos de interpolación](Research/Sesgo13/README.md#exportación). Son 122 columnas técnicas y 124 con el modo y el indicador de simulación. El T90 principal y su intervalo conservan su posición. Si el motor se abstiene de estimar el T90 entre cambios, los cinco campos quedan vacíos.

La versión 2.1.12 conserva las primeras 105 columnas y añade [doce campos de comprobación local](Research/Cruce12/README.md#exportación). El CSV técnico tiene 117 columnas. La app añade el modo y el indicador de simulación. Consulta `t90_presentacion` para saber si se admite una cifra y `apoyo_cruce_local` para saber si el color cercano al 90 % la respalda. Una celda vacía en este último campo indica que faltó la comprobación.

La versión 2.1.11 mantiene el orden de las primeras 98 columnas y añade siete al final del [CSV técnico](Research/Optica11/README.md#exportación). Seis miden la estabilidad temporal del cruce en segundos y una indica cuántos sectores comparten el patrón óptico. Desde tres sectores, revisa el aviso aunque se muestre una cifra. Una celda vacía indica que faltó la comprobación.

En 2.1.10 se conservan los primeros 91 campos del CSV técnico. Las columnas 92 a 98 registran los vecinos detectados, la coincidencia con el reposo, la oclusión previa, la comprobación de vecinos, el desplazamiento, el contraste vecino y el respaldo geométrico. Véase el [informe de identidad](Research/Identidad/README.md). La app añade los dos campos de modo y simulación.

El CSV del pulpejo conserva las 90 columnas de 2.1.8, incluidas las 9 de [seguimiento](Research/Seguimiento/README.md#exportación). La columna 91, `limites_cifra`, enumera las causas que impiden mostrar una cifra separadas por `|`. Las columnas 68 a 81 se describen en [análisis por contexto](Research/Motores/README.md#exportación). Consulta siempre el estado de la meseta y la columna `t90_presentacion` antes de interpretar el cruce. `solo_intervalo` identifica lecturas que no deben usarse como un tiempo puntual. Los campos de 2.1.6 incluyen T50, T63 y T80 en segundos desde el mismo inicio, sus intervalos, los del T90, la comparación con el ajuste y los controles de calidad. El [diccionario de la exportación](Research/Estabilidad/README.md#exportación) recoge las unidades.

El comienzo y la duración principal son retirada_s y desde_retirada_s. La columna t90_visible_s cuenta solo desde el pico. El método cociente_local indica la segunda comprobación con verde y logaritmo verde/rojo. El campo log_GR_x100 conserva la señal central filtrada y recuperacion_pct es ahora el resultado conjunto. Las cuatro columnas q1_pct a q4_pct muestran las recuperaciones locales. En la imagen interna con la punta arriba, Q1 y Q2 quedan hacia el extremo libre, de izquierda a derecha. Q3 y Q4 quedan hacia la base. Las coordenadas de ambos círculos se devuelven a la orientación mostrada. desacuerdo_max_rms recoge la mayor raíz del error cuadrático medio frente a las otras zonas, expresada como fracción de la amplitud. metodo_color identifica la proyección utilizada y ganancia_referencia es el divisor aplicado al RGB. Un valor de 1 no modifica la señal. El rojo próximo al límite, la ausencia de reposo y la corrección de luz quedan marcados en avisos. Los campos de las zonas están vacíos antes del pico.

## Novedades de 2.1.5

- Pad.mlmodel estima el tejido visible en un recorte orientado al dedo seleccionado. En algunas maniobras dudosas se revisa la punta en varios fotogramas, incluida la fase tapada si la duda es de retirada. Se conserva el reloj original. La aplicación no se conecta a un servidor.
- Cuando las mitades discrepan se evalúan además dos pares de discos opuestos sobre ese mismo dedo. Las lecturas que pasan la segunda comprobación llevan en el CSV los avisos apertura_segmentada o mitades_segmentadas.
- El mapa naranja de revisión incorpora una segunda detección de la mano con la imagen girada y un control de uñas en dos escalas. Solo se activa tras rechazar una toma.
- El archivo Research/Segmenta/metodo.md explica la selección de 11K Hands, el entrenamiento, los límites y los criterios de verificación. La reserva contiene dos falsos positivos que también produce 2.1.4. Esta versión no se ha validado clínicamente.

## Cambios de 2.1.4

- Si un fondo claro se confunde con el dedo, una segunda máscara encuentra la silueta por las diferencias de los canales de color. Se elige el tipo de máscara antes de examinar la recuperación. La marca silueta_cromatica en el CSV identifica esta vía. La máscara ayuda a situar las regiones de medida y conserva los valores RGB originales. Con esta vía se exige la proyección RGB de los cuadrantes, se desactiva el rescate por cociente local y se exige mayor separación entre el verde y el azul.
- Para reconocer la retirada se analiza también una franja lateral. Una cobertura clara puede corresponder a un guante blanco. Se comprueba el movimiento relativo al tejido y el despeje. El programa no precisa identificar el material ni el color del guante.
- Se contrastan los tres canales de color con el final del vídeo y entre dos periodos de la propia curva. Si el cambio también puede explicarse por luz reflejada, el programa se abstiene de dar un tiempo. Se revisan las mitades del pulpejo y su borde con una escala común para detectar cambios de amplitud que podrían desaparecer al normalizar cada zona.
- Cuando aparece una segunda punta, el programa verifica también su posición final cerca de la retirada. Si se observa una segunda oclusión con cambio de color, se descarta la lectura. Esta comprobación actúa incluso cuando se interrumpe el contorno vecino en la máscara cromática.
- En algunas tomas con varios dedos que se descartaron por geometría, los trazos naranjas señalan extremos de dedos para revisar el encuadre. Son propuestas anatómicas verificadas en más de una imagen. No se usan para inferir presión ni para iniciar el reloj y se ocultan durante la lectura ciega. El círculo verde de un resultado aceptado sigue siendo la región medida.

## Reproducción

La compilación requiere un Mac con Apple Silicon, las herramientas de línea de comandos de Xcode, Swift y Python 3. Desde la carpeta Capilar se puede ejecutar cada orden por separado.

~~~bash
./build.sh
open build/Capilar.app
./signal-test.sh
./Research/Estabilidad/laboratorio.sh
./pulpejo-test.sh
./panel-test.sh
./motion-test.sh
./reverse-test.sh
./safety.sh
~~~

La verificación sin argumentos usa los resultados guardados. Los modos de vídeo comprueban SHA-256 y vuelven a ejecutar la ruta de referencia de 2.1.5 sobre todos los MP4 del archivo correspondiente. Es necesario disponer de ffmpeg y shasum. Las rutas de ejemplo suponen que los ZIP están al lado de la carpeta Capilar.

~~~bash
./reproducir215.sh
THREADS=4 ./reproducir215.sh --reserva ../Capilar-2.1.5-1740-simulaciones.zip
THREADS=4 ./reproducir215.sh --historico ../Capilar-2.1.4-23270-simulaciones.zip
~~~

El control opcional ./Research/Segmenta/instrumento.sh utiliza Internet para obtener el suplemento Q-CRT de acceso abierto. Las demás pruebas se realizan localmente. Las versiones del sistema, Vision, AVFoundation y Core ML pueden variar los resultados de decodificación o inferencia.

Para consultar el resumen usar Informe.md y para las curvas y la tabla por escenario, el visor local entregado junto con el código. Los archivos de la carpeta Research/Optica/final pertenecen a la comparación anterior y aportan las referencias. Los resultados nuevos se encuentran en Research/Segmenta/final. Los modelos y recursos de la aplicación están en Resources.
