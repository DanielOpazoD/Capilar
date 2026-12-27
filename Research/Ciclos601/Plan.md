# Capilar 601 · Evaluación del tiempo y de la evidencia de recuperación

Este plan se fija antes de consultar los desenlaces de los nuevos exámenes. Conservamos las decisiones de emisión, el inicio anotado, los pesos y los límites de 588B y 600. Las series previas de 600 ya sirvieron para explorar el margen. Los resultados de esas series se informarán como retrospectivos.

## Preguntas separadas

1. Para una recuperación con T90 conocido de hasta 8 s y con cifra, ¿qué error de tiempo hay? Se conservan el error absoluto, el signo y el criterio histórico de error estrictamente inferior a 0,50 s. Se añade el margen M = máximo entre 0,50 s y 10 % del T90 de **referencia**. Hasta 8 s el máximo es 0,80 s. Nunca se toma el tiempo que predice la red para juzgar su propio error.
2. ¿Qué evidencia hay de recuperación del tejido y qué evidencia hay de cruce antes de 8 s inclusive? Se estima una distribución sobre cuatro resultados del simulador, recuperación con cruce a tiempo, parcial sin cruce, tardía y solo cambios ópticos o movimiento. La suma de las primeras tres probabilidades estima que hay recuperación. Solo la primera estima el cruce a tiempo. Se entrenan lectores separados para los dos sensores. El de cámara no recibe información del profesor.
3. ¿Cuánto pesa el tamaño del error? Para el error absoluto e se asigna una pérdida gradual entre 0 y 1 de e² / (M² + e²). Al alcanzar el margen se pierde la mitad del crédito y al duplicarlo se pierde el 80 %. Se informa el crédito también sobre todas las llegadas, con cero crédito por abstención. Es una elección técnica de esta ronda. Se conservan los recuentos de falsas alarmas y anticipaciones por separado.

La indicación «cerca de 8 s» describe una estimación entre 7,2 y 8 s. No asigna 8 s a las abstenciones. En los casos con cruce posterior se conserva la anticipación y se evalúa su adelanto cuando se observa el cruce entre 8 y 10 s. Sin T90 del tejido no existe un error de reloj calculable. No se sustituye el basal por la meseta parcial.

## Estudio

- 2.048 familias para ajustar regresiones logísticas multinomiales con las redes fijas y 1.024 diferentes para ajustar la escala de las probabilidades. Sin reponderar la mezcla de las ocho escenas de cada familia. Las probabilidades corresponden a esa mezcla sintética.
- 1.536 familias de examen, 960 difíciles y 320 del simulador alternativo. Se comparan las probabilidades con las frecuencias observadas, Brier y error de calibración en diez intervalos fijos. Se cuenta cada familia como grupo. Se informan las tomas con cifra y todas las válidas por separado. Las series Swift y las copias ópticamente indistinguibles prueban la transferencia de la cámara.
- Conservar los criterios de 600 y la decisión de 588B en todos los escenarios. Los indicadores añadidos son de investigación. No pueden habilitar una nueva cifra. Las comparaciones de tolerancia no constituyen una mejora del reloj. No se usa la reserva 2.1.5 ni se modifican las aplicaciones instaladas.
