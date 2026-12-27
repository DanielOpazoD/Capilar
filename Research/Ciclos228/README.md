# Capilar 228–232 · Seguir el mismo tejido y decidir cuándo medir

[Panel interactivo](Panel.html) · [Datos por video](Tomas.csv) · [Criterios previos](Protocolo.md) · [Resultados](Resultado.json) · [Auditoría](Auditoria.json) · [Reproducción](Reproducir.md)

**El 232 queda en investigación.** En el examen 233 mejoró frente al 226, pero igualó la cobertura del 220. Solo ganó un acierto frente al 220 y en la prueba adicional perdió uno. La mejora de la localización es más clara que la del tiempo. Se mantiene el programa instalado. El estudio carece de una referencia de T90 en personas.

## Resultado principal

Se evaluaron 1.920 MP4 nuevos con 240 manos simuladas. Cada mano aporta varios videos relacionados. El T90 cuenta desde la retirada del operador hasta el 90 % de recuperación del color. Se mide con hasta 9,9 s de observación tras la marca estimada, de forma retrospectiva. Desde 8 s se muestra «≥8 s» si se confirma el cruce. El análisis conserva los tiempos internos. Las nueve pérdidas de perfil permanecen en los denominadores.

| Lector | Cifras válidas de 864 | Cobertura | Aciertos <0,50 s | Aciertos entre cifras válidas | Error absoluto medio | FP en 1.056 controles |
|---|---:|---:|---:|---:|---:|---:|
| 220 | 215 | 24,88 % | 202 | 93,95 % | 0,2032 s | 0 |
| 226 | 213 | 24,65 % | 200 | 93,90 % | 0,2007 s | 0 |
| 232 | 215 | 24,88 % | 203 | 94,42 % | 0,1990 s | 0 |

En el 232, 203 de 864 recuperaciones, el 23,50 %, obtuvieron una cifra con el error deseado. Las 215 mediciones corresponden a 89 manos. Doce tuvieron errores desde 0,50 s y menores de 1 s. Ninguna se emitió antes del cruce verdadero. El 95 % central de 30.000 remuestreos bayesianos de manos por grupo situó el cambio de error medio frente al 220 entre −8,57 y +0,21 ms. Los datos admiten una diferencia nula. El objetivo secundario de cobertura era 30 %.

| Grupo del 232 | Recuperaciones | Cifras válidas | Aciertos | Error medio |
|---|---:|---:|---:|---:|
| Menos de 3 s | 136 | 70 | 68 | 0,152 s |
| De 3 a menos de 6 s | 152 | 39 | 38 | 0,163 s |
| De 6 a menos de 8 s | 480 | 101 | 92 | 0,247 s |
| Desde 8 s | 96 | 5 | 5 | 0,175 s |
| Con guante | 448 | 77 | 73 | 0,211 s |
| Sin guante | 416 | 138 | 130 | 0,192 s |
| Dos dedos | 582 | 161 | 155 | 0,190 s |
| Tres dedos | 282 | 54 | 48 | 0,227 s |

Los grupos de guantes y dedos se solapan con los de duración. Las diferencias no aíslan efectos causales. En el reto lento se midieron 19 de 192 casos de contraste basal y 75 de 192 de contraste alto. Es arriesgado extrapolar el error de los casos aceptados a todos los videos.

## Qué aportó cada ciclo

**228 · Identidad anatómica.** Se comparan la silueta que aparece al retirarse el operador, la continuidad con la falange y el movimiento relativo al fondo. Tras un piloto de 64 manos, el acierto conjunto pasó de 209 a 217 de 240 maniobras. Con guante pasó de 109 a 116 de 124. Sin guante pasó de 100 a 101 de 116. Se usaron recortes simulados que comenzaban bajo presión. Se exigió error temporal menor de 150 ms y distancia al centro de hasta seis píxeles en 48 × 80. De 226 marcas, nueve quedaron demasiado lejos. Hubo cero avisos en 240 inversiones y 240 desplazamientos de cámara. Esta rama de revisión separada todavía no autoriza una cifra de T90. [Localización](Localizacion.json) · [Revisión de Gemini Neon](Neon.md).

**229 · Color y anatomía en redes neuronales.** Cuatro GPU L4 de Google Cloud entrenaron ocho redes con perfiles simulados, 25.600 pasos y 2.457.600 presentaciones con repetición. Se compararon el modelo base, la resta del componente cromático común, un grafo de regiones vecinas y ambas operaciones. Antes de los filtros de seguridad y sobre los 860 perfiles de recuperación disponibles, cada familia acertó respectivamente 487, 495, 490 y 462 tiempos al usar su mediana condicional. El promedio de las distribuciones acertó 495, pero también asignó más del 90 % de probabilidad de cruce a seis controles. El lector conserva barreras adicionales. [Entrenamiento, pruebas de perturbación y cierre](nube/README.md).

**230 · Pliegues y seguimiento.** En 40 pulpejos fotografiados con movimiento simulado, el registro correcto con oclusión parcial pasó de 0 a 93 de 240 poses. Con giro y reflejo móvil bajó de 217 a 181. En piel dorsal de 18 videos reales, conservar resolución antes de comprimir fue más útil que cambiar el lector en varias pruebas. En un control exploratorio se aceptaron 125 de 132 empalmes entre archivos de una misma serie. Podían mostrar el mismo operador. Ese resultado cuestiona la continuidad entre tomas y no se cuenta como FP del T90. El registro 230 sigue separado. [Transferencia y fallos](tejido/README.md).

