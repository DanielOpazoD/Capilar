# Qué información aportan las imágenes del 287

## Diseño fijado antes del examen

La prueba repite el [cotejo de gemelos del 257](../../Ciclos252/banco/Gemelos.md), la [comparación factorial del 263](../../Ciclos258/banco/Movimiento.md), el [estudio de compresión y perturbaciones tardías del 269](../../Ciclos264/banco/Visibilidad.md) y la [clasificación por etapas del 275](../../Ciclos270/banco/Visibilidad.md). Todas las manos son nuevas. Cada pareja representa una recuperación que cruza el 90 % y un control emparejado que se detiene antes de ese punto. El contraste entre ambas películas usa información que un lector de una sola grabación no tendría.

El reloj de la comparación parte de la retirada programada. Se revisan las imágenes disponibles al T90 conocido de la recuperación y a los 0,25 s, 0,50 s y 1 s siguientes. Los plazos posteriores a diez segundos quedan censurados. En cada plazo se asigna una sola etapa por pareja.

| Etapa | Qué se ha observado hasta el plazo |
|---|---|
| `latent` | En las muestras de 30 fps el déficit de color simulado todavía no supera la tolerancia de separación de 10⁻¹¹. |
| `rgb` | El déficit ya difiere, pero los cuadros RGB de ocho bits antes de codificar permanecen idénticos. |
| `codec` | Los cuadros RGB de entrada ya difieren, pero al decodificar los MP4 originales los píxeles permanecen idénticos. |
| `unavailable` | Las imágenes difieren, pero falta un perfil, los orígenes estimados no coinciden o las ventanas de señal no llegan al plazo. |
| `features` | Los dos perfiles son comparables y sus 92 canales siguen idénticos. |
| `transient` | Los canales ya difieren sin haber alcanzado el criterio de persistencia del color. |
| `persistent` | Los canales ya difieren y se ha observado una diferencia de color persistente. |

Se considera persistente una diferencia entre las medianas de verde menos rojo en 127 puntos de tejido que supere 0,1 unidades RGB en magnitud y conserve el signo durante dos cierres consecutivos. Es un criterio descriptivo. La capa de señales usa el seguimiento retrospectivo de cada película completa.

## Qué ocurre al cambiar la luz o mover la cámara

Cada mano del reto lento y la confirmación aporta cuatro parejas con la misma trayectoria fisiológica. Las condiciones son limpia, foco móvil, movimiento de cámara y combinación de ambos. Se comprueba la igualdad exacta del déficit y del color canónico para cada desenlace entre los cuatro brazos.

[PorMano.json](PorMano.json) cuenta en cuántas de las cuatro condiciones aparece alguna diferencia de píxel o se alcanza la etapa de persistencia. Cada lista se ordena de cero a cuatro. La comparación de píxeles incluye todas las manos. Para la persistencia se excluyen del recuento las manos con cualquier condición clasificada como `unavailable` en el plazo correspondiente. Las parejas todavía idénticas en píxeles cuentan como carentes de diferencias observables. Se informa también si hubo persistencia únicamente en limpio o si se alcanzó en al menos una condición perturbada y faltó en limpio. Este último grupo no exige persistencia en las tres perturbaciones.

La variante de controles cercanos al 90 % usa el máximo de las 38 muestras canónicas entre 89 % y menos de 90 %. [Movimiento.json](Movimiento.json) separa las contribuciones del movimiento, la iluminación, el cruce y sus interacciones en las manos con ocho perfiles y origen común.

## Reproducción de la compresión

Para las parejas aún idénticas al T90, el simulador vuelve a producir ambas películas y verifica que sus huellas SHA-256 coincidan con las originales. Compara los cuadros RGB de ocho bits antes de codificar y recodifica los mismos bytes en H.264 YUV 4:2:0 con CRF 14 y 27. Las posiciones de fotogramas empiezan en cero y un índice de primera diferencia igual a la longitud de la película indica igualdad completa. La comparación se limita a esta selección de casos difíciles. Las variantes temporales se eliminan sin sustituir los MP4 del banco. Se reutiliza el nombre interno `rgb269` del protocolo histórico.

## Separación del color alrededor del T90

En cada pareja, el momento de referencia es el T90 simulado de la película que cruza. Entre las 38 ventanas, se toman las dos últimas que terminan a más tardar en el cruce, las dos primeras que comienzan en ese instante o después y las dos siguientes. A estos bloques se les llama `before`, `early` y `late`. Cada ventana dura 0,25 s. Se excluye la primera del registro porque el extractor empieza a 0,46 s y deja incompleto ese intervalo. Se aplica el desplazamiento del origen detectado respecto al programado. La ventana que contiene muestras de ambos lados del cruce se descarta. El último bloque puede terminar hasta 1,25 s después del T90. Las columnas `end` registran el cierre exacto en segundos desde el T90.

