# Capilar 330–334 · protocolo de evaluación 335

## Qué se quiere medir

En el pulpejo se observa cambio de color hasta 9,9 segundos a partir del inicio estimado de retirada. El objetivo T90 se define por el cruce del 90 % de la recuperación programada. Una detención sin cruce carece de T90. Si al emitir una estimación el cruce aún no había ocurrido, también se cuenta como falsa alarma. La incertidumbre de la clasificación se informa por separado. La cámara del iPhone se prueba como instrumento de investigación en un circuito independiente. La reserva 2.1.5, los datos personales y las grabaciones de personas quedan fuera del entrenamiento y del examen.

## Separación por manos

- Las matrices históricas de 125, 131 y 137 y los cuartetos de entrenamiento de 270 se complementan con siete series antiguas, incluidas detenciones con altas puntuaciones y recuperaciones de la frontera. La selección de paso emplea 143, los cuartetos de selección y frontera311. Ver [matrices](nube/matrices.json). Las marcas de error histórico solo modifican la pérdida y la frecuencia de entrenamiento.
- El filtro y la corrección temporal usan otras series de desarrollo, con manos distintas entre ajuste y comparación. El radio del intervalo se fija con otras manos. Las pruebas históricas de regresión incluyen grupos usados para desarrollo y entrenamiento y se describen como tales. Se conservan las fechas de 244 fuera de la región de estudio excepto el veto de iluminación ya disponible en 316. La decisión por video no usa el formato, la identidad del sujeto, el tiempo programado, el brazo de simulación ni otra vista de la misma escena.
- El examen nuevo incluye 96 manos de la serie 277 con cuatro condiciones, cada una con cruce y detención en H.264. La confirmación de formato comprende 96 manos de la serie 278, una condición por mano, cruce y detención en H.264 y RGB sin pérdida derivados de los mismos cuadros. Son 768 + 384 archivos y 192 manos. T90 entre 7,5 y menos de 8,5 s. Se incluyen todos los fallos de registro. Los formatos son dependientes. Se evalúan separadamente.
- Se fijan pesos, reglas, calibración y criterios antes de consultar las decisiones de los motores en el examen. Se permite inspeccionar integridad, tiempos de generación y diferencias físicas de los videos. No se reajustan umbrales a la vista de los resultados.

## Decidir sin ocultar incertidumbre

El motor puede abstenerse por completo, indicar un intervalo compatible con ambos lados del límite de 8 s, dar una cifra menor de 8 s o indicar ≥8 s. Cualquier afirmación de que hubo cruce, incluso con intervalo, puede ser falsa alarma. Se audita también la fecha interna continua, sin recorte, en TODAS las recuperaciones que el motor reconoce. Una fecha interna con error absoluto <0,5 s es un acierto temporal. Los errores de al menos 1 s se consideran grandes. La cobertura temporal, la cobertura de decisiones concluyentes, el error de lado y los intervalos indeterminados se informan por separado. Un intervalo ambiguo no vale como decisión de lado acertada.

## Promoción

Se compara con el lector de investigación 244 en los mismos videos. Para promover se requiere en principal y confirmación RGB mayor cobertura de recuperaciones reconocidas, más aciertos temporales, sin reducir la fracción de aciertos entre tiempos válidos ni aumentar el error absoluto medio. Se exige además que no disminuya el número de decisiones correctas del lado de 8 s, que no aumenten las clasificaciones erróneas en ninguna dirección y que al menos el 90 % de las fechas verdaderas quede dentro de los intervalos entre las lecturas válidas. Cero falsas alarmas en todas las series nuevas. Ninguna alarma ni error grande nuevos por identidad en el examen o la regresión histórica y conservación de todos los aciertos previos en menos de 3 s. Un incumplimiento conserva la referencia. Ningún resultado habilita por sí solo uso clínico.
