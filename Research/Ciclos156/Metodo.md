# Qué se mide en Capilar 156–160

[Protocolo previo al examen](Protocolo.md) · [Revisión de Gemini Neon](r156/Neon.md) · [Reproducir](Reproducir.md)

**Objeto de la medición.** El simulador conoce el intervalo entre el primer movimiento de retirada del operador y el cruce del 90 % de recuperación. En un archivo ambos instantes se estiman. El primer cuadro de piel descubierta puede llegar después del inicio del movimiento. El lector busca ese movimiento en el video original y vuelve un cuadro desde la primera evidencia sostenida. La presión previa afecta lo que se ve y la posibilidad de observar ese inicio. Su duración queda fuera del tiempo que se quiere medir.

Hay 38 ventanas entre 0,50 y 9,75 s, espaciadas 250 ms. La evidencia óptica debe persistir al final. El anuncio es retrospectivo, a los 9,9 s de la retirada estimada. El lector presenta 8–10 s en el extremo superior. Los archivos de auditoría mantienen el valor interno para medir el error, incluso en ese tramo. Un anuncio puede superar los diez segundos desde el inicio verdadero si la retirada se detecta tarde. Se cuenta en [Errores.json](r161/Errores.json). Una abstención tampoco demuestra un T90 prolongado.

## 156 · Captura antes y después de guardar

En el [laboratorio de cámara](captura/README.md), el observador sigue doce sectores de un disco que se puede mover en pantalla. Una marca independiente del color señala el comienzo. Se contrasta la fuente de cámara ya procesada con la película leída de vuelta. La curva matemática, el primer cruce de los píxeles cuantizados y la luz que sale de la pantalla representan tres referencias distintas. Los ensayos de Mac miden las dos primeras. La tercera requiere comprobar pantalla y cámara físicas.

En paralelo se seleccionó una pareja por mano entre 96 manos del reto lento, con rotación prefijada entre escena estable, foco, movimiento y ambos. Dentro de cada pareja hay recuperación y detención. [El codificador](codec156.py) verifica que el RGB decodificado coincide píxel a píxel con el RGB de 8 bits original y que el H.264 de referencia coincide con el del examen. La rama RGB representa una codificación sin pérdida del simulador. El sensor del iPhone y su procesamiento previo siguen fuera de esta comparación.

Para cada pareja se registra el primer cuadro con **algún** píxel distinto entre recuperación y detención. Una diferencia diminuta en cualquier rincón no demuestra la presencia de una señal medible del tejido. El códec puede anticipar o retrasar esa diferencia. Solo la igualdad completa es concluyente sobre la ausencia de información visual que separe los dos archivos hasta ese momento. Este análisis descriptivo se añadió aparte del criterio de promoción.

## 157 · Recuperar el color y evitar que la red invente un cruce

[Doce redes](r157/red157.py) de 127.273 parámetros declarados, cuatro condiciones y tres inicializaciones por condición. Cada una recibe una matriz de 38 × 244 y utiliza los descriptores ópticos de 13 zonas y dos referencias. Las familias 2 y 3 sustraen la media logarítmica del halo y de la falange. Las familias 1 y 3 aplican además restauración. Las capas temporales de 64 canales usan dilataciones de 1, 2, 4, 8 y 16. La arquitectura restringe el acceso futuro en el eje de ventanas. La selección de la zona y el anuncio final siguen siendo retrospectivos.

- La corrección de color comparte una red 24 → 40 → 24 → 3 entre zonas. Considera color local, vecindad, media con pesos de calidad, cambio reciente, referencias externas y confianza. Parte de la identidad y limita cada corrección a ±0,18 unidades del descriptor óptico. Este límite no equivale a una incertidumbre del T90.
- El entrenamiento de esa corrección usa 564 pares de descriptores de los ciclos 150–154. Se repiten los mismos 188 objetivos con tres codificaciones. En cada paso de restauración se toman 32 ejemplos degradados y 8 de identidad. La pérdida combina error de color, diferencia entre canales y variación temporal. El gradiente de la clasificación de cruce se desconecta del restaurador. La elección del paso de red se hace por verificación del modelo completo.
- Para la tarea de recuperación se usaron 6.968 perfiles de entrenamiento y 480 de verificación interna. Las presentaciones repetidas durante los 54.000 pasos no aumentan el número de manos. [Banco](r157/Banco.json) · [Entrenamiento](r157/Entrenamiento.json) · [Ejecución en Google Cloud](nube/README.md).

## 158 · Descomponer el efecto de la compresión

El [registro](atlas158.py) parte de 127 parches internos y conserva 23 referencias externas. Combina los desplazamientos locales con pesos de distancia y calidad. Reduce la contribución de vecinos que se apartan del primer consenso. Limita cada ajuste a 0,55 píxeles. No promedia directamente el color de zonas diferentes.

