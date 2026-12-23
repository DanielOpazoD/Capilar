# Decisión previa al examen

Se comparan cuatro réplicas con la corrección estimada y cuatro entrenadas de forma equivalente con el color observado. Las arquitecturas y semillas son iguales. El conjunto de 60 manos de calibración sirve también para elegir la época entre 13 puntos por réplica. Las cifras de calibración solo sirven para desarrollar la política. Las salidas de la red son puntuaciones, sin interpretación como probabilidades calibradas.

| Variante | Admisión | Reloj |
|---|---|---|
| 334R | Heredada | Heredado |
| Fecha | Mismas admisiones e instante histórico | Temporal corregido si hay soporte y concordancia del inicio, de lo contrario 334R |
| Estricto, candidato principal | Intersección de 334R con el control de calidad y el veto de la red | Temporal corregido |
| Amplio | Estricto y recuperaciones adicionales por encima del máximo de controles de calibración más 0,05, con soporte | Temporal corregido |
| Libre | Control de calidad y veto, sin exigir admisión previa | Temporal corregido |

Se exige que haya apoyo de al menos dos sectores exteriores en la mitad de las ventanas, desacuerdo mediano entre fondo y falange menor de 4 unidades de 100 × Δlog(G/R), y si hay una lectura anterior, concordancia del inicio en 0,1 s. El umbral del veto maximiza en calibración aciertos conjuntos menos dos por falsa alarma y 0,25 por error de al menos un segundo, conservando al menos 75 % de los aciertos disponibles con soporte. La ampliación no puede reabrir una salida vetada. Las ramas libres y de control sirven para diagnosticar. Las fechas de una emisión previa se puntúan con su hora original de emisión. Las nuevas se puntúan tras observar 9,9 s desde la retirada detectada.

Además del plan, se somete la rama estricta a un cambio inverso únicamente en las mediciones de referencia exteriores. Es una intervención sobre las señales de los testigos, posterior al seguimiento, no una captura real. Se compara la exactitud del reloj condicionado al cruce con y sin corrección, corrigiendo con la ganancia programada y con la de otra mano. La ganancia programada solo se usa como diagnóstico. En la luz no uniforme se corrige según la abscisa observada del centro. Los resultados condicionales del reloj ignoran el permiso de emitir, por lo que no son cobertura.
