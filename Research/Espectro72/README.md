# Capilar 72 · ¿Cuándo coinciden el rojo, el azul y el verde?

18 de diciembre de 2026 · Estudio de ingeniería con videos simulados

**La mejora de cobertura no se reprodujo en la confirmación independiente.** Se entrenaron nueve redes en nueve GPU de Google Cloud. La variante 72A recuperó cifras, pero añadió falsos positivos bajo cambios de cámara e iluminación. La variante 72B evitó esas nuevas emisiones y perdió la ganancia de cobertura en las manos de confirmación. Se mantiene 71 como comparación de laboratorio. El motor Swift de iPhone y macOS permanece intacto.

## Qué se mide

El T90 comienza con el primer movimiento de retirada y termina cuando el simulador recupera el 90 % del contraste ponderado en el pulpejo comprimido. La extensión observa hasta 9,90 s desde la retirada detectada y solo interviene tras una abstención de la cadena anterior. Se evalúa el tiempo informado por separado del momento en que se emite la cifra. Un falso positivo es una cifra en un control sin cruce o una emisión anterior al cruce real. Un acierto requiere una cifra válida con error absoluto **menor de 0,50 s**.

La referencia 71 incluye las decisiones anteriores de 67, 69B y 70C. Cada versión conserva las decisiones ya emitidas, incluidos los errores. La cobertura cuenta solo cifras válidas sobre los cruces del simulador. Los controles y los casos sin cifra no se incluyen al calcular el error medio. No hay videos de pacientes, comparación clínica ni resultados sobre el video personal de Daniel. No se usó la reserva 2.1.5.

## Resultado principal en 320 manos nuevas

La política B se cerró antes de evaluar estos resultados. Son 640 rellenos lentos y 1.280 controles en dos series. La segunda serie representa condiciones de cámara diferentes. Las 320 manos proceden del mismo generador que las del desarrollo.

| Confirmación | 71 | 72A | 72B |
|---|---:|---:|---:|
| Cifras válidas de 640 | 37 | 40 | 37 |
| Cobertura | 5,78 % | 6,25 % | 5,78 % |
| Aciertos con error < 0,50 s | 21 | 23 | 21 |
| Aciertos entre cifras válidas | 56,8 % | 57,5 % | 56,8 % |
| Error absoluto medio | 0,786 s | 0,762 s | 0,786 s |
| Percentil 90 del error | 1,828 s | 1,734 s | 1,828 s |
| Falsos positivos en 1.280 controles | 1 | 1 | 1 |
| Emisiones prematuras | 0 | 0 | 0 |
| Falsos positivos en 1.024 perturbaciones adicionales | 5 | 6 | 5 |

72B solo alcanza 21 aciertos en los 640 cruces, un 3,28 %. De las tres propuestas adicionales de 72A, dos eran aciertos y cambiaban demasiado bajo las pruebas de iluminación. La tercera discrepaba entre redes. La imitación cromática produjo el falso positivo adicional de 72A. La regla de seguridad se aplica por identidad en **cada** banco.

| Recuperaciones en confirmación | Cruces | Cifras válidas de 72B | Aciertos |
|---|---:|---:|---:|
| De 6 a menos de 7,5 s | 320 | 31 | 19 |
| De 7,5 a 9,5 s | 320 | 6 | 2 |
| Subgrupo de 9 s o más | 75 | 1 | 1 |
| Con guante | 318 | 13 | 6 |
| Sin guante | 322 | 24 | 15 |

## Por qué parecía funcionar antes

La primera cohorte tenía otras 320 manos. Motivó el cambio de A a B y desde entonces se considera una regresión. La comparación siempre usa los mismos videos para los tres motores.

| Primera cohorte | 71 | 72A | 72B |
|---|---:|---:|---:|
| Cifras válidas de 640 | 30 | 34 | 33 |
| Cobertura | 4,69 % | 5,31 % | 5,16 % |
| Aciertos con error < 0,50 s | 19 | 22 | 21 |
| Error absoluto medio | 0,504 s | 0,476 s | 0,484 s |
| Falsos positivos en controles ordinarios | 2 | 2 | 2 |
| Falsos positivos en las 1.024 perturbaciones | 3 | 4 | 3 |

Las tres cifras adicionales de 72B tenían errores de 0,056, 0,230 y 0,580 s. Las tres procedían de escenas sin guante y con rebote del color posterior al cruce. El intervalo percentil del 95 % del aumento de cobertura al remuestrear 5.000 veces por mano fue de 0,00 a 1,09 puntos porcentuales. El intervalo para el cambio del error medio fue de −0,067 a +0,008 s. Ambos incluyen cero.

En los **16 bancos históricos** se repitieron 12.576 pruebas, con 4.000 cruces y 8.576 controles. 71, 72A y 72B produjeron respectivamente 397, 408 y 399 cifras válidas y 245, 253 y 246 aciertos. Se registraron 36, 38 y 36 falsos positivos. Un anticipo ya estaba en 71. Las dos emisiones extra de A ocurrieron en bancos de cámara de la ronda 68. B las rechazó.

Los controles ópticos de cada cohorte son transformaciones de los mismos 256 controles de 64 manos. La comparación omite 67 en ambos brazos de estas perturbaciones. No sumar las repeticiones como personas independientes.