**231 · Contraste físico.** Se ajustó el eje (G − R) − 0,3051 × (G − B) en coordenadas logarítmicas a partir de parches de 19 videos de antebrazo y se comprobó en otros nueve archivos. La variación rápida bajó de 0,04716 a 0,04228, un 10,3 %. Puede incluir movimiento y cambios reales de tejido. En una prueba posterior del clasificador óptico aislado, al omitir la corrección y mantener los pesos, el área bajo la curva ROC de cruce subió de 0,661 a 0,690 en el grupo de deriva simulada. La reducción de variación por sí sola no acredita mejor separación. [Mediciones de color](Ruido.json) · [Sensibilidad](Sensibilidad.json).

**232 · Decisión y precisión temporal.** Se conserva cada admisión del 220. Cuando 220 y 226 coinciden en admitir, se usa el tiempo del 226. En las demás recuperaciones se evalúa un rescate con contraste de cinco zonas centrales, ocho periféricas, halo y falange, acuerdo de redes y riesgo estimado por regresiones y 112 árboles. La corrección para rescates combina el tiempo propuesto por 220 con la mediana condicional de la distribución neuronal media y limita el desplazamiento a 180 ms. El desarrollo por campañas admitió tres rescates correctos. En el examen nuevo, ninguno. Toda la ganancia frente al 220 en ese examen se explica por revisar la fecha. [Desarrollo](Desarrollo232.json) · [Regla](Regla232.json).

## Por qué se abstuvo y dónde se equivocó

En 649 recuperaciones sin cifra, cuatro perdieron el seguimiento y doce fallaron la geometría. De las otras 633, tras exigir contraste quedaron 287 y tras pedir respaldo previo quedaron 112. Pasaron 40 la siguiente prueba de cruce y riesgo, 20 el consenso, 18 el margen de seguridad y siete la dispersión entre relojes. Ninguna superó la última evaluación de precisión. Cinco de las siete habrían acertado y dos habrían fallado por al menos medio segundo. Es un análisis posterior que no autoriza retirar ese filtro. [Desglose acumulado](Filtros.json).

En 12.864 lecturas por motor, incluidas 12.096 claves distintas y sus recodificaciones, el 220 dio tres falsos positivos, el 226 cuatro y el 232 tres. Se cuenta como FP toda cifra sin cruce verdadero o emitida antes de él. El 232 conservó exactamente los tres errores del 220. Los tres ocurrieron con giro y detención en 89,65 %, 87,86 % y 89,27 %. El 226 también aceptó una detención en 89,8 % con compresión fuerte. En ese conjunto amplio el 232 añadió dos mediciones correctas frente al 220, ambas de una misma mano. Las repeticiones de compresión no son evidencia independiente. [Escenarios](Etiquetas.json) · [Relectura desde 40 MP4](Relectura.json).

## Prueba adicional, después del examen

Se congeló una [variante](Puente.md) que admite un rescate si coinciden el 226 y el contraste óptico. En 576 videos nuevos de 64 manos, el 220 obtuvo 79 aciertos entre 80 cifras, el 226 obtuvo 80 entre 82, el 232 obtuvo 78 entre 80 y la variante 80 entre 82. Hubo 256 recuperaciones y 320 controles, sin falsos positivos en ese lote. La variante añadió dos mediciones correctas frente al 220, pero volvió a aceptar el falso positivo de compresión fuerte en la auditoría histórica. Se descartó. El 232 también quedó por debajo del 220 en aciertos en este lote pese a bajar el error medio de 0,1734 a 0,1679 s.

## Qué hace falta en videos reales

De [70 archivos públicos de desarrollo](Publicos.json), 54 no eran verticales y en los otros 16 no se confirmó la retirada. Incluyen otras regiones y maniobras. Los subconjuntos de 18 y 28 archivos se tomaron del inventario de desarrollo. Faltan grabaciones del pulpejo con anotaciones independientes del dedo objetivo, la salida del operador y el cruce. Un seguimiento estable puede estar siguiendo un dedo equivocado.

La siguiente prueba debería combinar giro, guante y luz variable con pausas cercanas al 90 %. En [380 pares simulados](banco/README.md), 66 aún no mostraban diferencias en las ventanas de tejido al T90. Medio segundo después solo siete seguían iguales con 13 zonas y cinco con 127 puntos. Conviene estudiar el cambio posterior esperado con referencias de luz que puedan fallar, y medir de nuevo desde videos truncados para evitar que imágenes futuras afecten al registro. Las diferencias de píxel por sí solas no confirman recuperación.

**Recursos.** El entrenamiento usó perfiles sintéticos. Las imágenes reales permanecieron locales. El coste estimado con espera fue de USD 0,35 para la ronda y USD 25,86 acumulados de USD 100. La facturación definitiva puede diferir. Se retiraron los recursos temporales y se verificó la restauración de permisos y servicios. [Registro de ejecución](nube/Nube.json).