Las tres comparaciones utilizan exactamente las mismas parejas. Se documentan las pérdidas de perfil, los desacuerdos entre orígenes y la falta de ventanas completas a uno u otro lado del cruce sin prolongar la película más allá de 10 s. Una diferencia anterior al T90 puede deberse a que la trayectoria de la detención se aparta de la recuperación antes del cruce. El registro retrospectivo puede utilizar imágenes posteriores para localizar el tejido.

Se calcula rojo menos verde en cada punto y se resta la mediana espacial de la detención a la mediana de la recuperación, en unidades RGB de 0 a 255. El signo facilita leer como positivo el exceso relativo de rojo en la recuperación. La magnitud y la persistencia en valor absoluto son invariantes a esta inversión del orden de los canales frente al protocolo 257.

| Serie | Muestra |
|---|---|
| `diffuse` | 13 puntos de la referencia material simulada con iluminación fija en el centro temporal de cada ventana, ya alineada al origen detectado por `luz168.one` |
| `core` | Los 13 puntos iniciales del pulpejo, distribuidos en un centro y dos anillos |
| `tissue` | Los 127 puntos del pulpejo, incluidos los 13 iniciales |
| `shaft` | 15 puntos de referencia en la falange |
| `tissueMinusShaft` | Separación del pulpejo tras restar la diferencia en la falange |

[Color.csv](Color.csv) registra las dos observaciones por serie en cada bloque. [Color.json](Color.json) agrupa el examen y la confirmación por separado. En cada banco incluye todas las parejas, el subconjunto de 6 a menos de 8 s y las parejas de este subconjunto cuyo control alcanza de 89 % a menos del 90 % en la retícula canónica.

Para estimar la separación de cada bloque se promedian las dos ventanas de cada pareja, se toma la mediana entre parejas de la misma mano y después entre manos. El cambio entre el último bloque y el previo se obtiene restando primero dentro de cada pareja. Los cambios de signo se cuentan por pareja, sin interpretar las variantes de una mano como réplicas independientes. Los códigos −1, 0 y 1 indican respectivamente dos observaciones inferiores a −0,1, falta de separación persistente y dos observaciones superiores a 0,1. Las secuencias de tres códigos siguen el orden temporal.

La categoría `onlyObserved` corresponde a una separación persistente en el video sin persistencia en la referencia difusa en el mismo bloque. Aquí la definición de persistencia se aplica solo al bloque examinado. El estudio por etapas acumula evidencia desde el inicio y admite cualquier par de ventanas consecutivas. La referencia ideal usa muestras instantáneas, mientras que la cámara agrega fotogramas y depende del seguimiento, la compresión y el muestreo espacial. Estas diferencias impiden atribuir una discrepancia a una causa única o contarla como un falso positivo del lector.

## Resultados de separación de color

En el examen hubo 637 parejas con los tres bloques disponibles de 230 manos. Se perdieron tres por falta de perfil y 32 porque no quedaban cuatro ventanas completas después del T90. En la confirmación hubo 191 parejas comparables de 48 manos y una sin perfil.

La tabla se concentra en los cruces de 6 a menos de 8 s cuyo control alcanza de 89 % a menos de 90 %. En el examen se pudieron comparar 132 de 133 parejas de 41 manos y en la confirmación las 48 parejas de 12 manos. Las diferencias son medianas entre manos en unidades RGB. Se muestran las dos ventanas previas, las dos primeras completamente posteriores y las dos siguientes.

| Banco y serie | Antes | Después, primeras dos | Después, siguientes dos |
|---|---:|---:|---:|
| Examen, referencia difusa | 0,000 | 0,429 | 0,826 |
| Examen, pulpejo | 0,000 | 0,375 | 0,797 |
| Examen, pulpejo menos falange | 0,000 | 0,453 | 0,734 |
| Confirmación, referencia difusa | 0,002 | 0,376 | 0,642 |
| Confirmación, pulpejo | 0,000 | 0,406 | 0,539 |
| Confirmación, pulpejo menos falange | 0,000 | 0,375 | 0,656 |

La separación del pulpejo aumentó del primer al último bloque en 34 de las 41 manos del examen y nueve de las 12 de confirmación. Las medianas del incremento emparejado fueron 0,750 y 0,539 unidades RGB. Todas las manos de ambos grupos aumentaron en la referencia difusa.

