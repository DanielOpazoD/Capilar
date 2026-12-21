# Capilar 192–196 · Por qué se adelanta el final

[Laboratorio interactivo](Panel.html) · [Resultados por video](Tomas.csv) · [Protocolo](Protocolo.md) · [Reproducción](Reproducir.md)

**El 196 no superó los criterios para reemplazar al 178.** En las 178 recuperaciones medidas también por el 190, redujo el error absoluto medio en tres milésimas de segundo y perdió dos aciertos netos. Ninguno de los dos anunció un cruce falso en el examen. Se mantiene el 178 como referencia, el 182 como comparador de cobertura y el 190 como comparador experimental. Las aplicaciones de Mac y iPhone siguen sin cambios.

Investigación de ingeniería en videos simulados. No se ha establecido el rendimiento clínico, la superioridad sobre observadores humanos ni la equivalencia entre el color de la imagen y el flujo sanguíneo.

## Qué se mide

Se estima cuánto tarda en regresar el 90 % del color del mismo tejido del pulpejo comprimido, contando desde el comienzo de la retirada del operador. La fecha real del simulador es el cruce de su curva de recuperación. Se distinguen dos relojes. El primero indica cuándo se estima que ocurrió el cruce. El segundo indica cuándo el lector dispone de la grabación para anunciarlo, a los 9,9 s de la retirada estimada. El lector individual muestra «≥8 s» desde ese límite. Las métricas usan los tiempos internos sin redondearlos ni recortarlos a 8 s.

El acierto exige un error absoluto menor de 0,50 s. La precisión de esta tabla es la proporción de aciertos entre tiempos válidos. La cobertura divide los tiempos válidos por todas las recuperaciones, incluidas las que perdieron seguimiento. Es falso positivo emitir un T90 en un control o anunciarlo antes del cruce verdadero. Una fecha reconstruida demasiado temprana y anunciada después del cruce cuenta como error de tiempo. Por eso puede haber errores graves con cero falsos positivos.

## Examen 197

Se fijaron los pesos y la regla de decisión en el [sello](Sello.json) antes de examinar [1.920 MP4 de 240 manos nuevas](banco/README.md). La prueba incluye 864 recuperaciones y 1.056 controles. Se perdieron 14 seguimientos. El 196 midió al menos una recuperación en 74 manos. Las repeticiones de una mano están correlacionadas.

| Lector | Medidas | Cobertura | Aciertos | Precisión | Error absoluto medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|---:|
| 178 | 169 | 19,6 % | 147 | 87,0 % | 0,259 s | 3 | 0 |
| 182 | 172 | 19,9 % | 148 | 86,0 % | 0,258 s | 3 | 0 |
| 190 | 178 | 20,6 % | 155 | 87,1 % | 0,259 s | 3 | 0 |
| 196 completo | 178 | 20,6 % | 153 | 86,0 % | 0,256 s | 3 | 0 |
| Sin curvas nuevas | 180 | 20,8 % | 156 | 86,7 % | 0,244 s | 2 | 0 |
| Sin confianza auxiliar | 179 | 20,7 % | 155 | 86,6 % | 0,240 s | 2 | 0 |

El 196 añadió nueve cifras al 178 y acertó seis de esas nueve. Frente al 190 ganó dos aciertos y perdió cuatro. [Seis cambios de categoría y tres errores grandes](Cambios.json) muestran los casos. El intervalo central del 95 % para la diferencia de precisión frente al 190 va de −4,57 a +1,62 puntos porcentuales. Para el cambio de error absoluto medio va de −0,0124 a +0,0068 s. Se hicieron 30.000 remuestreos bayesianos pareados por mano y estratificados por escenario. La [decisión formal](Resultado.json) falló en aciertos y precisión. Tampoco se llegó a la meta adicional de 30 % de cobertura.

Cada variante parcial se calibró de nuevo en desarrollo. Sus diferencias incluyen la política de admisión. Elegir ahora la variante con mejores resultados sobre este examen introduciría sesgo de selección. En la [relectura desde 39 MP4](Relectura.json), las decisiones de 178, 182, 190 y 196 coincidieron con el procesamiento por lotes. La mayor diferencia de tiempo fue inferior a una millonésima de segundo.

