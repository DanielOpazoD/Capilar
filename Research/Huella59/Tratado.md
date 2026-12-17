# ¿Cuándo vuelve el color?

## 01 · Qué hemos aprendido

Daniel propuso seguir el pulpejo comprimido desde el primer movimiento de retirada del operador. Esa elección cambió el problema. El primer cuadro visible ya puede contener tejido recuperado. El punto más blanco puede ser un reflejo. Y si el color deja de cambiar, aún falta saber si la recuperación terminó, se detuvo o quedó oculta.

**Mi conclusión.** Capilar ha aprendido a localizar mejor una perturbación y a esperar una segunda observación útil. Sigue siendo difícil decidir cuánto del cambio original queda pendiente. El próximo avance que merece una prueba es conectar la identidad de cada zona con la fiabilidad de su color y los posibles desenlaces de la curva.

### Tres denominadores para juzgar la máquina

| Pregunta | Cálculo en 59 | Resultado |
|---|---:|---:|
| ¿Cuántos cruces programados recibieron una cifra después del cruce? | 621 / 2.490 | 24,9 % |
| De esas válidas, ¿cuántas erraron menos de medio segundo? | 429 / 621 | 69,1 % |
| ¿Cuántos cruces programados terminaron con ese acierto? | 429 / 2.490 | 17,2 % |
| ¿Cuántas tomas recibieron alguna cifra, incluso falsa? | 634 / 4.344 | 14,6 % |

Además de las 621 válidas hubo 13 cierres falsos. En 3.710 tomas el sistema se abstuvo. Parte de esas abstenciones era correcta porque el simulador nunca llegó al 90 % en el plazo. El error medio absoluto de **0,483 s** solo describe las 621 válidas. El intervalo de 8 a 10 s tuvo 267 cruces y ningún acierto.

> En 59 conservé los tiempos que hubiera dado 58B. La nueva comprobación espacial añadió tres cifras acertadas en el primer examen y ninguna en la réplica. El avance importante se ve al revisar varias etapas juntas. La contribución aislada de 59 al conteo es pequeña e incierta.

Este informe distingue las observaciones de Capilar, los resultados de terceros y las propuestas por probar. Las cifras propias proceden de videos generados. La aplicación Swift distribuida sigue usando su motor anterior.

## 02 · Qué objeto estamos midiendo

La unidad de análisis es una maniobra, un área del pulpejo y un intervalo. La sangre, la forma de la piel, la luz y el procesamiento de la cámara producen conjuntamente el color. El archivo conserva unas intensidades codificadas y marcas temporales. Para convertirlas en segundos debemos decidir qué transformación cuenta como recuperación.

### Cinco preguntas sobre una misma escena

| Nivel | Pregunta | Evidencia necesaria |
|---|---|---|
| Físico | ¿Cuándo disminuye la fuerza de contacto? | Sensor sincronizado o una hipótesis explícita. |
| Cinemático | ¿Cuándo empieza a apartarse el operador? | Movimiento persistente, contacto y trayectoria. |
| Óptico | ¿Cuándo vuelve el 90 % del contraste elegido? | Mismo tejido, amplitud inicial y referencia final. |
| Perceptivo | ¿Cuándo dice una persona que volvió el color? | Varios observadores enmascarados y repeticiones. |
| Clínico | ¿Cambia una decisión o un desenlace? | Estudio con pacientes, contexto y comparador. |

Capilar inicia el reloj en el segundo nivel y coloca el final en el tercero. Deslizar un dedo sobre otro puede preceder a descargarlo. Una descarga gradual puede empezar antes de un desplazamiento visible. Conviene medir ese desfase en una submuestra, aunque el programa mantenga la definición visual que pidió Daniel.

### Decisiones explícitas

El blanco es el pulpejo comprimido. La uña visible puede ser del operador. Un guante tampoco identifica al sujeto. La referencia inicial pertenece al cambio en el tejido, aunque esté oculto al comienzo. En el lector histórico coexisten el cruce observado y estimaciones aprendidas. En la prueba nueva, la referencia correcta es el T90 global programado por el simulador.

El límite de diez segundos fija el tiempo de observación útil que se eligió para el producto. Un video puede durar hasta 40 s por el reposo, la maniobra y el resto de la grabación. El límite no prueba que dos tiempos más largos tengan igual pronóstico. Un resultado indeterminado tampoco permite afirmar que el T90 supere diez segundos.

## 03 · Por qué un final puede ser invisible

Consideremos un contraste orientado para que aumente durante la recuperación. Si C₀ es el nivel comprimido y C∞ el nivel final, la fracción recuperada es R(t) = [C(t) − C₀] / [C∞ − C₀]. El T90 es el primer tiempo desde la retirada en que R alcanza 0,90. En una señal ruidosa, otra decisión es cuánta persistencia exigir antes de aceptar ese primer cruce.

### Dos mundos que producen las mismas imágenes

Supongamos que C₀ vale 0 y el último contraste observado es 89. Si C∞ vale 98, la recuperación alcanza 90,82 %. Si vale 100, solo alcanza 89 %. Se puede construir exactamente la misma secuencia hasta ese instante en ambos mundos. Con esos datos, cualquier algoritmo determinista responderá igual en los dos y se equivocará en uno si lo obligamos a decidir.

Es una demostración de ambigüedad bajo esas hipótesis. Las imágenes pueden aportar otras pistas, como una referencia no comprimida o la distribución espacial. También puede existir información previa útil sobre finales probables. Una predicción basada en esa frecuencia debe sobrevivir a un cambio en la proporción de pausas.

### Cuánto importa un punto porcentual

En la idealización R(t) = 1 − exp(−t/τ), T90 = 2,303 τ. El intervalo de 89 a 90 % ocupa 0,0953 τ, aproximadamente el 4,14 % del T90. Para T90 de 3 y 8 s equivale a 0,124 y 0,331 s. Para una curva estancada en 89 %, el tiempo hasta el 90 % puede quedar indefinido dentro del video.

> Un pequeño error de amplitud puede ser un error temporal tolerable en una curva y decidir si el acontecimiento existe en otra. Conviene medir por separado el error en segundos, la confirmación prematura y la incertidumbre sobre la escala.

La meseta de los últimos cuadros puede fabricar una referencia demasiado baja. Imponer que el residuo del último cuadro valga cero repetiría ese problema. El reposo anterior sigue siendo una comprobación. Demostrar que puede usarse como referencia final requiere otra prueba.

## 04 · De mirar la piel a modelar la cámara

La primera etapa consistió en determinar el sitio y la validez de la maniobra. Hay que reconocer quién presiona, detectar el momento de retirada aunque aún oculte el blanco y volver a identificar el mismo dedo. La comparación humana individual de Capilar Conteo usa simulaciones y un solo observador. No permite estimar el rendimiento medio de los clínicos.

### El aprendizaje más temprano fue sobre la grabación

En la réplica de Seguimiento 2.1.8, mantener más detalle al codificar el video elevó la cobertura del 19,0 al 33,0 % con el mismo algoritmo. Cambiar solo el algoritmo con la codificación habitual la llevó del 19,4 al 19,1 %. Es evidencia local en un simulador de baja resolución. Justifica guardar el original y comparar la misma toma antes y después de comprimirla.

Las rondas de T90 y motores compararon el cruce, ajustes con asíntota fija o libre y estimación de incertidumbre. Los estudios 11 a 21 exploraron color, intervalos, desacuerdo entre zonas, fuentes heterogéneas y duración. La cifra de 24 resultados puntuales en 960 recuperaciones de 2.1.15 convivía con 332 casos interpretados. Contar un intervalo como cifra habría cambiado el significado de la cobertura.

