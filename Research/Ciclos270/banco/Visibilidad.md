# Qué se puede observar en cada instante

El examen 275 conserva el [cotejo de gemelos del 257](../../Ciclos252/banco/Gemelos.md), la [comparación factorial del 263](../../Ciclos258/banco/Movimiento.md) y los [ensayos de compresión y perturbaciones tardías del 269](../../Ciclos264/banco/Visibilidad.md). El estudio es retrospectivo. Usa parejas de películas de la misma mano simulada con una recuperación que alcanza el 90 % y otra que se detiene antes. En el examen se comparan 672 parejas y en la confirmación otras 192. Varias parejas pertenecen a la misma mano.

## Cuándo se vuelve visible la diferencia

Para cada pareja, en el T90 programado de la recuperación y a +0,25 s, +0,50 s y +1 s, se identifica la primera etapa en la que aún no hay evidencia de separación. Los plazos que superan los diez segundos quedan censurados. Las categorías son excluyentes en cada plazo.

1. La diferencia del déficit simulado aún no supera la tolerancia de 10⁻¹¹ en ningún fotograma de la retícula de 30 fps.
2. Las curvas ya se separaron, pero las secuencias RGB de ocho bits que recibió el codificador seguían idénticas.
3. Las entradas RGB ya diferían y las imágenes decodificadas del MP4 original seguían idénticas.
4. Hay imágenes distintas, pero falta al menos un perfil, no coinciden los orígenes temporales o no se alcanza el plazo con ventanas completas.
5. Hay imágenes distintas y dos perfiles comparables, pero sus 92 canales aún son idénticos.
6. Los canales ya difieren sin haber observado dos cierres consecutivos donde la diferencia entre las medianas espaciales de verde menos rojo en 127 puntos supere 0,1 unidades RGB en valor absoluto y conserve el signo.
7. Los canales ya difieren y la señal de color alcanzó ese criterio de persistencia al menos una vez.

Las tres primeras etapas cuentan igualdad exacta desde el comienzo de la secuencia de imágenes, incluida la última imagen disponible en el plazo. Para las dos últimas basta que se hayan cumplido las condiciones en algún momento hasta ese plazo. El uso de diferencias entre dos películas requiere conocer ambas a la vez. Estas mediciones no indican la sensibilidad de un lector ante un video individual.

## Cómo se aísla la compresión

Se repite en serie la generación de todas las parejas que mantienen idénticas las imágenes decodificadas al T90. Este subconjunto contiene también todas las parejas aún idénticas en cualquier plazo posterior. Se conservan las semillas y todos los parámetros de cámara y tejido. Se verifican por SHA-256 los dos MP4 reconstruidos frente a sus originales. Se comparan los bytes RGB entregados a FFmpeg, y con esos mismos bytes se codifica H.264 en YUV 4:2:0 con CRF 14 y CRF 27. Solo cambia el valor de CRF en esa comparación.

Los campos del registro local `rgb269` conservan el formato del protocolo previo. Los índices de fotograma empiezan en cero. Para cualquier primera diferencia que coincida con la longitud de la secuencia en fotogramas se considera que toda la película permaneció idéntica. Se comparan solo casos con píxeles todavía idénticos bajo la codificación original. Las recodificaciones no sustituyen las entradas del examen ni cuantifican el rendimiento global de otras configuraciones de cámara.

## Resultados por etapa

La tabla desglosa todas las parejas del [examen](Gemelos275.csv) y de la [confirmación](GemelosConfirmacion.csv). Cada fila conserva el mismo denominador. Los casos sin imágenes hasta el plazo se muestran aparte. El [detalle de cada pareja](Etapas.csv) y el [resumen por subgrupo](Etapas.json) permiten reconstruir los recuentos. Las columnas 1 a 7 siguen las definiciones anteriores.

| Grupo y plazo | 1. Curva igual | 2. RGB igual | 3. MP4 igual | 4. Sin comparación | 5. Canales iguales | 6. Sin persistencia | 7. Persistente | Fuera de 10 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Examen, T90 | 20 | 2 | 26 | 12 | 89 | 226 | 297 | 0 |
| Examen, +0,25 s | 0 | 0 | 2 | 12 | 6 | 270 | 382 | 0 |
| Examen, +0,50 s | 0 | 0 | 1 | 16 | 2 | 162 | 491 | 0 |
| Examen, +1 s | 0 | 0 | 0 | 13 | 0 | 44 | 589 | 26 |
| Confirmación, T90 | 4 | 4 | 7 | 4 | 7 | 60 | 106 | 0 |
| Confirmación, +0,25 s | 0 | 0 | 1 | 4 | 2 | 56 | 129 | 0 |
| Confirmación, +0,50 s | 0 | 0 | 1 | 4 | 0 | 37 | 150 | 0 |
| Confirmación, +1 s | 0 | 0 | 0 | 4 | 0 | 16 | 172 | 0 |

