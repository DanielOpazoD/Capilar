# Capilar 644–650 · Aprender de dos historias y leer una sola

El punto de partida es 641S en Directa 570. Las 165 nuevas mediciones de la ronda anterior procedían de otras luces. En el grupo general, el discriminante 639 ordenaba bien muchos pares pero la cobertura bajó. Distinguir cuál de dos historias es más convincente no basta para decidir si una historia aislada permite fechar el cruce.

## Hipótesis

1. Al aprender las diferencias cromáticas y temporales de cada observación frente a una recuperación completa simulada de la misma familia se puede estimar si una señal óptica está enmascarando un déficit del tejido.
2. El desfase de la huella de las 13 zonas respecto de los ocho testigos a diferentes escalas temporales ayuda a separar una causa local de la luz compartida.
3. Una estimación de riesgo en una sola toma requiere controles de otras causas además de la recuperación parcial. Una sombra puede parecer más convincente que la propia llegada.
4. Se compararán las nuevas redes con la alternativa de reutilizar las representaciones de 641S para juzgar cada caso. Se intentará corregir los tiempos aparte de las decisiones de admisión.

Se mantienen la referencia en el primer movimiento de retirada, el objetivo del 90 % tisular y la ventana de respuesta en (0, 8] s. Una imagen parcialmente recuperada no se normaliza por la última muestra. La salida usa una sola exposición con hasta 10 s de señal, con sitio y retirada ya identificados. La lectura nunca recibe identificador, tipo de simulador, duración programada ni el otro miembro del par.

## Separación de datos

Los cuatro trabajadores de nube generan familias en intervalos de 8.192 semillas que empiezan en 10.600.000, 10.600.000, 10.610.000 y 10.620.000. Los dos primeros usan los mismos datos e inicialización. El primero se entrena sin la supervisión por pares y el segundo la añade. La inferencia combina las tres redes que aprendieron de pares. Los exámenes de 642 y 643 se reutilizan **solo como desarrollo**. e642 y f642 sirven para ajustar la fusión y g643 y h643 para explorar las reglas. Se excluyen h635, la reserva 2.1.5, los videos privados y los exámenes de esta ronda.

## Decisión antes de abrir los resultados

El examen 649 usa e649 y f649 con 2.048 familias nuevas por réplica y tres exposiciones por familia. Se mantiene el criterio de 642 en cada una de las seis celdas. Se descarta cualquier lector que mida un control o una llegada pendiente que 641S respetaba, aunque reduzca el recuento total. Se exige que el incremento del error absoluto medio en tomas comunes sea como máximo 0,005 s por celda tanto en el total como en el grupo general. El ensayo extra con el extractor Swift veta cualquier alarma o anticipación nueva. Se mantienen todos los fallos en los denominadores.

En cada etapa se exige que el grupo general gane aciertos de error absoluto estrictamente inferior a 0,5 s, sin perder cifras en la suma de las seis celdas. Se exige aumentar U2 tanto globalmente como en el grupo general. U2 es el porcentaje de aciertos menos el porcentaje de errores sobre todas las llegadas, con penalización doble de las tasas de alarmas en controles y de anticipaciones en pendientes. Las celdas tienen el mismo peso. La comparación usa remuestreo por familia manteniendo juntas sus exposiciones. Los intervalos son descriptivos.

La confirmación en g650 y h650 repite las condiciones del examen de señales con 4.096 familias adicionales. Se conserva el orden inicial por U2 global, con el menor incremento del error común en caso de empate. Se adopta el primero que se mantenga por encima de 641S y cumpla los vetos en ambas etapas. Un candidato descartado no puede reingresar. Si ninguno califica se conserva 641S. No se ajustan reglas ni pesos tras abrir el examen. Una mejora simulada es evidencia técnica, sin validación clínica.

## Candidatos congelados al terminar el desarrollo

Las comparaciones usan los pesos archivados y las constantes de `decision648.py`. Se probó el margen con distintos límites en g643 y h643. Los recuentos de [desarrollo](Desarrollo648.csv) son optimistas por diseño. Se cierra la búsqueda antes del examen 649.

| Lector | Corrección del reloj existente | Regla para nuevas mediciones | Revisa cifras existentes |
|---|---|---|---|
| 646A | Ninguna | Redes anteriores, variante amplia | No |
| 647T | 45 % de la diferencia acotada con 647 | Ninguna | No |
| 648C | Como 647T | Margen > 8,6 y cola estricta | No |
| 648S | Como 647T | Margen > 8,2 | No |
| 648V | Como 647T | Margen > 8,2 | Sí |
| 648A | Como 647T | Margen > 7,8 | Sí |
| 648D | Como 647T | Evidencia fuerte de tres clasificadores, por separado | No |

En las alternativas 648 se exige además concordancia de los relojes, evidencia de recuperación, observaciones válidas y que 636 y 641S se hayan abstenido. La cifra nueva promedia los relojes 639 y 647. El margen integra la evidencia de pares con la de una sola escena y aumenta la exigencia a partir de 4 s. La revisión adicional exige indicios concordantes de recuperación incompleta en las redes 645 y 647. La decisión de promoción usa los criterios registrados arriba, incluso cuando un veto invalida la mayor ganancia de cobertura.
