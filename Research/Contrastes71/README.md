# Capilar 71 · ¿El pulpejo alcanzó el 90 %?

17 y 18 de diciembre de 2026 · Investigación en video simulado

**Se obtuvieron siete mediciones lentas adicionales y seis acertaron con menos de medio segundo de error.** Las nuevas mediciones tuvieron un error absoluto medio de 0,213 s. Se conservaron los tres falsos positivos de la cadena anterior. La cobertura sigue siendo baja y el resultado queda en investigación. La aplicación de iPhone y el motor Swift permanecen iguales.

## Comparación en los mismos videos

Se comparó 67 + 69B + 70C con la misma cadena más la extensión 71 tras una abstención. Los dos exámenes incluyen 320 manos nuevas, dos rellenos lentos por mano y 1.280 controles. Los números de la ronda 70 procedían de otros videos. Se volvió a ejecutar la referencia sobre las escenas de 71.

| Resultado en los 1.920 videos | Hasta 70C | Con 71 |
|---|---:|---:|
| Cifras válidas en 640 cruces reales del simulador | 30 | 37 |
| Cobertura de los cruces | 4,69 % | 5,78 % |
| Cifras con error absoluto menor de 0,5 s | 11 de 30 | 17 de 37 |
| Acierto entre las cifras válidas | 36,7 % | 45,9 % |
| Acierto sobre los 640 cruces | 1,72 % | 2,66 % |
| Error absoluto medio de las cifras válidas | 0,805 s | 0,693 s |
| Percentil 90 del error | 1,203 s | 1,143 s |
| Falsos positivos en los 1.280 controles | 3 | 3 |
| Emisiones anteriores al cruce | 0 | 0 |

La cobertura ganó 1,09 puntos porcentuales. En 5.000 remuestreos por mano, el intervalo percentil del 95 % para la diferencia fue de +0,31 a +2,03 puntos. El intervalo de la diferencia de error medio fue de −0,251 a −0,029 s. Estos intervalos reflejan variación entre manos del simulador. Con cero fallos nuevos observados, el límite unilateral del 95 % para al menos una falsa emisión nueva por mano sería 0,93 % bajo independencia entre manos. No se ha estimado el riesgo real en personas.

| Subgrupo | Cruces | Cifras con 70C → 71 | Aciertos con 70C → 71 |
|---|---:|---:|---:|
| De 6 a menos de 7,5 s | 320 | 25 → 30 | 9 → 14 |
| De 7,5 a menos de 9,5 s | 320 | 5 → 7 | 2 → 3 |
| De ellos, 9 s o más | 82 | 0 → 0 | 0 → 0 |
| Operador con guante | 346 | 17 → 19 | 8 → 9 |
| Operador sin guante | 294 | 13 → 18 | 3 → 8 |
| Sin rebote simulado | 484 | 14 → 18 | 6 → 10 |

Los subgrupos se superponen. De las siete nuevas cifras, cuatro proceden de recuperaciones sin rebote y las cuatro acertaron. El mayor error añadido fue un rebote de 8,63 s que se estimó en 7,93 s. El primer examen añadió tres cifras y la réplica cuatro. Las tres falsas detecciones previas fueron detenciones bruscas.

En los 10.656 videos históricos hubo también siete cifras válidas adicionales, cinco nuevos aciertos y los mismos 33 falsos positivos. Se verificaron uno a uno los identificadores y tiempos de la referencia. El conjunto histórico ya se ha usado para comparar otras generaciones y se informa por separado. En las dos series juntas se conservaron las 419 emisiones previas en 12.576 identidades únicas.

## Qué cambió

1. **Detenciones y rebote.** El simulador cubre detenciones continuas entre 80 y 89,99 %, abruptas o suaves, recuperaciones con residuo y pulsos de rebote. El modelo predice déficit y verde con signo. En el barrido anterior del 80 al 95 %, la banda del verde cubrió todas las películas legibles de un 79,7 % de las manos frente al 32,9 % previo. Parte de la mejora se consiguió ensanchando la banda media de 2,64 a 4,05 niveles. Sigue por debajo del 90 % nominal. En los exámenes nuevos las bandas temporales condicionales se estrecharon de 4,01 a 3,23 s, con cobertura por mano de 92,4 % a 90,2 %.
2. **Textura del mismo tejido.** En 108 películas el error medio de las 13 zonas bajó de 3,25 a 3,18 píxeles y la deriva de 1,52 a 1,42. Retirar la corrección central sin reentrenar conservó los recuentos de cifras y aciertos. El error temporal subió de 0,693 a 0,707 s. La mejora espacial fue modesta.
3. **Tres reconstrucciones.** La red recibe un video y estima la cámara bajo recuperación, detención y ausencia de relleno. En 632 pares, la trayectoria nula tuvo 2,47 niveles de error frente a 6,75 copiando la película observada. Para el final del desenlace opuesto la red tuvo 1,89 niveles frente a 1,14 copiando la observación. Elegir la curva más próxima acertó solo el 53,6 %. El orden de las puntuaciones de cada par bajó de 81,6 % a 81,0 %, aunque el orden por verde residual subió de 71,8 % a 78,5 %. La reconstrucción alternativa sigue siendo la parte más débil.

