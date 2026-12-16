# Capilar 45 · El último punto de color

Se mantiene el T90 desde el primer movimiento de retirada del operador. Solo se considera válida la primera cifra si el cruce ya ocurrió al confirmarla. Confirmar antes o emitir sin cruce cuenta como falso positivo. Los aciertos requieren error absoluto < 0,50 s. El reposo previo solo puede vetar. Máximo 40 s. No se utilizan videos de personas ni la reserva 2.1.5.

Los datos históricos hasta 44 pasan a desarrollo y formación. El examen nuevo se genera antes de fijar el lector y se permite precalcular sus observaciones y comparadores. Se sellan pesos, regla y código antes de conocer resultados. La unidad de partición es la mano, incluida toda su familia. El comparador primario es 44, con 41C y 43 como controles adicionales. Se contrastarán cobertura, aciertos, error en las mismas tomas, cierres falsos y nuevos errores por caso, por mano y por grupo. Se hará remuestreo emparejado por mano y se informarán plazos tras el T90 real de 1, 3, 4,5 y 10 s.

Dos bancos de 96 manos nuevas y cuatro videos por mano. El primer banco detiene de golpe la recuperación y la réplica desacelera gradualmente. Cada familia contiene recuperación continua con T90 entre 10 y 24 s, detención al 88 o 89 %, detención al 90 o 91 % y una reanudación o un control sin blanqueamiento. Se comprueba la igualdad de píxeles en los tramos comunes y se reabren las cifras de 45 con recorte físico y sustitución de cola. Se separa un cruce exacto al 90 % sin recuperación adicional. No se completarán medidas por tiempo transcurrido.

Los resultados son de simulación. La aceptación requiere mejorar la cobertura sin incrementar falsos ni deteriorar precisión. Se publicarán pérdidas y falsos por caso incluso si disminuyen en total. El análisis de variantes sobre datos ya abiertos es exploratorio y no cambia el examen original.

## Antes de abrir los resultados

Se compara también la ablación `solo_veto`, que comprueba los cierres heredados de más de 5 s sin incorporar las nuevas propuestas. El análisis principal usa la regla de `sellar45.py`. La escala del error se calibra en las otras 180 manos de la ronda 44. La regresión temporal auxiliar queda con peso cero al no demostrar una ventaja clara. La ventana de 4,5 s conserva el criterio de las rondas previas. Además se cuenta estrictamente < 5 s.

Para el problema específico se cuentan tanto los aciertos de decisión por pareja (acepta al hermano con cruce y se abstiene en el que queda al 88–89 %) como las emisiones en ambos y las abstenciones dobles. Los cierres previos a la divergencia de dos videos se interpretan según el fenómeno de cada hermano. En particular, la rama que alcanza el 91 % puede compartir fotogramas posteriores al T90 con la continua. La igualdad de píxeles no implica por sí misma un error. No se considerará que una doble abstención resuelve la frontera.
