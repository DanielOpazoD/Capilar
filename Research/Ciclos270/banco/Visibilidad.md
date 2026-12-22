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