### Qué cambió al ampliar la representación

| Etapa | Intervención | Resultado de su propio ensayo |
|---|---|---|
| 22–25 | Nueve zonas, vecino, superficie 3D, cámara y movimiento. | Se separó el T90 del color del T90 de la sangre simulada. Persistió el reflejo lento. |
| 26 | Permutar tiempos del brillo y del tejido. | 295 a 382 aciertos en 1.008 señales. |
| 27 | Densidad óptica y referencias de falange. | En 815 lecturas, el error bajó de 0,556 a 0,484 s. |
| 28 | Adaptar el uso de la falange. | 256 a 272 aciertos. Persistieron 42 falsos en 360 controles. |
| 29–30 | Corregir sesgo tardío y comprobar repetibilidad. | En 30, 1.479 a 1.593 aciertos sobre 5.400 recuperaciones. Falsos de 291 a 62 en 3.264 controles. |

Estas comparaciones tienen su propio control. No se pueden encadenar sus porcentajes como una serie única.

## 05 · De estimar un tiempo a justificarlo

**31 a 35.** Se trabajó en la referencia de color, la identidad del pulpejo con varios dedos, la representación conjunta del tiempo y el espacio y la separación del reflejo móvil. En 33 se pasó de 422 a 479 aciertos sobre 1.152 recuperaciones. En otro banco de 1.152, 34 pasó de 279 a 362. En 35 los dos motores dieron 587 cifras en 960 eventos y los aciertos pasaron de 204 a 217. La dificultad del banco importaba tanto como el cambio del modelo.

**36 a 39.** Se varió cuánta grabación quedaba después de la recuperación y se fijaron juntos origen y resultado. Tres segundos después de T90 y tres después de T99 son pruebas distintas. En 38 se redujo el error de 2,100 a 1,215 s en 147 cortes comunes de rellenos muy largos. Es conocimiento sobre extrapolación. Hoy el producto concentra su observación en los primeros diez segundos.

**40 a 44.** Se estudiaron el color final, la pausa, la reanudación y la diferencia entre observar nueva señal y dejar correr el reloj. En 43, bajar de 12 a 6 falsos costó 11 válidas y cuatro aciertos en 1.248 videos. Es una mejora de seguridad con un coste de oportunidad medido. En 44, fijar la región y añadir un reloj rápido dio 82 frente a 76 aciertos y 10 frente a 12 falsos. La cobertura perdió dos válidas.

**45 a 49.** La frontera 89–90 % obligó a separar pronóstico y confirmación. En 46, el error pasó de 1,54 a 1,59 s en un contraste difícil. En 47 se observaron 140 frente a 132 aciertos, los mismos 13 falsos y solo dos confirmaciones entre 288 casos tras una pausa. Las mallas interiores y la corrección del brillo precedieron a un aumento de 31 válidas y 26 aciertos en 49 con los mismos 38 falsos de 48T.

> Cambió el criterio de éxito. Ahora también importa cuándo se obtuvo la evidencia, qué parte se vio y si añadir cuadros modifica una decisión cerrada. Esas preguntas deben viajar con cada cifra.

Las dos páginas históricas se basan en los informes de cada ronda, README del repositorio y protocolos de T90, Seguimiento y Observador. Los ensayos originales tienen poblaciones y denominadores diferentes.

## 06 · Once políticas frente a los mismos videos

Volví a puntuar las decisiones históricas sobre 4.344 MP4 de 560 manos simuladas. Son el examen de 59 y su réplica. Cada fila recibe el mismo conjunto, con 2.490 cruces programados y 1.854 tomas sin cruce en el plazo. Se usan las visitas guardadas por la cadena de análisis de 59. Esta comparación retrospectiva no reproduce todas las aplicaciones históricas desde cero.

| Política | Válidas | Aciertos | Error medio | Falsos | Cambio en aciertos |
|---|---:|---:|---:|---:|---:|
| 50 · Densidad | 491 | 287 | 0,664 s | 28 | — |
| 51 · Centro óptico | 519 | 317 | 0,626 s | 28 | +30 |
| 52 · Esperar | 549 | 345 | 0,562 s | 16 | +28 |
| 53 · Confianza | 557 | 364 | 0,546 s | 12 | +19 |
| 54 · Centro y borde | 569 | 387 | 0,521 s | 13 | +23 |
| 55 · Gradientes | 592 | 401 | 0,515 s | 13 | +14 |
| 56 · Persistencia | 607 | 421 | 0,488 s | 13 | +20 |
| 57 · Contrafactual | 612 | 419 | 0,489 s | 12 | −2 |
| 58A · Reloj | 612 | 421 | 0,483 s | 12 | +2 |
| 58B · Ampliación | 618 | 426 | 0,484 s | 13 | +5 |
| 59 · Huella | 621 | 429 | 0,483 s | 13 | +3 |

La cobertura de cruces pasó del **19,7 al 24,9 %**. El rendimiento útil sobre todos los cruces pasó del 11,5 al 17,2 %. Los aciertos aumentaron en 142, un 49,5 % relativo. Sobre las 476 válidas comunes, el error absoluto medio pasó de 0,666 a 0,484 s. Así comprobamos si mejoraron los mismos casos.

Los falsos bajaron de 28 a 13. Se evitaron 17 y aparecieron dos en videos antes limpios. Hay un falso adicional al pasar de 53 a 54 y otro de 58A a 58B en este conjunto. La condición de cero falsos nuevos entre 58B y 59 sí se cumplió en ambos bancos.

Fuente local en datos/Trayectoria.json y Trayectoria.csv. Los números describen políticas completas, con cambios de datos, entrenamiento y permisos entre etapas. No identifican por sí solos el efecto causal de cada capa.

## 07 · Qué mejoras tienen respaldo estadístico

Cada mano produce varios videos correlacionados. Para estimar incertidumbre, se remuestrearon manos enteras 5.000 veces, conservando a ambos lectores en cada toma. El gráfico expresa los aciertos ganados o perdidos respecto de la fila anterior. Las bandas simultáneas aproximadas del 95 % consideran diez cambios de aciertos y diez de cobertura.

<!--efectos-->[Datos del gráfico](datos/Trayectoria.json) · Las bandas simultáneas de aciertos excluyen cero en los pasos a 51, 52 y por un margen estrecho en 54.

**Señal más consistente.** El centro óptico de 51 y la espera de 52 aumentaron aciertos y cobertura. En 52 también se evitaron 12 falsos. La ganancia de aciertos en 54 queda apenas por encima de cero tras considerar las 20 comparaciones y coincide con un falso más. La cobertura de 55 y 56 mejoró aunque el intervalo conjunto de aciertos incluya cero.

**Beneficios pequeños o inciertos.** Entre 56 y 59 hubo ocho aciertos netos más. El aumento de tres en 59 tiene un intervalo puntual de 0 a 7 y no se repitió. Desde 50 hasta 59, los intervalos puntuales de la diferencia son aproximadamente +108 a +176 aciertos y +101 a +160 válidas. En válidas comunes, el cambio de error fue de −0,182 s, con intervalo de −0,235 a −0,128 s.

Las bandas usan el máximo de las desviaciones absolutas estandarizadas de los remuestreos. Los intervalos puntuales usan percentiles. Son análisis exploratorios posteriores a la selección de políticas. No corrigen todas las decisiones de desarrollo, la elección del simulador ni la falta de diversidad biológica real.

