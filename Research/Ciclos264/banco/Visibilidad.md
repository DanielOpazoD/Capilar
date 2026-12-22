# Visibilidad de las diferencias en el examen 269

El examen mantiene los plazos y las condiciones del [cotejo de parejas del 257](../../Ciclos252/banco/Gemelos.md) y del [análisis factorial del 263](../../Ciclos258/banco/Movimiento.md). Se preparan 672 parejas directas, además de 192 de confirmación. Cada mano puede contribuir a varias parejas. La separación técnica de los bancos se comprueba por semilla, clave, huella de archivo y primer fotograma de la mano. El procedimiento se limita a observaciones simuladas y no puntúa predicciones.

## Qué pierde la codificación

Se toman todas las parejas en que los píxeles de ambas películas decodificadas permanecen exactamente iguales desde el primer fotograma hasta el T90 programado inclusive. Dentro de cada pareja el tejido de una película cruza el 90 % y el de la otra se detiene. El T90 selecciona el último fotograma cuya hora es menor o igual al instante programado. El análisis conserva el límite de diez segundos.

Para cada pareja seleccionada se ejecuta de nuevo el simulador con las mismas semillas, movimientos, exposición y ruido. Se intercepta la secuencia RGB de ocho bits a la entrada de FFmpeg y se exige que las dos películas regeneradas reproduzcan por SHA-256 los archivos originales. Se compara cada fotograma RGB byte a byte, hasta identificar la primera diferencia. Se cuenta también cuántos píxeles difieren en el último fotograma disponible al T90.

Con los mismos bytes RGB se repite la codificación H.264 en YUV 4:2:0 con CRF 14 y 27, conservando los demás parámetros del escritor original. Se verifica que ninguna diferencia de imagen aparezca antes de la diferencia en RGB. Se conserva el primer fotograma divergente de cada recodificación. El material temporal se elimina al terminar cada pareja. Esta comparación identifica qué diferencias de la entrada siguen presentes tras la conversión de color y la compresión. El contraste de los dos valores de CRF mantiene fija la conversión de color.

La selección se hace sobre parejas difíciles para la codificación original. Los resultados de las recodificaciones en ese subconjunto no permiten estimar cuánto mejoraría el rendimiento global al cambiar la calidad de captura. El primer píxel distinto puede estar fuera de la zona de interés y no identificar la evolución del tejido.

## Qué puede imitar un artefacto tardío

En el grupo principal se compara la detención de la posición 3 con dos variantes de la misma detención. La posición 8 añade un brillo móvil y la 9 un cambio cromático localizado. En deriva se comparan las posiciones 2 y 3 con las posiciones 0 y 1, respectivamente. El mismo cambio cromático se aplica a una recuperación y a una detención. Se exige igualdad exacta de la curva latente y el RGB canónico entre cada variante y su referencia limpia.

En las imágenes seguidas se mide la mediana espacial de verde menos rojo de los 127 puntos del pulpejo. Se compara el cambio inducido por el artefacto con la diferencia entre la recuperación y la detención limpias de esa mano. Se utilizan solo registros con todos los perfiles necesarios y el mismo origen temporal estimado.

Se requieren dos ventanas consecutivas completas dentro del artefacto. En cada ventana, ambas diferencias deben superar 0,1 unidades RGB en valor absoluto, compartir signo y conservarlo durante las dos ventanas. También se cuenta cuántas veces la magnitud del artefacto iguala o supera a la de la separación fisiológica simulada en las dos ventanas. En el primer segundo posterior al artefacto se comprueba si persiste una diferencia de color mayor de 0,1 durante dos ventanas completas del mismo signo. Los plazos sin dos ventanas se excluyen solo del cálculo correspondiente.

El simulador sitúa el artefacto cerca del cruce de la recuperación de referencia incluso al aplicarlo a una detención. Las frecuencias observadas describen una prueba de interferencia deliberada. El seguimiento es retrospectivo y la persistencia puede incluir respuestas de la cámara, de la compresión y del propio rastreo.