1. **Propio.** Cada archivo encuentra la retirada y los parches por separado. Se mide el sistema completo, incluidos los fallos de seguimiento.
2. **Trayectoria RGB.** Se leen los píxeles comprimidos en los tiempos y coordenadas de la rama sin pérdidas. También se conserva su decisión auxiliar del 136. Es una intervención de laboratorio que requiere ambas versiones.
3. **Consenso local.** Cada versión regulariza sus posiciones y conserva su entrada previa del 136. Se vuelve a comprobar la evidencia, sin volver a fechar el T90.

Los contrastes de trayectoria y restauración incluyen solo los archivos que permiten ambos registros. La señal de la gráfica es la media R−G de los parches internos menos su valor basal. El error del restaurador se calcula aparte con los tres canales ópticos de las 13 zonas. Para el consenso se usa como referencia el RGB con el mismo procedimiento. La concordancia entre dos registros puede mejorar aunque ambos sigan tejido incorrecto.

## 159 · Qué permite aceptar y qué permite cambiar la fecha

El [confirmador](confirmar159.py) conserva lo que ya aceptó el 154. Las nuevas aperturas requieren persistencia óptica multirreferencia, apoyo de los dos detectores diferenciales de 152, indicación previa del 136 y acuerdo de las familias 0 y 2 del 157 que no restauran el color. Se comparan cuatro puntuaciones. El límite se fija sobre el máximo control elegible de desarrollo más el 20 % del rango intercuartílico de los positivos adicionales. Se priorizan los falsos en los grupos apartados y luego la cobertura. Hay pocos controles tan difíciles en el ajuste. Esta regla puede fallar al cambiar de distribución.

El [reloj](reloj159.py) recibe la decisión cerrada. Compara la fecha del 154 con correcciones de hasta 0,40 s. Una familia usa las diferencias entre relojes, velocidades e incertidumbre. Otra combina eso con cambios espaciales tras retirar el componente común, confianza, diferencias entre referencias y dispersión. Son indicadores indirectos de movimiento. Los dos relojes neuronales simples quedan como diagnóstico. Se ponderan especialmente los ejemplos cercanos a siete segundos. Los grupos históricos hasta 143 sirven para elegir entre candidatos. Sus resultados incluyen componentes previos reutilizados y son de desarrollo.

## 160 · Evaluación en manos nuevas

El [sello](r161/Sello.json) vincula pesos, política, código de decisión, protocolo y pruebas principales. La [evaluación 161](simulador/README.md) compara nueve lectores en las mismas manos. La unidad de remuestreo es la mano, con todas sus condiciones. Se usan 10.000 remuestreos por contraste. Los intervalos son descriptivos y no corrigen comparaciones múltiples. El banco adicional de compresión es un subconjunto del reto, nunca se suma a la muestra principal.

Una salida sobre un control o anunciada antes del cruce real es falsa. Se comparan también las identidades de los nuevos falsos. Un T90 fechado demasiado pronto y anunciado después del cruce se penaliza como error temporal. Acierto significa error absoluto estrictamente menor de 0,50 s. Cobertura significa cifras válidas entre todas las recuperaciones. Precisión temporal significa aciertos entre las cifras válidas. Se informa además el rendimiento sobre todas las recuperaciones. La [relectura](relectura161.py) comprueba el camino individual desde MP4. Las [intervenciones](estres160.py) cambian descriptores de iluminación con el 136 fijo, sin reanalizar video ni añadir manos.

**Material real.** El examen de compatibilidad usa copias locales de archivos públicos previos, deduplicados por contenido, entre ellos 28 del [repositorio de pCRT](https://github.com/Photobiomedical-Instrumentation-Group/pCRT_OthersMethods). El proceso [comprueba formato y segmentación](entradas156.py) y [compara dos reencuadres](encuadre160.py) sin calcular T90. Conservar el campo completo con márgenes y recortar el centro pueden cambiar el tamaño aparente o excluir el dedo. Los intervalos de presentación de paquetes se inspeccionan por separado. No se certifica la anatomía de los candidatos, ni se usan para modificar los umbrales. La reserva 2.1.5 queda fuera de todo el proceso.

## Análisis exploratorio del contorno

Tras completar los reencuadres, la revisión visual de los originales públicos P3 y P22 mostró una superficie extensa de piel marcada con dos líneas, sin un pulpejo delimitado. Ambos habían dado lugar a trayectorias al recortar el centro. Esta fase se hizo después de observar el problema y no se utiliza para la promoción.

[La comprobación experimental](silueta160.py) busca un cambio de color sostenido a ambos lados del centro siguiendo el eje transversal del atlas. Usa la mediana de tres líneas paralelas por lado y conserva el lado de menor contraste. El exterior de la imagen no aporta evidencia. Se usa el fotograma cercano a 0,5 s desde la retirada estimada. Para los dos reencuadres se usan los puntos de la trayectoria inicial. Para los videos sintéticos se utilizan los puntos de la primera ventana del registro refinado. No son idénticos los pasos ni la procedencia de las coordenadas.

Se informa el efecto de cinco umbrales en distancia RGB en lugar de seleccionar uno con este examen. Un borde de sombra o de tinta podría superar el filtro. El tejido válido contiguo a otro dedo puede no tener contraste lateral. Los dos ejemplos observados no son suficientes para medir la sensibilidad o la especificidad de esta prueba.