## 08 · Dónde se pierden las mediciones

De los 2.490 videos con cruce, 429 fueron aciertos, 192 dieron una cifra válida con error de al menos 0,50 s, tres cerraron antes del cruce y 1.866 terminaron sin cifra. Analizar el último grupo aporta más información para el próximo diseño que afinar los decimales del primero.

| Motivo de la pérdida | Tomas | Pregunta para el próximo diseño |
|---|---:|---|
| Sin mapa de tejido | 339 | ¿Se identificaron contacto y retirada? |
| Hay mapa pero falta estimación alineada de 59 | 688 | ¿Falló el registro, la duración o un filtro anterior? |
| Hay estimación alineada y se retuvo la cifra | 839 | ¿Se puede distinguir un final fiable de una coincidencia? |

Esas 688 incluyen omisiones por reglas anteriores. No equivalen a 688 videos físicamente ilegibles. En los diagnósticos originales de abstención, las etiquetas más comunes fueron registro (541), comprobación anterior (370) y sin fecha (339). Son clasificaciones alternativas de las mismas tomas.

### ¿Basta con añadir otro reloj?

En 835 de las 839 abstenciones con estimación alineada ya había ocurrido el cruce. El mejor de ocho candidatos si se usara siempre el mismo acertaba 269 veces. Permitiendo escoger retrospectivamente con conocimiento de la respuesta, alguno acertaba en **557**. Los otros 278 requieren mejores observaciones, una hipótesis distinta o más información.

La cifra 557 es un techo descriptivo para esa lista y subgrupo. No se puede sumar a los aciertos del producto. El cálculo deja fuera deliberadamente los casos sin cruce, que también engañarían al selector. El próximo modelo debe aprender simultáneamente qué reloj elegir y cuándo ninguno está suficientemente respaldado.

### ¿Comenzamos mal el conteo?

En las 621 válidas el error medio absoluto al localizar la retirada fue 0,028 s. Mantener fijo el instante final estimado y corregir solo el origen con la verdad simulada produciría 432 aciertos en lugar de 429. Esto sitúa el problema dominante en el final dentro del grupo aceptado. Nada dice sobre las retiradas que nunca logramos registrar.

## 09 · El talón de Aquiles está al final

| T90 del simulador | Cruces | Válidas | Aciertos | Cobertura | Error medio |
|---|---:|---:|---:|---:|---:|
| Menos de 3 s | 491 | 163 | 138 | 33,2 % | 0,292 s |
| 3 a menos de 5 s | 748 | 236 | 170 | 31,6 % | 0,441 s |
| 5 a menos de 8 s | 984 | 217 | 121 | 22,1 % | 0,632 s |
| 8 a 10 s | 267 | 5 | 0 | 1,9 % | 2,216 s |

Solo el 19,7 % de los cruces programados duraba menos de tres segundos. Los lentos están representados. Su evidencia posterior es más corta por diseño. Un cruce a los 9,6 s deja a lo sumo 0,4 s hasta el límite de observación. El promedio de la última fila procede de cinco cifras, una selección demasiado pequeña para caracterizar todo el grupo.

### Dos mecanismos explican los 13 cierres falsos

Diez ocurrieron en recuperaciones parciales que nunca cruzaron, entre 1.854 tomas sin cruce (0,54 %). Tres fueron anuncios prematuros en casos que luego se reanudaron, entre 2.490 cruces programados (0,12 %). Entre las 634 cifras emitidas, los 13 falsos representan el 2,05 %. Indicar el denominador evita confundir estas preguntas.

Con reflejo añadido hubo 165 válidas de 1.357 cruces y 89 aciertos. Sin ese reflejo se obtuvieron 456 de 1.133 y 340 aciertos. Con tres dedos hubo 159 válidas de 759 y con dos, 462 de 1.731. Con guante hubo más cobertura (333 de 1.241) que sin guante (288 de 1.249), aunque con mayor error medio (0,517 frente a 0,443 s). Los escenarios están mezclados. Estas diferencias no aíslan el efecto de cada factor.

La demora también cuenta. La mediana entre cruce programado y emisión pasó de 3,28 s en 50 a 3,77 s en 59. Con menos de cinco segundos adicionales, 59 logró 445 válidas y 303 aciertos, frente a 402 y 229 en 50. Ninguna de las tres nuevas cifras de 59 pertenece a ese subgrupo.

## 10 · Cómo se reconstruyó la huella

La primera imagen descubierta puede mostrar una zona parcialmente recuperada. En 59 se estima la distribución inicial que mejor explica la secuencia disponible hasta la visita. La plantilla describe contraste óptico relativo. Su centroide se calcula dentro de la malla que el rastreador logró colocar. Una huella fuera de campo puede quedar recortada.

**Medición.** Se reúnen 46 instantes, cada uno con medianas de tres cuadros cercanos. Dos mallas de 25 puntos en el pulpejo y 36 referencias de falange suman 86 muestras por instante. La primera malla produce el mapa. La segunda ayuda a comprobarlo. Ambas pueden compartir errores de cámara y de registro.

**Red.** En cada punto, 46 × 7 entradas se concatenan y pasan por capas de 36 y 18 unidades. El contexto de 46 × 38 pasa por 104 y 44. Se unen rasgos propios, la media de vecinos, el contexto y tres coordenadas geométricas. Otras capas de 48 y 22 estiman la plantilla y el déficit local. Una rama de 96 unidades combina media y máximo espacial con el contexto, y predice la trayectoria, la distribución del cruce y cuatro indicadores.

**Aprendizaje.** Tres redes se entrenan con dos de los bancos 55, 56 y 57 y cada una deja uno fuera. Las 12.083 visitas de desarrollo representan 1.716 manos según los registros de entrenamiento. Se combinan las predicciones de las tres redes para los bancos nuevos. Los dos bosques de 216 árboles separan corrección temporal y permiso de lectura. El reposo participa solo en las comprobaciones.

**Proyección.** Si F es el vector de 25 intensidades iniciales y D(t) el mapa pendiente, la fracción proyectada es h(t) = Σ FᵢDᵢ(t) / Σ Fᵢ², con un mínimo numérico en el denominador. También se comparan el centro, el borde y el residuo que queda fuera de esa dirección.

> Si la zona residual se mueve, h puede disminuir aunque aún quede tejido pálido. El modelo limita el déficit local estimado a la plantilla inicial. Una recuperación que rebasa el color basal o se desplaza fuera de la plantilla requiere otra representación.

## 11 · ¿El mapa sigue lo que se presionó?

Desplazamos la compresión simulada dentro de la misma mano manteniendo fijo al operador. En cada mano hay izquierda, centro, derecha y control sin huella, con y sin luz móvil. De 384 videos se reconstruyeron 273, incluidos 205 con huella y 68 sin ella. En 40 faltó el registro y en 71 no se obtuvo la ventana de muestras requerida.

<!--mapas-->[Datos de los mapas de ejemplo](datos/Ejemplo.json) · Las tres imágenes se muestran en el tratado en PDF y en el visor interactivo.

| Dirección izquierda–derecha | Primeros instantes | Red de 59 |
|---|---:|---:|
| Luz estable | 30 / 32 | 32 / 32 |
| Luz móvil | 22 / 29 | 28 / 29 |
| Total de pares utilizables | 52 / 61 | 60 / 61 |

