# Confirmación de sensibilidad al rebote

Tras la sugerencia de Fable 5.2, se fija una prueba adicional independiente de la selección de ejemplos de 81. Conservar el lector 80C y la política de 81, sin reentrenar ni modificar umbrales.

40 manos nuevas del mismo generador, 20 por brazo, con 10 por cámara. Semillas 3670001 a 3670020 y 3671001 a 3671020. Generar un cruce de 1,25 a 6 s y otro de 6 a 9,5 s por mano, ambos con recuperación completa. Duplicar cada uno con el rebote de banco_video80.alternate manteniendo exactamente los fotogramas hasta T90. Conservar las dos detenciones, el nulo y el activo por mano. Son 320 películas. Mantener los fallos de seguimiento en el denominador.

Medida principal de sensibilidad, número de cruces medidos con error inferior a 0,50 s en ambas versiones del video sobre 80 pares, con desglose de los 40 lentos. Comparar con los aciertos por separado al quitar y al añadir el rebote. Informar pérdidas, ganancias y cualquier falso en los 160 controles o cifra prematura. Una misma mano no cuenta dos veces como observación independiente. Es una prueba de estabilidad, no una nueva oportunidad para elegir una regla.