## Lo que revelaron los videos emparejados

**El rebote puede cambiar la decisión aunque el T90 permanezca fijo.** Al retirarlo de las tres cifras añadidas por 72B en la primera cohorte, las tres dejaron de emitirse. Una falló por los relojes y dos por la incertidumbre espectral. Para evitar el sesgo de elegir solo casos favorables, se repitió la intervención en todos los 172 cruces con rebote de la confirmación, correspondientes a 148 manos, 96 escenas con guante y 76 sin guante.

- En 45 pares ambos miembros pasaron el primer filtro. En 21 solo pasó el original con rebote y en uno solo pasó la variante sin rebote. De las 21 pérdidas, 20 se explican por la puntuación previa de 69–70 y una por contraste frente al ruido.
- La extensión B no añadió cifras en ninguno de esos 172 originales ni en sus variantes sin rebote. En una réplica placebo que solo renueva el ruido tras el T90, apareció una propuesta. La estabilidad frente al ruido sigue abierta.
- En 172 paradas emparejadas se añadió una señal de la forma del rebote limitada para mantener el déficit por encima del 10 %. No hubo falsos positivos en este control. Los fotogramas originales, sin rebote y placebo se verificaron iguales hasta el T90.
- En las dos películas con cifra válida en ambos brazos del análisis sin rebote, el mayor cambio temporal fue 0,225 s. Son muy pocos pares para estimar una precisión generalizable.

La intervención modifica el estímulo del simulador. Su efecto puede incluir la respuesta de la exposición automática y del registro. Estas pruebas no demuestran que el modelo detecte fisiología ni permiten extrapolar a pacientes.

## Qué aporta el modelo por bandas

Cada familia tiene una rama rojo-azul, otra verde y otra RGB. La primera prescinde del verde después de registrar el tejido. La segunda prescinde del rojo y del azul. Las nueve redes comparten la geometría de la mano, el sensor RGB y la supervisión simulada. En las pruebas de sustitución, cambiar todas las columnas prohibidas dejó las salidas idénticas. El entrenamiento incluye una señal latente de verde como objetivo auxiliar. El sistema no adquiere nuevas longitudes de onda.

Sobre 636 pares legibles de la primera cohorte, la lectura RGB ordenó correctamente 530 pares de cruce y parada, frente a 485 para rojo-azul y 478 para verde. Si se aceptara la unanimidad de las tres vistas sin la protección restante, habría 134 cifras válidas y 25 falsos positivos. El acuerdo resulta insuficiente cuando una alteración de luz afecta a varias bandas.

La banda de error temporal calibrada por mano en desarrollo tuvo un radio de 1,82 s y cubrió simultáneamente los candidatos de 120 de 125 manos evaluables de la primera cohorte. Es una comprobación previa a la selección de las cifras y su anchura excede el objetivo de precisión. No equivale a una garantía individual.

## Dónde se pierde la cobertura

En la primera cohorte el filtro de contraste descartó primero 336 de 640 recuperaciones. En la confirmación fueron 344. En ambas, los relojes y la evidencia previa también excluyen parte de esos casos. Sustituir en una prueba exploratoria el contraste del verde por la mediana de tres señales alternativas admitió 138 cruces y 146 controles adicionales en la primera cohorte y 118 cruces y 106 controles en la confirmación. **No produjo cifras**. En la confirmación los relojes rechazaron 128 de las 224 películas, el contraste posterior rechazó 92 y el residuo otras cuatro.

Una regresión logística exploratoria aprendió a combinar las señales en desarrollo, dejando fuera cada una de siete fuentes por turno. Se mantuvo cada perturbación con su mano y se fijó el margen mediante predicciones internas en otras fuentes. En 1.099 candidatos de 354 manos no añadió cifras ni falsos positivos. Una abstención total carece de utilidad para este objetivo.

La siguiente prueba que priorizaría es separar la evidencia de recuperación anterior al cruce de la evidencia posterior que confirma el resultado. Entrenar con las variantes con y sin rebote como ejemplos de igual T90 y con paradas emparejadas. Comparar los relojes antes de descartar la película por el puntaje de 69–70. Mantener un nuevo examen ajeno a todas las decisiones de 72.

## Cómputo y archivos

La ejecución usó tres RTX PRO 6000 y seis L4 de Google Cloud. Coincidieron entrenando 26,28 s en una ventana de 75,74 s. Nueve modelos completaron 27.000 pasos sobre 4.032 ejemplos de entrenamiento y 672 de verificación. La estimación de cómputo y compilación es de US$1,44. Los recursos temporales se retiraron. No se midió una aceleración de tres veces.

- [Resultado por grupo y motor en CSV](Rendimiento.csv) y [auditoría independiente](Auditoria.json).
- [Confirmación por video](B-confirmacion.csv) y [regresión por video](B-regresion.csv).
- [Control placebo](Placebo.json), [pares con y sin rebote](Gemelos.json) y [análisis de acceso](Acceso.json).
- [Protocolo inicial](Plan.md), [cierre B](PlanB.md), [intervenciones](Intervenciones.md) y [reproducción con costes y fuentes](Reproduccion.md).

El archivo local Capilar-72.html muestra ambas cohortes y ejemplos sincronizados, con las 13 posiciones del pulpejo y un control para retirar el rebote. Se genera con `informe72.py`.