De 96 pares previstos, 35 carecían de una o ambas mediciones. Los 60 aciertos representan un 98,4 % entre pares evaluables y un 62,5 % de todos los pares previstos. El error del centroide respecto de la plantilla conocida dentro de la misma malla cayó de 1,62 a 0,87 píxeles en coordenadas de 90 × 160. La distancia de variación total pasó de 0,178 a 0,096. Se compara con un mapa temprano sencillo, sin atribuir ese resultado al lector completo 58B.

La persistencia tuvo un error medio absoluto de **6,0 puntos porcentuales**, de 5,0 con luz estable y de 7,0 con luz móvil. Al final fueron 4,2 puntos en conjunto. En los controles sin huella la intensidad media estimada fue 0,063 en escala 0–1. El color residual espurio y las pérdidas de seguimiento impiden afirmar que siempre acertamos el blanco.

## 12 · Qué aceptamos y qué descartamos en 59

La decisión se fijó antes de puntuar el examen. Se exigieron más aciertos, mayor cobertura y menor error medio para adoptar el cambio conjunto, sin crear un solo falso nuevo. La corrección del reloj también debía mejorar las válidas comunes. La ampliación sola podía conservar todos los tiempos anteriores.

| Examen de 3.200 videos | Válidas | Aciertos | Error medio | Falsos |
|---|---:|---:|---:|---:|
| Referencia 58B | 449 | 303 | 0,511 s | 11 |
| Solo corregir el tiempo | 449 | 299 | 0,509 s | 11 |
| Solo ampliar, opción elegida | 452 | 306 | 0,509 s | 11 |
| Corregir y ampliar | 452 | 302 | 0,507 s | 11 |

En la réplica de 1.144 videos, con 672 cruces, ambos lectores tuvieron 169 válidas, 123 aciertos, dos falsos y 0,413 s de error medio. No se reprodujo la ganancia. La versión ampliada mantiene todos los tiempos anteriores. El error medio combinado apenas cambia, de 0,484 a 0,483 s, porque se incorporan tres casos fáciles para el nuevo criterio.

### Qué ocurrió en las tres incorporaciones

| Escena | T90 simulado | Estimación | Error absoluto |
|---|---:|---:|---:|
| Dos dedos, reflejo | 2,342 s | 1,956 s | 0,386 s |
| Tres dedos, sin reflejo añadido | 3,026 s | 2,898 s | 0,128 s |
| Tres dedos, onda y reflejo | 2,317 s | 2,352 s | 0,035 s |

Las tres se emitieron cerca de 9,8 s desde la retirada estimada, sin guante. Esta rama requiere una estimación inferior a 5 s, acuerdo de las mallas y poco residuo central y periférico. Por construcción no rescata los tiempos largos. Las tres lecturas nuevas están en los ejemplos del paquete.

Se repitieron 634 emisiones y 362 pasos de espera del lector elegido usando recortes físicos. Pasaron las comprobaciones. Esto descarta la necesidad de cuadros posteriores para reproducir esas decisiones en el banco. No garantiza que el tiempo informado sea correcto.

## 13 · Ordenar dos señales y medir su magnitud

Fable 5.2 objetó que promediar los primeros cuadros mezcla la huella con su propio ruido. Si el primer vector es F + ε, proyectarlo sobre sí mismo incluye la energía del ruido. En un cuadro posterior con ruido independiente, esa contribución deja de estar presente en promedio. Incluso una señal estable puede parecer menor.

### Prueba por escalones

En 213 manos históricas remuestreamos la cola de casos recuperados. Implantamos en los canales RGB de la primera malla el patrón de otra mano y una firma cromática común. Mantuvimos la señal y luego dejamos el 0, 5, 15 o 100 % de su amplitud. Cada pareja comparte el mismo fondo y ruido. Se comprobaron la pendiente y el intercepto del cociente tardío sobre temprano, además del orden entre 5 y 15 %.

| Contraste | Orden correcto con 59 | Pendiente | Intercepto | Pasa las tres metas |
|---|---:|---:|---:|---|
| Bajo | 100 % | 1,50 | +0,050 | No |
| Medio | 98,6 % | 0,97 | +0,008 | Sí |
| Alto | 100 % | 0,86 | −0,008 | No |

Las metas exploratorias eran 95 % de orden correcto, pendiente entre 0,9 y 1,1 e intercepto absoluto hasta 0,02. La plantilla de 58 no pasó ningún nivel. La pendiente es sensible a cocientes con denominadores pequeños. Se ensayó una forma fija que cambia de amplitud. Una onda local, una deformación o una pausa no quedan validadas por este control.

### El principio oculto

A sugerencia de Gemini, desplazamos la primera muestra 0,6 s en 512 visitas históricas y remuestreamos el resto. El tiempo de la red aislada cambió 0,636 s en promedio absoluto y el sesgo firmado fue +0,316 s. Es una prueba del reloj experimental, distinta del error de localizar la retirada en las cifras aceptadas.

> El éxito al ordenar dos residuos puede coexistir con una escala equivocada. Para afirmar «queda un 10 %» necesitamos evidencia de escala y de procedencia del cambio.

## 14 · Qué puede enseñarnos la literatura clínica

La pregunta de la revisión fue qué observable, sitio, referencia y final emplean otros métodos, y qué componentes se pueden transferir al pulpejo. La búsqueda dirigida en SciSpace se complementó con artículos completos, suplementos, GitHub y búsquedas abiertas. No es una revisión sistemática ni un metaanálisis.

### Reproducibilidad y exactitud