**Seguridad óptica.** Durante el desarrollo, un cambio localizado de tres niveles de verde engañó a los modelos. La regla inicial que evitaba todas las falsas alarmas de desarrollo también descartaba todas las cifras nuevas. Se añadió una comprobación entre rojo, verde y azul, contrastando el pulpejo con la falange. Se congeló el código y la regla en b5edef4 antes de abrir los exámenes. En las pruebas finales, la extensión no añadió cifras en 768 perturbaciones de controles. Esas variantes comparten 64 manos. Usar solo la puntuación media positiva de las tres redes habría producido 149 falsos positivos en el examen principal.

## La prueba que revela el límite

Se trasplantaron 156 pulsos de color a la detención, el nulo y la trayectoria activa de la misma mano. En 265 variantes sin cruce aparente o sin blanqueamiento inicial, la extensión no emitió tiempos. Las redes por separado dieron 25, 15 y 22 votos positivos. Cinco coincidieron en las tres redes. Esos votos no pueden usarse como decisiones.

En las otras 203 variantes la intervención óptica hizo cruzar el umbral aparente. Dos engañaron a la cadena completa, ambas en una misma mano. El tejido simulado llegó al 88,8 y al 88,9 %, mientras la apariencia alcanzó 100,2 y 97,7 %. Las dos versiones emitieron 7,14 y 8,77 s. Se verificó que el componente anterior 67 ya los entregaba. El episodio muestra un riesgo real del método de observación en la simulación. La concordancia entre redes puede ocurrir incluso sin recuperación suficiente del tejido.

## Dónde seguir

El rastreador obtuvo muestras en 1.896 de los 1.920 videos. En 441 de los 610 cruces sin cifra previa, el filtro preliminar encontró evidencia insuficiente. Otros 55 se perdieron por diferencias entre los relojes. La siguiente prueba debería estudiar un segundo lector del contraste azul y rojo en paralelo, con variantes de iluminación que cambien varios canales a la vez y comparación en grabaciones reales independientes. Se mantienen el T90 y el origen en la primera retirada. Queda sin resolver cómo recuperar mediciones fiables cuando apenas queda tiempo tras el cruce.

## Ejecución y revisión

Tres tareas de Google Cloud con NVIDIA RTX PRO 6000 entrenaron tres redes de 806.104 parámetros cada una con 4.032 secuencias sintéticas y 672 de selección. Las tres se sobreajustaron antes del final. Se conservaron los pasos 660, 540 y 840 de 3.600. Gemini Neon propuso el tratamiento con signo, la separación por mano y las pruebas de deriva. La primera consulta de Fable 5.2 agotó su cuota. Tras el restablecimiento revisó el diseño descrito y propuso el trasplante de pulsos. La prueba complementaria se hizo después del cierre y no modificó los umbrales.

El cómputo se estima en USD 0,68 usando la espera completa del cliente para las tres tareas de [Cloud Run](https://cloud.google.com/run/pricing) y la compilación de [Cloud Build](https://cloud.google.com/build/pricing). No se verificaron la factura, el saldo de créditos ni los cargos accesorios. Se borraron los recursos temporales y se comprobó la restauración de servicios y permisos. No se utilizaron videos personales ni la reserva 2.1.5.

[Protocolo](Plan.md) · [Método y reproducción](Metodo.md) · [Corrección espectral](Espectro.md) · [Resultados](Resultados.json) · [Auditoría](Auditoria.json) · [Comparación de bandas](Comparacion.json) · [Reconstrucciones](Contrafactuales.json) · [Trasplante](Trasplante.json) · [Casos ambiguos](Ambiguos.json) · [Pruebas](Pruebas.json) · [Dispositivos](Dispositivos.json) · [Nube](Nube.json)
