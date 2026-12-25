# Comprobación adicional posterior al examen principal

La concentración de errores en sombras y recuperaciones incompletas compensadas por luz motivó una prueba adicional. Se conserva 600 y se evalúa por separado una segunda lectura 600R. El propósito es reducir alarmas verificando si el cambio de color conserva su dirección en el espacio RGB. Esta pregunta nació tras el examen principal. Ese examen no se reutiliza para confirmar 600R.

600R usa 144 árboles con 173 atributos calculados sobre las mismas 24.576 tomas sintéticas de entrenamiento. Compara cambios ortogonales al color inicial, aceleraciones, textura, gradientes, ruido y deriva, sin acceso a iluminadores ni al tiempo real en inferencia. Solo puede retirar cifras. El producto del puntaje de 600 limitado superiormente a 1 y el voto del bosque debe superar 0,36. Es una regla de decisión, sin interpretación de probabilidad.

El ajuste de 432 familias fija el corte buscando el mejor recuento bruto suavizado sobre cinco puntos, con un máximo de 25 FP de 2.592 controles y una anticipación. El objetivo del 1 % en ajuste es de ingeniería. No se garantiza en otras muestras. Se conservan además 600 y el umbral 0,80 fijados previamente. El resultado se juzga frente al mismo conjunto neuronal sin esa comprobación y al corte conservador, en términos de aciertos, FP y anticipaciones.

- 960 familias nuevas, semillas 6040000 a 6040959. Óptica y cámara con mezcla de condiciones difíciles. Todos los modelos, incluido 588B.
- 240 familias del generador alternativo, semillas 6042000 a 6042239. Incluye un control idéntico por llegada. Solo pasivo.
- 32 perfiles adicionales de cuadros de 1080p con el extractor Swift. Solo pasivo.

La réplica comparte generadores con la serie principal. Evalúa repetición en semillas nuevas. La referencia global debe sostenerse también en los bancos históricos. No se modifica la regla del experimento principal ni se sustituye al ganador global basándose en la repetición más favorable.