En cada bloque se puede preguntar en cuántas parejas tanto la referencia difusa como el pulpejo muestran diferencias persistentes del mismo signo. El pulpejo completo pasó de 6 a 71 y luego a 91 coincidencias de 132. En la confirmación pasó de cero a 25 y luego a 30 de 48. En el último bloque el signo fue opuesto a la referencia en nueve y tres parejas, respectivamente. Restar siempre la falange redujo las coincidencias finales a 79 y 28 y elevó los signos opuestos a diez y cinco. Los 13 puntos originales por sí solos tuvieron 83 y 30 coincidencias finales.

Una hipótesis para evaluar en datos de desarrollo es esperar evidencia de color posterior al posible cruce y conservar como marca temporal el cruce original. Conviene contrastar la sustracción fija de la falange con una corrección que dependa de la estabilidad de la referencia. Para medir el valor de esa estrategia con un solo video hace falta una nueva prueba prospectiva que no conozca de antemano el instante de cruce ni disponga de su control emparejado.

## Resultados por etapa

Las listas [Gemelos287.csv](Gemelos287.csv) y [GemelosConfirmacion.csv](GemelosConfirmacion.csv) identifican 672 parejas del examen y 192 de confirmación. [Etapas.csv](Etapas.csv) y [Etapas.json](Etapas.json) detallan los resultados. Las tres primeras columnas suman las parejas con idénticos píxeles en los fotogramas decodificados hasta el plazo.

| Grupo y plazo | Curva igual | RGB igual | Codificación | Sin comparación | Canales iguales | Sin persistencia | Persistente | Fuera de 10 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Examen, T90 | 15 | 0 | 32 | 3 | 94 | 204 | 324 | 0 |
| Examen, +0,25 s | 0 | 0 | 8 | 3 | 5 | 264 | 392 | 0 |
| Examen, +0,5 s | 0 | 0 | 4 | 10 | 2 | 156 | 500 | 0 |
| Examen, +1 s | 0 | 0 | 3 | 10 | 1 | 52 | 581 | 25 |
| Confirmación, T90 | 0 | 0 | 12 | 1 | 12 | 58 | 109 | 0 |
| Confirmación, +0,25 s | 0 | 0 | 7 | 1 | 1 | 57 | 126 | 0 |
| Confirmación, +0,5 s | 0 | 0 | 4 | 1 | 1 | 34 | 152 | 0 |
| Confirmación, +1 s | 0 | 0 | 2 | 1 | 0 | 16 | 173 | 0 |

Según [Divergencias.json](Divergencias.json), aún había 47 parejas indistinguibles al T90 de 31 manos del examen y 12 de siete manos de confirmación. Todas acaban diferenciándose. Los cuadros RGB previos a la codificación ya diferían al T90 en 32 de las 47 parejas y en las 12 confirmatorias. [Compresion.csv](Compresion.csv) y [Compresion.json](Compresion.json) registran la recodificación. Con CRF 14 se pudo distinguir al menos un píxel al T90 en 23 parejas del examen y 11 de confirmación. Con CRF 27 se distinguieron seis y una, respectivamente.

## Las cuatro condiciones de una misma mano

En las manos del reto lento con control entre 89 % y menos de 90 %, [PorMano.json](PorMano.json) registra persistencia en los cuatro brazos al T90 en una de 28 manos del examen con perfiles y ninguna de 12 en confirmación. A +0,5 s fueron tres y tres, y a +1 s fueron 14 y cinco. A +0,5 s hubo persistencia en al menos una condición perturbada y ninguna en limpio en 15 de 28 manos del examen y tres de 12 en confirmación.

En el mismo subconjunto a +0,5 s, [Movimiento.json](Movimiento.json) atribuye al cruce aislado el 5,3 % de la variación de la señal del pulpejo en el examen y el 9,8 % en confirmación. La luz aislada explicó 41,1 % y 53,2 %. El movimiento y sus interacciones explicaron 51,0 % y 35,6 %. El resto incluye la interacción del cruce con la luz.

En el [ensayo de artefactos](Artefactos.json) de 84 manos con al menos dos ventanas activas, la perturbación cromática aplicada a una detención imitó el signo de la separación entre cruce y detención limpios en 63 manos e igualó o superó su magnitud en 48. El brillo móvil lo hizo en 22 y 13, respectivamente. En el grupo de deriva, al aplicar la perturbación cromática a una detención, hubo coincidencia de signo en 34 de 45 manos y de signo y magnitud en 25.

Este estudio describe la visibilidad del fenómeno en películas sintéticas emparejadas. La separación observada no demuestra utilidad clínica ni permite estimar la tasa de falsos positivos de un lector.
