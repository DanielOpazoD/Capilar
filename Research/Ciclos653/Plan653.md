# Capilar 653–659 · Reconstrucción a iluminación constante

Punto de partida 648S en Directa 570. Se mantiene el T90 del tejido contado desde el comienzo de la retirada, en (0, 8] s. Hay 20 observaciones de reposo y 101 posteriores hasta los 10 s para verificar la recuperación. Se requieren sitio anatómico y retirada identificados.

## Preguntas y particiones

1. ¿La estimación de los cambios cromáticos de las 13 zonas bajo luz fija reduce el error en el simulador? El objetivo físico son tres cambios logarítmicos relativos al reposo, antes del procesamiento de cámara. No se dispone del RGB absoluto. Se contrastan la señal registrada, las redes supervisadas con el promedio y las redes con supervisión regional.
2. ¿Permite esa información fechar mejor una recuperación y rescatar familias del grupo general? Se prueba una toma por vez. La referencia contrafactual, el tipo de luz, las otras escenas, la causa, la semilla y la duración programada quedan fuera de la lectura.
3. ¿Se mantiene la ventaja en cámaras distintas y en el extractor Swift con imágenes simuladas? Se anotan también los cambios de signo contrario.

Se entrenan dos pares de redes de arquitectura idéntica. Cada par comparte inicialización, familias y exposiciones. Los índices 1 y 3 añaden pérdida espacial, consistencia bajo dos iluminaciones y error proyectado sobre la dirección tisular. Los índices 0 y 2 reciben supervisión del promedio además de los objetivos comunes. La comparación estima el efecto del conjunto de pérdidas adicionales. Son 8.192 familias por par desde 12.000.000 y 12.020.000.

La fusión se ajusta con e651 y f651. La calibración de variantes usa g652 y h652. Los cuatro bancos anteriores quedan como desarrollo. Se excluyen los videos privados y la reserva 2.1.5. Se fijan todas las reglas antes de la selección en e658 y f658. En g659 y h659 se confirma el orden de selección con familias distintas. Cada etapa reúne 4.096 familias y tres exposiciones correlacionadas por cada una de sus ocho variantes.

## Condiciones de promoción

Se conserva la comparación por identidad. Un falso positivo en un control o una anticipación en un pendiente que 648S respetaba veta al candidato en cualquier celda, también en Swift. En cada réplica y condición de cámara, el incremento máximo del error absoluto medio sobre las tomas comunes es 0,005 s tanto en total como en el grupo general. En cada etapa se exige mejora del balance U2 en ambos grupos y más aciertos absolutos a menos de 0,5 s en el general, sin perder cobertura en ese grupo. U2 descuenta de la tasa de aciertos la tasa de errores sobre todas las llegadas y el doble de las tasas de falsos positivos y anticipaciones.

El orden se fija según U2 global, con menor cambio de error común como desempate. Se elige el primer lector de ese orden que supera las dos etapas. Si ninguno pasa, permanece 648S. Se informan por separado las familias antes sin lectura que recuperan un acierto, las exposiciones, los errores en el color y los errores en el reloj. Los intervalos por remuestreo de familias son descriptivos. Las decisiones no se ajustan a la vista del examen.
