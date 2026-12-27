# Visibilidad de las diferencias en el examen 269

El examen mantiene los plazos y las condiciones del cotejo de parejas del 257 y del análisis factorial del 263. Se preparan 672 parejas directas, además de 192 de confirmación. Cada mano puede contribuir a varias parejas. La separación técnica de los bancos se comprueba por semilla, clave, huella de archivo y primer fotograma de la mano. El procedimiento se limita a observaciones simuladas y no puntúa predicciones.

Los protocolos originales están en el repositorio completo, en `Research/Ciclos252/banco/Gemelos.md` y `Research/Ciclos258/banco/Movimiento.md`.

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

## Qué ocurrió en el 269

En el [examen principal](Gemelos269.csv) se pudieron alinear 666 de 672 parejas. En la [confirmación](GemelosConfirmacion.csv) se alinearon las 192 parejas. El [resumen de divergencias](Divergencias.json) conserva los denominadores por plazo. En el examen principal 47 parejas de 31 manos mantuvieron exactamente los mismos píxeles hasta el cruce programado. En confirmación fueron 18 parejas de nueve manos.

### Comparación del RGB original y dos codificaciones

La tabla incluye solo las parejas que seguían siendo indistinguibles al T90 al decodificar el MP4 original. Cada celda cuenta cuántas de ellas mostraron al menos un píxel diferente desde el inicio hasta el T90, inclusive, en la representación indicada. El máximo del control es el alcanzado en las 38 muestras canónicas.

| Subconjunto seleccionado | Parejas | RGB antes de codificar | H.264 CRF 14 | H.264 CRF 27 |
|---|---:|---:|---:|---:|
| Examen | 47 | 33 | 28 | 3 |
| Examen, máximo de 89 a menos de 90 % | 46 | 32 | 27 | 3 |
| Confirmación | 18 | 18 | 15 | 3 |
| Confirmación, máximo de 89 a menos de 90 % | 15 | 15 | 12 | 2 |

En el examen, 14 de las 47 parejas seguían idénticas incluso a la entrada del codificador. En las otras 33 había una diferencia que la cadena de codificación original dejó de transmitir antes del T90. Comparando los dos niveles de compresión, 25 parejas se separaron al T90 solo con CRF 14. En confirmación ocurrió en 12. Ninguna pareja difícil de ambos grupos se separó solo con CRF 27. El nivel 27 también hace visibles algunos cambios que la codificación original ocultó. El primer cambio de píxel no es una medida monotónica de calidad.

[Compresion.csv](Compresion.csv) enumera los fotogramas desde cero. Cuando `firstRGB`, `firstDecoded`, `crf14` o `crf27` coinciden con `frames`, no apareció diferencia en ningún cuadro de esa secuencia. [Compresion.json](Compresion.json) resume los recuentos y distingue el primer cambio acumulado de la presencia de píxeles distintos en el último fotograma al T90.

### Dos recuperaciones con idéntico MP4 que sus controles

Ambas parejas son de contraste base, sin luz ni movimiento añadidos. En cada caso el MP4 completo del cruce es idéntico al de la detención. A igual entrada visual y sin información externa que permita identificar la escena, el lector no puede distinguir los dos desenlaces. La tabla muestra cuándo aparece la primera diferencia en segundos desde la retirada, antes de codificar y al recodificar con CRF 14.

| Mano | T90 | Máximo del control | CRF original | Primer cambio RGB | Píxeles RGB distintos al T90 | Primer cambio CRF 14 |
|---|---:|---:|---:|---:|---:|---:|
| 19300005 | 7,139 s | 89,654 % | 27 | 6,367 s | 211 | 6,467 s |
| 19300033 | 6,399 s | 89,543 % | 25 | 5,467 s | 217 | 5,600 s |

Al recodificarlas en CRF 27 vuelven a ser idénticas las imágenes decodificadas durante todo el video. El guion opcional `recodificar269.py`, ejecutado tras cargar `entorno.sh`, reconstruye solo las cuatro versiones CRF 14 en `build/ciclos264/recodificados`. Son archivos locales de análisis posterior al sello y no sustituyen ningún caso del banco. Los cuatro archivos tienen nombres de la forma `semilla-posición.mp4`. La posición 0 es la recuperación y la 1 su control.

### Efecto de las perturbaciones ópticas próximas al cruce

La [auditoría de artefactos](Artefactos.json) confirma que los pares de intervención y referencia conservan el mismo color canónico del tejido. Se cuenta la coincidencia de signo con el cambio entre cruce y detención limpios durante dos ventanas completas y la persistencia del cambio óptico tras finalizar la perturbación. Los denominadores varían por disponibilidad de tiempo y perfiles.

| Intervención y trayectoria | Mismo signo | Mismo signo y magnitud igual o mayor | Cambio persistente después |
|---|---:|---:|---:|
| Brillo móvil sobre detención | 12/88 | 5/88 | 52/72 |
| Cambio cromático sobre detención | 71/88 | 54/88 | 56/72 |
| Deriva cromática sobre recuperación | 33/44 | 23/44 | 27/36 |
| Deriva cromática sobre detención | 34/44 | 25/44 | 26/36 |

En este diseño, dos cambios consecutivos de color del signo esperado también aparecen con frecuencia al introducir la perturbación cromática sobre un tejido detenido. Incluso sin intervención activa pueden quedar diferencias en el registro. La persistencia por sí sola no identifica una recuperación.

### Repetición del análisis factorial

[Movimiento.json](Movimiento.json) documenta las 144 trayectorias de cámara distintas y los contrastes emparejados. De 96 manos del reto lento, 94 tenían los ocho perfiles y el mismo origen temporal. Las 48 de confirmación cumplían ambos requisitos. A +0,5 s del T90 la variación de la mediana de verde menos rojo entre las ocho películas atribuible al cruce aislado fue del 18,7 % y el 20,1 %, respectivamente. En el subconjunto de controles con máximo canónico entre 89 % y menos de 90 % fue del 6,2 % en 32 manos y del 9,9 % en 14 manos. Estas fracciones de varianza no expresan probabilidad de acierto.
