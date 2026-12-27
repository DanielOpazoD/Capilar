# Qué información aportan las imágenes del 281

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

## Resultados por etapa

Las listas [Gemelos281.csv](Gemelos281.csv) y [GemelosConfirmacion.csv](GemelosConfirmacion.csv) detallan las 672 parejas del examen y las 192 de confirmación. Los datos por pareja figuran en [Etapas.csv](Etapas.csv) y sus recuentos en [Etapas.json](Etapas.json). Cada fila de la tabla conserva el denominador original. La suma de las tres primeras columnas cuenta cuántas parejas mantienen exactamente los mismos píxeles al decodificar los videos.

| Grupo y plazo | Curva igual | RGB igual | Codificación | Sin comparación | Canales iguales | Sin persistencia | Persistente | Fuera de 10 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Examen, T90 | 15 | 0 | 31 | 6 | 68 | 242 | 310 | 0 |
| Examen, +0,25 s | 0 | 0 | 4 | 6 | 6 | 263 | 393 | 0 |
| Examen, +0,5 s | 0 | 0 | 3 | 8 | 0 | 168 | 493 | 0 |
| Examen, +1 s | 0 | 0 | 2 | 10 | 0 | 44 | 591 | 25 |
| Confirmación, T90 | 0 | 0 | 10 | 1 | 21 | 60 | 100 | 0 |
| Confirmación, +0,25 s | 0 | 0 | 3 | 1 | 5 | 58 | 125 | 0 |
| Confirmación, +0,5 s | 0 | 0 | 1 | 1 | 2 | 44 | 144 | 0 |
| Confirmación, +1 s | 0 | 0 | 1 | 1 | 0 | 19 | 171 | 0 |

El [resumen de divergencias](Divergencias.json) muestra que todas las parejas acaban diferenciándose en los fotogramas decodificados. Al T90 había 46 parejas primarias todavía indistinguibles, de 26 manos. En 15 parejas el déficit simulado seguía sin diferenciarse en la retícula de 30 fps. Las otras 31 ya tenían diferencias en los cuadros RGB anteriores a la codificación. Las diez parejas aún indistinguibles de confirmación pertenecen a ocho manos y ya tenían píxeles RGB distintos al T90.

El [cotejo individual de compresión](Compresion.csv) y el [resumen por subgrupo](Compresion.json) muestran que CRF 14 permitió distinguir al menos un píxel hasta el T90 en 28 de las 46 parejas difíciles y en las diez de confirmación. Con CRF 27 se diferenciaron tres de las 46 y dos de las diez, respectivamente. Esta diferencia en los píxeles no garantiza que pueda identificarse el desenlace a partir de un solo video.

## Persistencia en las cuatro condiciones de la misma mano

Se comparan las cuatro condiciones simultáneamente en el reto lento y en la confirmación. La primera columna de cada plazo indica cuántas manos tienen al menos una diferencia de píxel en cada una de sus cuatro parejas. La segunda indica cuántas alcanzan la etapa de persistencia en las cuatro. Faltan perfiles en dos manos del reto y una de la confirmación. Se muestran por separado los subconjuntos cuyo control alcanza de 89 % a menos de 90 % en la retícula canónica.

| Grupo | Píxeles al T90 | Persistencia al T90 | Píxeles a +0,5 s | Persistencia a +0,5 s | Píxeles a +1 s | Persistencia a +1 s |
|---|---:|---:|---:|---:|---:|---:|
| Reto lento | 86/96 | 29/94 | 93/96 | 47/94 | 94/96 | 66/94 |
| Confirmación | 40/48 | 18/47 | 47/48 | 26/47 | 47/48 | 35/47 |
| Reto lento, control próximo al 90 % | 13/20 | 0/20 | 19/20 | 2/20 | 19/20 | 12/20 |
| Confirmación, control próximo al 90 % | 9/12 | 0/12 | 11/12 | 1/12 | 11/12 | 7/12 |

Cuando los controles quedan cerca del 90 %, a +0,5 s hubo persistencia en alguna condición perturbada y ninguna en limpio en 11 de 20 manos del reto y nueve de 12 de confirmación. El resultado depende por tanto de las condiciones de imagen aunque las trayectorias de tejido permanezcan iguales. En ese subconjunto la variación de la mediana de verde menos rojo entre las ocho películas de una mano atribuible al cruce aislado fue de 4,8 % en el reto y 3,4 % en la confirmación. La luz aislada explicó el 55,4 % y 40,2 %, respectivamente. El movimiento con sus interacciones explicó el 38,6 % y 55,6 %. Estos porcentajes de varianza no indican precisión.

## Perturbaciones que imitan una recuperación

En el [ensayo de artefactos](Artefactos.json) cada perturbación se compara con la misma curva bajo condiciones limpias. El artefacto cromático aplicado a una detención imitó durante dos ventanas el signo de la separación entre recuperación y detención limpias en 69 de 92 manos comparables. En 51 igualó o superó su magnitud en ambas ventanas. Con brillo móvil ocurrió en 24 y ocho de 92, respectivamente. En el grupo de deriva, al introducir la perturbación cromática sobre una detención, se registraron 28 coincidencias de signo y 24 de signo y magnitud en 44 manos comparables.

Poder diferenciar los píxeles, observar persistencia y demostrar recuperación son preguntas distintas. El análisis usa películas simuladas emparejadas y no permite inferir la probabilidad de cruce en pacientes.
