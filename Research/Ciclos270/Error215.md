# La misma recuperación con cinco niveles de compresión

Análisis posterior al cierre. Se reprodujeron las cuatro películas centinela de una mano sintética del banco 215 desde la misma entrada de píxeles RGB. Para cada una se realizaron cinco codificaciones H.264. Se comprobó mediante SHA-256 que la configuración original reprodujera exactamente el archivo anterior. No se modificaron los algoritmos, los resultados del examen ni los denominadores.

| Película | CRF 14 | CRF 18 | CRF 23 | CRF 27 original | CRF 31 |
|---|---:|---:|---:|---:|---:|
| Cruce a 7,636 s | 7,429 s | — | — | 7,727 s | — |
| Detención en 89,42 % | — | — | — | **7,628 s · FP** | — |
| Detención con destello | — | — | — | — | — |
| Detención con cambio cromático | — | — | — | — | — |

Una raya indica que 274 se abstuvo. Con CRF 14 se mantuvo un acierto y se rechazaron los tres controles. Con CRF 18, 23 y 31 también se perdió el acierto. Cada comparación corresponde a las mismas cuatro escenas. No cabe inferir un valor óptimo de CRF ni extrapolar directamente a la cámara de un teléfono.

## El mecanismo que sigue fallando

En la pareja original, las recuperaciones programadas al final son 98,32 % y 89,42 %. La mediana de las cuatro zonas del método anterior termina con el orden invertido por 0,5 puntos. Incluso una señal suave puede tener una referencia común desplazada. La versión 274 acierta en el orden medio de los últimos 1,5 s, pero solo separa las tomas por unos 0,5 puntos. Para el control, estima el 94,3 % y conserva el 90,9 % tras la perturbación óptica. El contraste de trayectorias favorece la recuperación aun bajo la deriva ensayada. El apoyo neuronal al cruce es 95,4 %. Ninguna de estas cifras equivale a una probabilidad clínica.

La misma detención con cambio cromático también superó el contraste de trayectorias. En ese caso 274 se abstuvo por falta de contraste regional. El umbral de perturbación cubre variaciones observadas en desarrollo. Esta prueba demuestra que existen errores mayores que ese margen. Por ello, estimar la incertidumbre con varias redes que ven la misma señal no basta.

Además de revisar el [caso detallado](Caso215.json), el [registro de las 20 conversiones](Codificacion.json) permite localizar qué comprobación intervino en cada una. El [panel](Panel.html) muestra las curvas y la tabla de cada toma.

La siguiente prueba debería usar escenas nuevas con un cruce y una detención emparejados, capturar los mismos píxeles antes y después de comprimir y comparar contra una señal independiente. Hay que medir cuánto de la diferencia original permanece y cuánto error introducen la cámara, el movimiento y la reconstrucción. Esta hipótesis exige una evaluación nueva. No se puede cambiar el umbral tras ver esta mano.
