# Prueba de persistencia óptica de 76B

Después de evaluar 76, el error medio disminuyó en ambos exámenes sin añadir cobertura. La política de partida y sus resultados permanecen intactos. Se propone un segundo intento, exploratorio. Los primeros grupos ya se han visto. El nuevo examen de 120 manos descrito en Adicional.md no intervino en el ajuste.

Mantener cada cifra y su instante original. Para los rechazos, evaluar si el clasificador espacial, el verificador independiente y el voto de cruce sostienen la hipótesis de recuperación en las seis intervenciones de luz. Antes de cuatro segundos se exige estabilidad en las seis y una caída terminal inequívoca estimada por el modelo. Entre cuatro y 9,5 s se limita tanto el desplazamiento mediano a menos de 0,50 s como el máximo a menos de 1 s. Se mantiene el límite de incertidumbre temporal de 0,45 en ambas rutas. Los límites concretos de señal y contraste están en politica_b76.py.

La regla incorpora hallazgos de las manos examinadas. En particular, en un rebote de 5,92 s la mediana de los seis desplazamientos era de 0,43 s y el máximo de 0,83 s. Se exploraron tanto un mínimo de cuatro acuerdos individuales como la mediana. Se eligió esta última para permitir movimientos aislados del reloj si todos los mapas siguen indicando cruce. Este caso y los demás ya examinados son exploratorios.

Evaluar 74B, 75C, 76 y 76B en la tercera cohorte. Se exige ganar cifras y aciertos frente a las dos referencias de inicio, sin empeorar el error medio o la proporción de aciertos, y sin ningún falso nuevo en los 44.320 registros. Se informa también el cambio frente a 76. Los casos que no pueden evaluarse siguen en el denominador. Esta prueba no cambia el resultado del primer examen ni activa el modelo en la aplicación.
