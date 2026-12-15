# Piloto individual de conteo mental · versión 2

Se fija antes de producir el nuevo banco. El [piloto inicial](Protocolo-inicial.md) y sus respuestas se conservan aparte. No se incorporan sus observaciones al análisis nuevo. La persona ya tiene experiencia con el simulador. El objetivo es comparar su estimación mental con Capilar 2.1.8 en escenas que aún no ha visto.

## Una sola tarea

Se sigue el pulpejo que recibió la presión. Se cuenta mentalmente desde el primer movimiento de retirada hasta percibir que el pulpejo recuperó el 90 % del cambio hacia su color inicial. La única respuesta numérica es el número de segundos escrito. Se acepta coma o punto. Se puede enviar durante la reproducción o cuando el vídeo haya terminado. Si no hay cambio discernible o no se puede estimar se permite omitir. La omisión cuenta como ausencia de cifra. No se guarda la posición en que se envió la respuesta, ni se calcula el tiempo por pulsaciones. No hay reloj, barra de reproducción, marcas de inicio o final ni aciertos visibles. Una respuesta confirmada es definitiva.

Se permite descansar entre bloques y seguir tras cerrar la aplicación. Si se interrumpe la reproducción hay un nuevo pase registrado. Si el archivo ya terminó se retoma en la respuesta sin repetirlo.

## Banco y control técnico

- 100 escenas independientes, 90 recuperaciones y 10 controles. Sin uso de grabaciones personales ni de la reserva 2.1.5. Se incluyen varios dedos, tonos, guantes, operadores sin guante y variaciones de iluminación. En cada bloque hay recuperaciones prolongadas mezcladas con otras duraciones. Hay 11 bloques de diez con 10 repeticiones separadas, fuera del análisis principal.
- Se programan 30 recuperaciones con T90 de más de 5 s, parte de ellas por encima de 8 s. Son estratos de simulación sin significado diagnóstico. Se modifica la constante temporal de recuperación del color, conservando las velocidades del operador y de la cámara. La referencia continua es el T90 programado menos la fracción de fotograma hasta el primer cuadro de retirada. La percepción y la representación codificada pueden diferir.
- La duración después de soltar se sortea independientemente del T90. Se exigen al menos 8 s de grabación después de la referencia. Se comprueban la cadencia de todos los cuadros, la ausencia de audio, la decodificación y las huellas de los vídeos. Un fallo técnico bloquea el paquete completo. No se eligen escenas según el rendimiento del motor ni del observador.
- Se registra el plan y su semilla local antes del renderizado. Capilar, congelado en 94be6d8e5c4463eaa547c0abd09f5b0179a6667d, analiza los mismos MP4 sin etiquetas. Se sellan sus salidas antes de observar. La app utiliza velocidad normal y detecta interrupciones. Verificar la cadencia del archivo no garantiza que la pantalla presente todos los cuadros.

## Análisis al terminar

Se conserva la comparación principal fijada en el protocolo inicial. Se usan primeras presentaciones positivas con dos cifras, con el valor puntual consultable redondeado a centésimas para Capilar. Se calcula el promedio de |error humano| menos |error de Capilar|. Un valor positivo favorece al motor. A partir de 20 pares se usan 5 000 remuestreos pareados de vídeos estratificados por guante, con semilla fija e intervalo descriptivo del 95 %. Solo se señala ventaja con todo el intervalo más allá de ±0,05 s.

Se presentan coberturas, error absoluto medio, sesgo, aciertos sobre el total dentro del mayor entre 0,15 s y 5 %, resultados en controles, intervalos y rechazos. Se desglosa la estimación en recuperaciones de al menos 5 s y de al menos 8 s con sus denominadores. Se conserva el análisis del corte de 3 s, la sensibilidad al cuadro final y a los reintentos y la repetibilidad. Los cruces internos sin cifra consultable se describen por separado.

Un piloto en simulaciones enriquecidas en casos lentos no estima la distribución clínica ni el rendimiento de otros observadores. Las respuestas y el informe quedan en este Mac.