## Qué aprendimos en los cinco ciclos

**192 · Ampliar los tiempos de entrenamiento.** Se generaron [576 videos de 144 manos](continuo/README.md) con dos recuperaciones y dos controles por mano. Se amplió el rango de la parte nueva de los lotes de 6–8 a 4–9 s. Las manos, las cámaras y la mezcla histórica fueron comunes. Se entrenó con 5.709 perfiles históricos más los perfiles nuevos asignados a cada brazo. La selección de pesos usó 1.915 perfiles separados.

**193 · Corregir el sesgo durante el aprendizaje.** Se cruzó el rango con una penalización de residuos por tramos, dando menos peso a predicciones dispersas. Dos semillas por combinación. La tabla usa las 382 recuperaciones lentas con perfil, incluso las rechazadas. Se calcula la mediana condicionada a que hubo cruce. Un valor positivo indica retraso y uno negativo, adelanto. Estas son estimaciones internas de la red antes de decidir si hay suficiente evidencia para dar una cifra.

| Entrenamiento adicional | Sesgo entre 6 y 6,25 s | Sesgo entre 7,75 y 8 s | Error absoluto medio | Aciertos / 382 |
|---|---:|---:|---:|---:|
| 6–8 s | +0,476 s | −0,536 s | 0,443 s | 258 |
| 4–9 s | +0,401 s | −0,562 s | 0,524 s | 235 |
| 6–8 s con penalización | +0,480 s | −0,495 s | 0,500 s | 249 |
| 4–9 s con penalización | +0,238 s | −0,583 s | 0,642 s | 207 |
| Promedio de las ocho redes | +0,405 s | −0,536 s | 0,501 s | 241 |

Ampliar el rango alivió el retraso cerca de 6 s y empeoró el adelanto cerca de 8 s. Sin penalización, el error absoluto medio aumentó 0,081 s, con intervalo descriptivo por mano de +0,035 a +0,133 s. La mejora en ambos extremos que se observaba durante la selección no se reprodujo. En las dos familias de curvas reservadas el rango amplio sí redujo ese error de 0,597 a 0,520 s. [Resultados por combinación y contraste](Brazos.json).

**194 · Reconstruir el tramo final.** Se [ajustaron seis formas](curvas194.py) del déficit de color a 38 ventanas del video. Cuatro exponenciales de distinta curvatura, una suma de dos exponenciales y una recuperación con pausa compitieron con alternativas que se detienen al 89 %. El ajuste pondera el ruido y permite desplazamiento y amplitud regularizados. El desacuerdo entre modelos limita la corrección. En el examen, prescindir de esta capa dejó un error grande menos. No hay evidencia suficiente para exigirla.

**195 · Aprender cuándo la señal alcanza.** La red combina 13 zonas y dos referencias espaciales, con una GRU bidireccional de dos capas y salidas para cruce, fecha y suficiencia. La probabilidad de acertar en menos de 0,50 s obtuvo un error cuadrático de probabilidad de 0,101 frente a 0,185 al usar la probabilidad de cruce como sustituto. Esta comparación evalúa la media temporal de la red y cuenta los controles como ausencia de acierto. En la mezcla, 13 controles con perfil pasaron de 90 % de probabilidad bruta de cruce. Ninguno se convirtió en cifra del lector final. La confianza por sí sola no basta. [Entrenamiento y calibración](nube/README.md).

**196 · Integrar los relojes y abstenerse.** La [fusión](fusion196.py) combina la distribución histórica y la nueva con pesos de 65 % y 35 %. La corrección aprendida se limita a ±0,28 s antes de reducirla por desacuerdo. La política aprende riesgos separados de cruce y error, con opción de vetar decisiones previas. El veto de cifras heredadas quedó desactivado por la selección en desarrollo. En 197 la política completa admitió exactamente los mismos casos que el 190. El [ajuste](Desarrollo.json) separó por turnos las campañas 149, 155, 161 y 167, ya conocidas por componentes históricos. No se usaron los exámenes ni la reserva 2.1.5 para calibrar.

## Dónde falla el final