La suma de las tres primeras columnas representa todas las parejas sin diferencias de píxeles decodificados. Al T90 eran 48 de 672 en el examen y 15 de 192 en la confirmación. Un cuarto de segundo más tarde quedaban dos y una, respectivamente. Sin embargo, la señal de color solo había alcanzado el criterio de persistencia junto con diferencias en los 92 canales en 382 y 129 parejas, respectivamente. Para las 448 parejas primarias de 6 a menos de 8 segundos, esa combinación se observó en 226 al T90, 268 a +0,25 s, 333 a +0,50 s y 403 a +1 s.

### Cuando el control se acerca al 90 %

Entre 216 parejas de 101 manos cuyo control alcanzó del 89 % a menos de 90 % en la retícula canónica, 44 aún tenían píxeles idénticos al T90 y dos a +0,25 s. En cambio, solo 20 habían alcanzado la etapa 7 al T90, 42 a +0,25 s y 99 a +0,50 s. En las 40 parejas correspondientes de diez manos de confirmación, 13 tenían píxeles idénticos al T90 y ninguna a +0,25 s. Alcanzaron la etapa 7 dos al T90, siete a +0,25 s y 20 a +0,50 s.

[Movimiento.json](Movimiento.json) recoge el análisis factorial en 93 manos con los ocho perfiles del reto y 47 de confirmación. En las manos próximas al 90 % que tenían los ocho perfiles, 28 del reto y diez de confirmación, a +0,50 s el cruce aislado explicó el 2,5 % y el 6,7 % de la varianza de la mediana de verde menos rojo entre intervenciones, respectivamente. La luz aislada explicó el 54,7 % y 61,0 %. El movimiento con sus interacciones explicó el 41,5 % y el 29,1 %. Cada proporción es un promedio entre manos. No representa la probabilidad de clasificar un video correctamente.

### Recodificación de las imágenes indistinguibles al T90

El [cotejo por pareja](Compresion.csv) y el [resumen de la recodificación](Compresion.json) permiten contar cuántos de los empates originales ya contenían alguna diferencia en la entrada RGB del codificador y cuántos muestran alguna diferencia al recodificar esos mismos cuadros.

| Grupo | Parejas seleccionadas | Manos | Diferencia en RGB | Diferencia en CRF 14 | Diferencia en CRF 27 |
|---|---:|---:|---:|---:|---:|
| Examen | 48 | 26 | 26 | 24 | 3 |
| Confirmación | 15 | 6 | 7 | 7 | 1 |

La compresión original ocultó diferencias presentes en los cuadros RGB de 26 parejas del examen. En otras 22 parejas aún no había ninguna diferencia en los cuadros de entrada al T90. Mejorar la codificación no puede recuperar información que todavía no está en la imagen. Ninguna pareja quedó idéntica en los MP4 originales durante toda la grabación.

### Qué puede imitar el cruce

La [comparación de artefactos tardíos](Artefactos.json) exige que los dos videos con y sin perturbación tengan el mismo color canónico. Solo cuentan los plazos con dos ventanas completas consecutivas. Se usa el criterio de 0,1 unidades RGB y se compara la dirección del cambio con la separación entre recuperación y detención limpias de la misma mano.

| Perturbación y trayectoria | Mismo signo | Mismo signo y magnitud al menos igual | Diferencia persistente en el segundo posterior |
|---|---:|---:|---:|
| Brillo móvil sobre detención | 16/90 | 6/90 | 57/69 |
| Cambio cromático sobre detención | 71/90 | 55/90 | 54/69 |
| Deriva cromática sobre recuperación | 32/44 | 22/44 | 29/37 |
| Deriva cromática sobre detención | 33/44 | 23/44 | 33/37 |

La perturbación de color puede mantener durante varias ventanas una diferencia del mismo signo y magnitud que la recuperación simulada. La persistencia del color por sí sola resulta insuficiente para confirmar el cruce. Las perturbaciones se situaron deliberadamente cerca de la recuperación. La frecuencia de este efecto en videos reales queda por establecer.
