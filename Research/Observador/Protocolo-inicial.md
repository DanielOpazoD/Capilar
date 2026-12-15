# Primer piloto de observación individual

Versión 1. Se fija antes de generar el banco. El objetivo es comparar un observador con Capilar 2.1.8 (94be6d8e5c4463eaa547c0abd09f5b0179a6667d) sobre los mismos MP4 sintéticos de pulpejo. No estima la media humana ni valida el dispositivo en pacientes. Este piloto es distinto del protocolo prospectivo de Investigación T90.

## Referencia y enmascaramiento

La referencia primaria es el instante en que se ha recuperado el 90 % del cambio programado, medido desde el primer fotograma de retirada. Se calcula restando al T90 continuo la fracción de fotograma hasta esa primera imagen. El fin continuo cae entre imágenes. Se conserva la frecuencia y se describe la sensibilidad al usar el primer cuadro que alcanza el objetivo. La curva latente, su representación codificada y la percepción visual pueden diferir. No se conoce una verdad fisiológica.

Se generan 100 escenas nuevas independientes con y sin guantes, uno o más dedos, varios tonos, texturas, duraciones, movimientos y condiciones de luz. Hay 90 recuperaciones y 10 controles sin recuperación programada en el pulpejo comprimido. Algunos controles incluyen destellos o cambios en otro dedo. Se mezclan sin avisos. La duración de reposo y la de grabación tras soltar se sortean independientemente del T90. No hay selección según dificultad o salida del programa. No se usa la reserva 2.1.5. Los ejercicios de práctica son independientes y no se puntúan.

Se guarda el plan antes de renderizar. El motor congelado recibe los MP4 sin etiquetas y termina antes de la primera respuesta. Se vinculan los vídeos y las predicciones por huellas SHA-256. Durante la tarea no se ven claves, resultados, nombres, duración, barra de reproducción ni aciertos. Una presentación por intento a velocidad normal. Si se interrumpe el vídeo, se vuelve a presentar y se marca para análisis de sensibilidad. Se puede descansar entre intentos. Una respuesta confirmada queda cerrada.

## Observación

Se sigue el pulpejo que fue presionado. Se empieza con el primer movimiento de retirada del operador, incluso si aún tapa el pulpejo. El final es el retorno percibido del 90 % del cambio hacia su color de reposo. Al contar mentalmente se escribe la estimación en segundos sin ayuda externa. La pulsación al final solo detiene el vídeo. En la modalidad manual, sujeta a elección del participante, dos pulsaciones delimitan el intervalo. Se conservan las latencias humanas sin corrección. Se puede indicar que no hubo cambio o abstenerse. No hay tiempo cero por defecto.

Si se eligen ambos métodos, cada escena se presenta una vez por método con el orden compensado en dos sesiones. Se recomiendan 48 h entre sesiones y pausas tras cada bloque. Se intercalan 10 repeticiones por método, separadas del original y solo para reproducibilidad. Una primera comparación por método en escenas no vistas ayuda a apreciar el aprendizaje.

## Análisis fijado

- Criterio principal de exactitud por método frente a Capilar. Calcular en vídeos positivos con dos cifras el promedio de |error humano| menos |error de Capilar|. Una diferencia positiva favorece a Capilar. Usar el T90 puntual que la versión congelada permitiría consultar redondeado a centésimas. No convertir un intervalo o rechazo en cifra. Mostrar el número de pares y los errores absolutos medios de ambos en esos mismos pares.
- Con al menos 20 pares, estimar un intervalo descriptivo del 95 % por 5 000 remuestreos pareados de vídeos estratificados por presencia de guante, con semilla fija. Con menos pares no asignar ventaja. Solo considerar una señal si el intervalo queda íntegramente a más de 0,05 s de cero (un cuadro a la menor frecuencia). No inferir superioridad general. Describir aparte el cruce interno en vídeos con intervalo, aunque no haya suficientes puntos.
- Informar cobertura puntual, abstenciones, sesgo, error absoluto medio y aciertos con error ≤ máximo de 0,15 s y 5 % de la referencia sobre todos los positivos. Informar intervalos, su inclusión de la referencia y rechazos por separado. En controles contar toda cifra humana o de Capilar y también cualquier intervalo emitido por Capilar. Indicar por separado ausencia de cambio y abstención.
- A 3 s comparar lados del corte, incluyendo el entorno de ±0,5 s y la falta de cifra. No es un umbral clínico. Describir repetibilidad con la diferencia absoluta primera–segunda lectura para cada método y su denominador. Las repeticiones no amplían la muestra. Separar la comparación entre métodos humanos, la primera exposición, los reintentos y la sensibilidad al fotograma de fin.
- Solo se abren las referencias al completar el recorrido. Los registros y resultados individuales quedan en el Mac. No se incorpora información personal al repositorio.

## Modalidad elegida antes de generar el banco

Cronómetro manual **visible**. Se ve avanzar el tiempo entre las pulsaciones y se puede confirmar la lectura. Esta condición incluye el posible anclaje en los dígitos y el tiempo de reacción de ambas pulsaciones. El conteo mental es independiente y sin reloj. Se ocultan siempre las referencias, los errores y las predicciones hasta completar ambas sesiones.