En las 178 cifras del 196, el error absoluto medio de la retirada fue 0,010 s. Los 25 errores de al menos medio segundo persistieron al recalcular la duración con la retirada real y conservar fijo el final estimado en el reloj del video. Este ejercicio aísla el error aritmético del inicio. Reextraer el tejido desde otra retirada podría también modificar el final.

El [reto lento](Diagnostico.json) contiene 384 recuperaciones de 6–8 s y 384 controles. El 196 midió 65 y acertó 55 frente a 58 del 190. Sus diez errores fueron adelantos. En contraste base hubo dos cifras en 192 recuperaciones y ambas se adelantaron más de 1 s. En contraste aumentado hubo 63 cifras en 192 y 55 aciertos. En el examen completo hay 480 recuperaciones de 6–8 s al incluir otros escenarios, con 75 medidas y 64 aciertos del 196.

En la [transferencia](Transferencia.json) a 48 manos nuevas se obtuvo 17/21 en 96 recuperaciones y cero falsos en 96 controles. A igual mano y T90, las familias Hill y gamma generaron fechas neuronales que distaron al menos 0,50 s en 20 de las 47 manos con ambos perfiles disponibles. Solo siete manos recibieron cifra en ambas curvas. La diferencia absoluta media de las fechas internas fue de 0,522 s. En la [regresión histórica de 185](Regresion.json), ya conocida, el 196 acertó 17 de 17 cifras en 96 recuperaciones, con cero falsos en 96 controles.

## Dos experimentos adicionales

**¿El registro usa cuadros futuros?** En [184 de 382 pares alineados](banco/Adelantos.json), cambiar la iluminación futura alteró datos anteriores al primer píxel distinto. Al usar [las coordenadas del primer video en ambos](Origen.json) quedaron cero diferencias prematuras. Esta intervención solo sirve para localizar el efecto. La [segunda consulta a Gemini Neon](NeonRegistro.md) propuso ocultar los cuadros posteriores a un corte.

En la [prueba de prefijos individuales](PrefijoIndividual.json), 78 pares no tenían ninguna ventana cerrada antes del cambio y 20 de los 304 restantes perdieron seguimiento o concordancia de inicio. En los mismos 284 pares evaluables los adelantos pasaron de 172 a cero. Se verificaron únicamente los cierres a 0,625 y 0,875 s que precedían a la alteración. La rama es experimental. El lector completo sigue siendo retrospectivo.

**¿Bastaría con más exposición?** En un [ensayo posterior de 144 videos](Contraste.json) se repitieron 24 manos nuevas, con y sin cruce, en tres condiciones. Cada mano mantuvo su T90, cámara y perturbaciones. Se cambió un factor por vez.

| Condición | Medidas / 24 | Aciertos | Falsos / 24 controles |
|---|---:|---:|---:|
| Base | 0 | 0 | 0 |
| Exposición ×1,48 | 0 | 0 | 0 |
| Componente de color del tejido ×3,25 | 6 | 6 | 0 |

Aumentar la intensidad del componente tisular dentro del simulador redujo el error medio de la red en 0,145 s entre 22 pares comparables. Cambiar la exposición lo aumentó en 0,040 s entre 23 pares. Estos tamaños son exploratorios. El primer cambio altera la señal antes del ruido y la compresión. No se puede inferir el mismo efecto editando un video ni recomendar un ajuste de cámara a partir de este ensayo.

## Decisión y siguiente prueba

Priorizaría medir cuánta información conserva la señal real alrededor del 90 %. Cruzaría en otras manos la misma recuperación con diferentes niveles de ruido, compresión, exposición y reflejo, con control de detención emparejado. Compararía una captura con exposición y balance bloqueados frente a la automática y exigiría que el seguimiento respete los prefijos. La primera candidata a contrastar de nuevo sería la variante sin las curvas nuevas, junto con el 178 y el 190 congelados. Antes de modificar la aplicación hace falta una referencia independiente en grabaciones reales autorizadas.

El [registro de Google Cloud](nube/Nube.json) documenta cuatro NVIDIA L4, ocho redes, 25.600 pasos y el cierre de los recursos temporales. La estimación con espera es de 0,33 USD en esta ronda y 23,51 USD acumulados desde el ciclo 77 sobre el límite de 100 USD. No es una factura conciliada.