Brosse y colaboradores [P1](https://scispace.com/papers/yesrecan-software-based-capillary-refill-time-measurement-8729uhlcda4w?utm_source=chatgpt&utm_medium=tool) estudiaron YesReCan en 126 videos estandarizados de 34 pacientes críticos. El coeficiente de correlación intraclase entre observadores fue 0,992 con el sistema semiautomático y 0,603 con evaluación clínica. La repetibilidad es prometedora. Dos lectores pueden concordar en un tiempo sesgado. Estas cifras no permiten comparar su error en segundos con el de nuestro simulador.

Meyer y colaboradores [P8](https://scispace.com/papers/can-we-trust-naked-eye-assessments-of-the-capillary-refill-2nyrzy9wz9qb?utm_source=chatgpt&utm_medium=tool) presentaron videos de 15 pacientes pediátricos a 62 observadores y encontraron poca concordancia con la referencia óptica y entre observadores. Fleming y colaboradores [P9](https://scispace.com/papers/validity-and-reliability-of-measurement-of-capillary-refill-59c0dq3ojx?utm_source=chatgpt&utm_medium=tool) revisaron 21 estudios pediátricos y documentaron la importancia del sitio, temperatura y procedimiento. Hay antecedentes de desacuerdo también en adultos sanos [P10](https://scispace.com/papers/lack-of-agreement-between-different-observers-and-methods-in-1hgp79dmks?utm_source=chatgpt&utm_medium=tool). En las fuentes consultadas no encontré un porcentaje universal al que las personas detengan el cronómetro.

### El lugar y la definición del final

En la espectroscopia de reflexión de Toll John y colaboradores [P7](https://scispace.com/papers/reflectance-spectroscopy-to-shed-new-light-on-the-capillary-1oav8sdwcu?utm_source=chatgpt&utm_medium=tool) varió la respuesta según el sitio y la temperatura. Pantojo de Souza y colaboradores [P4](https://scispace.com/papers/skin-color-independent-robust-assessment-of-capillary-refill-16hg6zwrs0?utm_source=chatgpt&utm_medium=tool) emplearon 22 voluntarios, antebrazo, presión controlada, luz polarizada y regresión del canal verde. Su constante de tiempo solo se convierte a T90 multiplicando por ln(10) si se sostiene el modelo monoexponencial con el mismo origen y amplitud.

Goette y colaboradores [P6](https://link.springer.com/article/10.1186/s40635-026-01001-4) describen en el artículo el pulpejo, canal rojo, ajuste exponencial y T95, con exclusión de registros desalineados. El suplemento 1 [P15](https://static-content.springer.com/esm/art%3A10.1186%2Fs40635-026-01001-4/MediaObjects/40635_2026_1001_MOESM1_ESM.docx) menciona lecho ungueal, posibilidad de corrección manual, retirada por pendiente y meseta con variación inferior al 1 %. Ofrece el programa por contacto con los autores. Esta diferencia de descripción impide asumir que el método publicado y el nuestro observan exactamente la misma región.

## 15 · Qué extraer de otros proyectos

**Qué sucede durante la presión.** Nagasawa y colaboradores [P2](https://scispace.com/papers/quantitative-capillary-refill-time-with-image-based-finger-3sgztv507j?utm_source=chatgpt&utm_medium=tool) estiman fuerza mediante el cambio de color en la uña del dedo que comprime el antebrazo. Miyazawa y colaboradores [P3](https://scispace.com/papers/smartphone-based-quantitative-measurement-of-capillary-57werrnasc8g?utm_source=chatgpt&utm_medium=tool) estudian pendientes del verde y oscilaciones de pulso para evaluar la compresión. Para Capilar, la uña del operador podría aportar una pista de descarga cuando sea visible. En presencia de guante o ausencia de uña hace falta una ruta equivalente. No se usaría como tejido objetivo ni como requisito universal.

**Qué tarea se entrenó.** Hunter y colaboradores [P5](https://scispace.com/papers/supervised-machine-learning-applied-to-automate-flash-and-37s4vsmjhz?utm_source=chatgpt&utm_medium=tool) emplearon señales de pulsioximetría y modelos supervisados, incluidos XGBoost, regresión logística y máquinas de vectores de soporte. Aprender categorías según el juicio de un observador es una tarea distinta de estimar un tiempo continuo a partir de una cámara.

### Auditoría de código público

| Proyecto | Lo que implementa o declara | Transferencia propuesta |
|---|---|---|
| Capillary-Refill-Time [G1](https://github.com/YannS-source/Capillary-Refill-Time/blob/main/crt_pipeline.py#L57-L175) | YOLO para uña, a* de Lab, suavizado de 0,30 s e inicio al 5 %. La constante ejecutada de fin es 0,92. | Segmentar operador y paciente por separado. Comprobar desacuerdo entre inicio por color y movimiento. |
| pyCRT [G2](https://github.com/Photobiomedical-Instrumentation-Group/pyCRT/blob/main/src/pyCRT/curveFitting.py#L200-L365) | Ajuste exponencial y polinómico, divergencia para elegir intervalo y cálculo de incertidumbre relativa. | Comparar ajustes sobre ventanas crecientes, registrar inestabilidad de la asíntota. |
| CAPIRA [G11](https://github.com/sellebeww/CAPIRA/blob/main/README.md#L1-L60) | Su documentación describe selección manual de región, marcado ciego de cuadros y exportación. | Ofrecer auditoría de la posición y registrar desacuerdos humanos antes de ver la predicción. |

En [G1](https://github.com/YannS-source/Capillary-Refill-Time/blob/main/crt_pipeline.py#L57-L175) los comentarios aluden tanto a 85 como a 95 %. Revisé el valor usado en la operación, 92 %. No hay motivo para trasladarlo como corte clínico. El sistema de Capilar mantiene el 90 %.

No identifiqué en esta búsqueda una colección pública ya verificada que reúna video original de pulpejo, presión con el dedo del operador, guantes, varios dedos y una referencia independiente sincronizada del final. Los repositorios de capilaroscopia ungueal o de pulso facial pueden apoyar tareas auxiliares. No proporcionan por sí mismos las etiquetas que faltan.

## 16 · Qué capas usan las redes de video

Los valores son configuraciones o argumentos por defecto de archivos de código concretos. No constituyen parámetros óptimos para Capilar. Los trabajos de fotopletismografía remota (rPPG) buscan cambios periódicos pequeños. El relleno es un transitorio que puede ocurrir una sola vez.

| Implementación | Capas e interacción verificadas | Qué ensayaría en Capilar |
|---|---|---|
| PhysNet [G3](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/PhysNet.py#L10-L110) | Convolución 3D inicial de 1 × 5 × 5 con 16 canales. Bloques de 3 × 3 × 3 con 32 y 64. | Ver el cambio de textura antes de reducir cada parche a su mediana. |
| TS-CAN [G4](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/TS_CAN.py#L27-L150) | Dos ramas con desplazamiento temporal y señales de apariencia. Máscaras espaciales de atención. Filtros de 32 y 64. | La rama visual regula qué puntos puede usar la rama de color. |
| EfficientPhys [G5](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/EfficientPhys.py#L22-L132) | Diferencia temporal, desplazamiento por tercios de canales y máscaras aprendidas. | Detector ligero de oclusión y movimiento. Conservar una vía del nivel absoluto. |
| PhysFormer [G6](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/PhysFormer.py#L54-L112) | Atención entre posiciones con convoluciones de diferencia temporal para consultas y claves. | Consultar el mismo tejido a diferentes tiempos y otras zonas a la misma hora. |
| PhysMamba [G7](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/PhysMamba.py#L25-L86) | Rutas rápida y lenta de 32 y 64 canales, suma lateral y modelo de estado con dimensión 16, filtro 4 y expansión 2. | Separar el destape rápido del retorno lento mediante estados de memoria. |
| POS [G8](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/unsupervised_methods/methods/POS_WANG.py#L26-L49) | Proyecta RGB en dos señales cromáticas. La versión revisada filtra entre 0,75 y 3 Hz. | Usar el pulso como pista auxiliar. Aplicar ese filtro al retorno eliminaría parte del cambio lento. |

Zou [P11](https://scispace.com/papers/remote-physiological-signal-recovery-with-efficient-spatio-5eoahohwh71j?utm_source=chatgpt&utm_medium=tool) y Hu [P12](https://scispace.com/papers/eta-rppgnet-effective-time-domain-attention-network-for-22t7ov9xjk?utm_source=chatgpt&utm_medium=tool) estudian diferencias espaciotemporales y atención temporal para rPPG. El preprint de Wang [P13](https://scispace.com/papers/a-plug-and-play-temporal-normalization-module-for-robust-2cx6ceyyponc?utm_source=chatgpt&utm_medium=tool) analiza normalización temporal. La transferencia exige un control que preserve señales constantes y lentas. Una red podría mejorar la estimación de pulso y destruir precisamente la componente que necesitamos para T90.

## 17 · Qué relaciones faltan en el modelo

Capilar ya ha usado convoluciones temporales dilatadas en las rondas 36, 40, 51, 53 y 54, además de mensajes entre tiempos vecinos en 57 y 58. El diagnóstico de que «falta una red temporal» sería impreciso. Lo que queda por resolver es cómo asociar la fiabilidad de cada punto a la dinámica que se le atribuye.

### Un punto puede ser visible y haber cambiado de dueño

CoTracker3 [G9](https://github.com/facebookresearch/co-tracker/blob/main/cotracker/models/core/cotracker/cotracker3_online.py#L43-L83) intercambia información entre trayectorias. Su variante en línea permite ventanas de ocho, cuatro niveles de correlación, radio tres y 64 trayectorias virtuales. Produce posición, visibilidad y confianza. TAPIR [G10](https://github.com/google-deepmind/tapnet/blob/main/tapnet/models/tapir_model.py#L423-L475) estima posición, oclusión y error esperado a partir de correspondencias. Una predicción de posición oculta debe llevar una marca de inferencia. No se puede convertir en una observación de color.

En 59 existe seguimiento, pero los puntos de la malla comparten el desplazamiento. La deformación al liberar presión puede cambiar sus distancias relativas. Probaría una malla material con movimiento local, comprobación ida y vuelta, incertidumbre por zona y una penalización suave si dos puntos vecinos se separan de manera implausible.

### La luz puede ocupar el lugar de la señal

El modelo dicromático estudiado por Fu [P14](https://openaccess.thecvf.com/content/ICCV2025/papers/Fu_Neural_Solver_of_Dichromatic_Reflection_Model_for_Specular_Highlight_Removal_ICCV_2025_paper.pdf) organiza la separación en detección de brillo, estimación de componentes y refinamiento. Está pensado para imagen fija. En Capilar ensayaría una salida de difusión, otra especular y una tercera de incertidumbre, obligadas a reconstruir la imagen original. Dos descomposiciones pueden reproducir el mismo RGB. Hace falta contrastarlas cuando se interviene solo la luz.

En 55, invertir el reflejo cambió la dirección aparente en 34 de 36 manos. En 59 una regresión robusta en la falange y la segunda malla aportan evidencia complementaria, pero no garantizan que pulpejo y falange compartan la misma iluminación. Conservaría la dirección del gradiente y su movimiento relativo al tejido, además de su intensidad.

> Mi sexta capacidad propuesta es comprobar la respuesta ante una intervención. Si solo cambia la posición de la luz, el tiempo debería mantenerse. Si solo cambia el retorno, el tiempo debe cambiar. Pasar una sola mitad de esta prueba también lo consigue un predictor constante.

## 18 · Un ensayo nuevo de cinco arquitecturas

Para aislar el efecto del diseño entrené diez redes pequeñas. Cada variante tuvo dos inicializaciones y 14 épocas. Se promediaron sus predicciones. Entrené en 8.674 visitas históricas de 55 y 56 y evalué por separado 3.409 de 57 y 3.678 de 58. Ninguna mano se comparte entre esos bancos. Estos ensayos son exploratorios y no modifican las decisiones de 59.

Las entradas comunes son magnitudes actuales del pulpejo, movimiento, segunda malla, referencias de falange, tiempo y máscara. El perceptrón concatena las 46 posiciones. La red temporal usa 32 canales, núcleos de tres y dilataciones 1, 2, 4, 8 y 16. La variante de luz aprende una escala y un desplazamiento desde cuatro señales de falange. La última entrena ocultando al azar hasta 0,8 s iniciales.

| Variante | Parámetros | Brier 57 / 58 | Error 57 / 58 | Cambio al ocultar en 58 |
|---|---:|---:|---:|---:|
| Tiempo y máscara | 3.348 | 0,232 / 0,230 | 1,668 / 1,674 s | 0,040 s |
| Perceptrón plano | 17.700 | 0,211 / 0,214 | 1,511 / 1,471 s | 0,393 s |
| Temporal | 16.386 | 0,189 / 0,194 | 1,471 / 1,431 s | 0,441 s |
| Temporal con luz | 16.706 | 0,202 / 0,203 | 1,494 / 1,438 s | 0,309 s |
| Luz y oclusión | 16.706 | 0,210 / 0,209 | 1,508 / 1,473 s | 0,110 s |

Brier es el error cuadrático medio de la probabilidad de que ya haya ocurrido el cruce. Menos es mejor. El error temporal se calcula en las 1.877 y 2.107 visitas con cruce ocurrido, sin filtrar por confianza. No es comparable al error selectivo de 0,483 s. Ocultar significa enmascarar los primeros 0,60 s sin mover el eje de tiempo. Es distinto del remuestreo de la página 13.

La convolución mejoró la predicción de cruce y algo el tiempo medio. Añadir ocultaciones redujo el desplazamiento en 58 un 75 % frente a la temporal, pero empeoró el error en entradas completas. Tras ocultar, la variante de luz sin entrenamiento de oclusión obtuvo 1,462 s frente a 1,469 de la entrenada. Ser estable no garantiza estar en lo cierto.

## 19 · Qué conclusiones resisten la crítica

**Hipótesis de Gemini.** La red nueva concatena los instantes, lo que puede hacerla dependiente de posiciones temporales fijas. A propuesta de Gemini se usó información de luz fuera del área comprimida y se probó la sensibilidad al inicio oculto. La idea de que bastaba cambiar las capas temporales perdió fuerza en la segunda revisión. Una red causal ganó 0,040 s de error medio frente al perceptrón en el banco 58, pero acusó más la oclusión.

La arquitectura sigue siendo una hipótesis plausible. El ensayo reducido usa estadísticas agregadas, dos inicializaciones y visitas heredadas. Tampoco separó el efecto de entrenar con oclusiones sin el módulo de luz. Para distinguir esos efectos falta completar ese cruce factorial y probarlo en otra cámara.

**Objeción de Fable.** La primera plantilla visible puede incluir el principio de la propia recuperación y ruido compartido. Su prueba de escalón puso en evidencia el problema de escala. Una huella que cambia de forma es todavía más difícil. En otra prueba conviene mover solo el residuo lateral sin disminuir su masa, y comprobar si la proyección interpreta indebidamente una recuperación.

**Mi decisión sobre la referencia.** Conservo el reposo como comprobación. Si el color final tras la liberación no coincide con el inicial por cambios de postura, luz o respuesta de la piel, imponer su igualdad puede fabricar un cierre. Antes de adoptar un modelo que lo use como ancla compararía en paralelo reposo libre, restringido y usado solo para detectar incompatibilidad.

### Qué significa no aumentar los falsos

Mantengo la regla de ningún falso nuevo por video dentro de cada evaluación cerrada frente al comparador. También informaría la probabilidad de falso por tipo de escena, el tiempo de adelanto, la gravedad del error temporal y los falsos que se intercambian entre versiones. Optimizar contra una lista fija de fallos una y otra vez acaba sobreajustando la selección.

Las 4.344 tomas son nuevas para esta ronda, pero comparten familias de generadores. La primera serie influyó en la elección de la rama. La réplica no aportó nuevos aciertos. La incertidumbre estadística dentro de la simulación no mide el salto a personas.

## 20 · Un mapa causal para la siguiente versión

El problema inverso puede expresarse de manera esquemática. El valor de cada canal resulta de la luz incidente multiplicada por la respuesta difusa del tejido, más la reflexión superficial, todo transformado por la cámara. La región visible depende además del contacto y el movimiento. Con tres canales se pueden explicar los mismos valores modificando varias de esas causas.

| Familia | Variables que faltan o son insuficientes | Qué las distinguiría |
|---|---|---|
| Mecánica | Fuerza real, velocidad de descarga, área de contacto y deformación local. | Sincronizar una referencia de fuerza con video en un subconjunto y comparar con el movimiento. |
| Tejido | Espesor, presión local, temperatura, pigmentación, pulsación y retorno por encima del reposo. | Repetir tomas autorizadas, registrar condiciones y conservar el signo de la respuesta. |
| Radiometría | Intensidad y espectro de luz, normal local, reflejo saturado, sombreado y distinta iluminación de falange. | Pares de ángulo y polarización con referencia neutra externa. |
| Cámara | Exposición y balance por cuadro, HDR, reducción temporal de ruido, movimiento, tonos locales y compresión. | Conservar marcas temporales y metadatos. Comparar el original y su copia comprimida. |
| Selección | Motivo del rechazo, hora de visita, observador y cambios de prevalencia. | Entrenar un control que solo vea esos metadatos y probar fuera de cámara y de operador. |

Algunos de estos factores ya se simulan en forma simplificada. Lo pendiente es medir sus interacciones y verificar que los rangos reproduzcan datos reales. No obligaría al usuario a conocer la fuerza aplicada para usar la aplicación. Medirla en un ensayo sirve para averiguar qué desfase introduce.

> El operador, el dedo vecino y la falange pueden servir de controles distintos. El dedo vecino puede compartir luz pero tener otra perfusión. La falange comparte dedo pero otra orientación. El operador comparte la escena y puede cambiar de color durante la maniobra. Ninguno es una referencia perfecta.

## 21 · Qué construiría a continuación

Haría competir cuatro ampliaciones pequeñas contra 59 congelado. Sus tamaños son decisiones de diseño para un ensayo, no capacidades ya demostradas.

**A. Identidad local.** Conservar los 25 puntos para comparar con 59. Añadir desplazamiento individual, probabilidad de oclusión y discrepancia ida y vuelta. Crear conexiones dirigidas entre vecinos con distancia, orientación y deriva local. El operador puede ayudar a localizar la descarga, pero sus píxeles quedan excluidos de la señal de recuperación.

**B. Dos vías de color.** Una mantiene nivel absoluto y otra diferencias. La referencia de falange modifica escala y sesgo de la vía dinámica solo cuando ambas zonas comparten evidencia de luz. Comparar con una regresión robusta sencilla. Si al eliminar brillo también desaparece un escalón cromático implantado, se descarta esa corrección.

**C. Tiempo con alternativas.** Mantener un estado rápido para destape y reflejo y uno lento para tejido. Probar primero convoluciones causales de 32 canales y, después, un modelo de estado si aporta algo. Permitir que compitan recuperación continua, pausa, reanudación, estabilización parcial y pérdida de observabilidad. Un final de video sin cruce conocido queda censurado. Un control de ausencia confirmada es otra clase.

**D. Selector y abstención.** Entrenar con predicciones fuera de pliegue una distribución de error por reloj y una salida para ninguno. Para emitir, exigir tanto evidencia de que el cruce ya ocurrió como precisión temporal prevista. Comparar con el mejor reloj fijo y con un modelo que solo conoce los tiempos. Calibrar por mano y medir el coste de esperar.

### Qué refutaría esta estrategia

Si el registro revisado manualmente y una segunda referencia óptica corrigen los errores que una red grande no corrige, conviene priorizar la captura. Si no los corrigen y hay información en la curva, probar otra dinámica. Si diferentes explicaciones siguen siendo compatibles, la respuesta responsable es un intervalo, una abstención o un límite justificado por la evidencia. El T90 se conserva como objetivo primario.

## 22 · El ensayo que decidiría el futuro

El siguiente estudio debería distinguir qué se puede observar en una toma corriente y qué aporta información adicional. Propondría un piloto de factibilidad con autorizaciones, consentimiento y revisión ética según corresponda. No se realizaron nuevas maniobras en personas para este informe.

**Registro.** Guardar el original del teléfono y su copia recomprimida. Documentar cámara, iluminación, guantes, número de dedos y posición. Mantener 1–2 s de pulpejo descubierto al inicio y registrar diez segundos tras comenzar la retirada cuando sea posible. El algoritmo no accede a cuadros posteriores a su plazo. Una referencia externa puede observar más para estudiar un final incierto sin dar esa ventaja al lector.

**Comparación simultánea.** En una parte de las tomas registrar luz polarizada o fotometría calibrada y una marca independiente de descarga. Verificar correspondencia de zona y tiempo entre sensores. Anotar inicio de movimiento, fin de contacto, primera visibilidad y recuperación por separado. El canal externo también tiene error y debe informar su repetibilidad.

**Controles.** Primera comparación entre original y recomprimido. Segunda entre seguimiento automático y puntos revisados sin mostrar el resultado. Tercera entre luz compartida y luz que afecta solo a la falange. Cuarta entre el mismo video completo y con inicio oculto. Añadir controles de destello sin compresión y pares de gestos con guante. Las condiciones ópticas se pueden estudiar primero en un modelo físico de prueba.

**Humanos.** Comparar varias personas en orden aleatorio, con conteo mental y cronómetro visible por separado. Permitir abstenerse. Repetir una fracción de videos enmascarados. Para descubrir en qué porcentaje se detiene cada persona hay que registrar el instante de su decisión. Una respuesta de solo segundos combina error de inicio, percepción final y ritmo del conteo.

**Separación.** Reservar participantes, operadores y modelos de teléfono completos. Fijar el número de manos después de estimar la variación entre personas en el piloto. No tratar cientos de cuadros como cientos de sujetos. No inducir patología para completar estratos. Los tiempos muy largos requieren material autorizado, una observación apropiada o simulación claramente separada.

## 23 · Qué nos haría cambiar de opinión

Una buena teoría de la medición indica qué resultado la obligaría a cambiar. El siguiente protocolo debería fijar antes de abrir el banco la población, el comparador, la tolerancia al error y el tiempo de observación. Conservaría el acierto estricto por debajo de 0,50 s como objetivo de ingeniería. No está establecido aquí como umbral de utilidad clínica.

| Si ocurre esto | Qué concluiría | Qué haría |
|---|---|---|
| El mapa mejora y el T90 queda igual. | La localización era solo parte del problema. | Medir el error de escala y la evidencia de meseta. |
| Mejoran los aceptados y cae la cobertura. | Puede haber selección de casos fáciles. | Comparar a igual cobertura y sobre las válidas comunes. |
| Gana en simulación y pierde al cambiar teléfono. | La representación depende del dominio. | Revisar cámara y señal original antes de aumentar parámetros. |
| El sistema sin color predice casi igual. | Hay información de selección o tiempo. | Permutar duraciones, cambiar la política de visita y repetir. |
| Se mantiene ante reflejos pero tampoco responde al tejido. | La invariancia se logró borrando señal. | Exigir sensibilidad al control positivo emparejado. |

Con menos de cinco segundos de observación adicional, 56 produjo 306 aciertos y 59 produjo 303 en el mismo banco. La ventaja de 59 aparece al concederle el plazo completo. Una mejora de ocho aciertos globales entre 56 y 59 no basta para preferir siempre el sistema más complejo. Falta medir energía, memoria y latencia real en el teléfono.

> **Dictamen.** Seguiría con Capilar como investigación de medición óptica. Daría prioridad al contraste entre observaciones independientes y al aprendizaje de cuándo confiar en cada zona. Si una referencia adicional no hace distinguibles los finales lentos en condiciones reales, habría que reconocer ese límite antes de prometer un T90 puntual universal.

La pregunta filosófica que queda es precisa. Ante dos historias capaces de explicar el mismo video, ¿qué observación permitiría descartar una de ellas? Esa pregunta guía mejor la próxima inversión que el número de capas por sí solo.

## Referencias bibliográficas y código

- P1 · [YesReCan software-based capillary refill time measurement improves reproducibility compared with clinician assessment in critically ill patients](https://scispace.com/papers/yesrecan-software-based-capillary-refill-time-measurement-8729uhlcda4w?utm_source=chatgpt&utm_medium=tool) · Tristan Brosse (2026)
- P2 · [Quantitative Capillary Refill Time with image-based finger force estimation](https://scispace.com/papers/quantitative-capillary-refill-time-with-image-based-finger-3sgztv507j?utm_source=chatgpt&utm_medium=tool) · Takumi Nagasawa (2024)
- P3 · [Smartphone-Based Quantitative Measurement of Capillary Refill Time](https://scispace.com/papers/smartphone-based-quantitative-measurement-of-capillary-57werrnasc8g?utm_source=chatgpt&utm_medium=tool) · Chiho Miyazawa (2026)
- P4 · [Skin‐color‐independent robust assessment of capillary refill time](https://scispace.com/papers/skin-color-independent-robust-assessment-of-capillary-refill-16hg6zwrs0?utm_source=chatgpt&utm_medium=tool) · Raquel Pantojo de Souza (2023)
- P5 · [Supervised Machine Learning Applied to Automate Flash and Prolonged Capillary Refill Detection by Pulse Oximetry.](https://scispace.com/papers/supervised-machine-learning-applied-to-automate-flash-and-37s4vsmjhz?utm_source=chatgpt&utm_medium=tool) · Ryan Brandon Hunter (2020)
- P6 · [Reproducibility and variability of visual capillary refill time assessment by intensive care physicians: comparison with near-infrared spectroscopy and automated video analysis in a cross-sectional observational study](https://link.springer.com/article/10.1186/s40635-026-01001-4) · N. A. Goette (2026)
- P7 · [Reflectance spectroscopy: to shed new light on the capillary refill test.](https://scispace.com/papers/reflectance-spectroscopy-to-shed-new-light-on-the-capillary-1oav8sdwcu?utm_source=chatgpt&utm_medium=tool) · Rani Toll John (2018)
- P8 · [Can we trust naked eye assessments of the capillary refill test in children? An experimental study](https://scispace.com/papers/can-we-trust-naked-eye-assessments-of-the-capillary-refill-2nyrzy9wz9qb?utm_source=chatgpt&utm_medium=tool) · Frida Meyer (2025)
- P9 · [Validity and reliability of measurement of capillary refill time in children: a systematic review](https://scispace.com/papers/validity-and-reliability-of-measurement-of-capillary-refill-59c0dq3ojx?utm_source=chatgpt&utm_medium=tool) · Susannah Fleming (2015)
- P10 · [Lack of agreement between different observers and methods in the measurement of capillary refill time in healthy volunteers: an observational study](https://scispace.com/papers/lack-of-agreement-between-different-observers-and-methods-in-1hgp79dmks?utm_source=chatgpt&utm_medium=tool) · Emilio Daniel Valenzuela Espinoza (2014)
- P11 · [Remote physiological signal recovery with efficient spatio-temporal modeling](https://scispace.com/papers/remote-physiological-signal-recovery-with-efficient-spatio-5eoahohwh71j?utm_source=chatgpt&utm_medium=tool) · Bochao Zou (2024)
- P12 · [ETA-rPPGNet: Effective Time-Domain Attention Network for Remote Heart Rate Measurement](https://scispace.com/papers/eta-rppgnet-effective-time-domain-attention-network-for-22t7ov9xjk?utm_source=chatgpt&utm_medium=tool) · Min Hu (2021)
- P13 · [A Plug-and-Play Temporal Normalization Module for Robust Remote Photoplethysmography](https://scispace.com/papers/a-plug-and-play-temporal-normalization-module-for-robust-2cx6ceyyponc?utm_source=chatgpt&utm_medium=tool) · Kegang Wang (2024)
- P14 · [Neural Solver of Dichromatic Reflection Model for Specular Highlight Removal](https://openaccess.thecvf.com/content/ICCV2025/papers/Fu_Neural_Solver_of_Dichromatic_Reflection_Model_for_Specular_Highlight_Removal_ICCV_2025_paper.pdf) · Gang Fu (2025)
- P15 · [Supplementary Material 1. Digital Analysis Methods and Statistical Architecture · Secciones 1.1 y 1.2 (DOCX)](https://static-content.springer.com/esm/art%3A10.1186%2Fs40635-026-01001-4/MediaObjects/40635_2026_1001_MOESM1_ESM.docx) · N. A. Goette (2026)
- G1 · [YannS-source/Capillary-Refill-Time · crt_pipeline.py](https://github.com/YannS-source/Capillary-Refill-Time/blob/main/crt_pipeline.py#L57-L175) · Archivo 5cf43f2a004475e8560fd9a663ba7564d55c49bb
- G2 · [Photobiomedical-Instrumentation-Group/pyCRT · src/pyCRT/curveFitting.py](https://github.com/Photobiomedical-Instrumentation-Group/pyCRT/blob/main/src/pyCRT/curveFitting.py#L200-L365) · Archivo 72260c8256c3c5743ca880cae829655d37173051
- G3 · [ubicomplab/rPPG-Toolbox · neural_methods/model/PhysNet.py](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/PhysNet.py#L10-L110) · Archivo 126312c9b1abe54b3c92e3d8c48a633fdb342b0f
- G4 · [ubicomplab/rPPG-Toolbox · neural_methods/model/TS_CAN.py](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/TS_CAN.py#L27-L150) · Archivo 4af6be923a3641c2201f0486c5a0b351ab5e65ec
- G5 · [ubicomplab/rPPG-Toolbox · neural_methods/model/EfficientPhys.py](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/EfficientPhys.py#L22-L132) · Archivo 781acbf599b8babfd2f9aac1f3f71095f057d852
- G6 · [ubicomplab/rPPG-Toolbox · neural_methods/model/PhysFormer.py](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/PhysFormer.py#L54-L112) · Archivo e6d96067399626cbbba749d771a0bfa3a5597785
- G7 · [ubicomplab/rPPG-Toolbox · neural_methods/model/PhysMamba.py](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/neural_methods/model/PhysMamba.py#L25-L86) · Archivo 96ce07e7f5b6ef666051badbfdd2985daec75594
- G8 · [ubicomplab/rPPG-Toolbox · unsupervised_methods/methods/POS_WANG.py](https://github.com/ubicomplab/rPPG-Toolbox/blob/main/unsupervised_methods/methods/POS_WANG.py#L26-L49) · Archivo 3a66a40d84453678a95aa1988dcfd25bd74a6e0c
- G9 · [facebookresearch/co-tracker · cotracker/models/core/cotracker/cotracker3_online.py](https://github.com/facebookresearch/co-tracker/blob/main/cotracker/models/core/cotracker/cotracker3_online.py#L43-L83) · Archivo 8748a4f7eb59b63e717914cc2d1b54af0ad891ae
- G10 · [google-deepmind/tapnet · tapnet/models/tapir_model.py](https://github.com/google-deepmind/tapnet/blob/main/tapnet/models/tapir_model.py#L423-L475) · Archivo e887cfa169aeb15fa7599cd7aeda27aeaaf6aea2
- G11 · [sellebeww/CAPIRA · README.md](https://github.com/sellebeww/CAPIRA/blob/main/README.md#L1-L60) · Archivo ca46aeabbee005bac3c66a339fee93a8893b6d2f
