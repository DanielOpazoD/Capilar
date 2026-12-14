# Capilar 2.1.5 · Método y reproducción

## Qué se mide

El objetivo experimental es identificar una retirada sobre el pulpejo de un solo dedo de la mano. El contador empieza con el primer movimiento de salida que el vídeo permite detectar. La pérdida real de presión puede ocurrir en otro instante. Se conservan por separado la retirada, el primer fotograma despejado, el máximo óptico visible y el retorno interpolado al 90 % del cambio entre ese máximo y la meseta final. Los cuadros tapados cuentan para la duración y quedan sin valores de color. No se exige una duración fija de presión. El resultado depende de cuánto cambio se alcanza a ver.

## Datos y modelo anatómico

Se usaron las primeras 4.800 entradas fotográficas completas y comprobadas por CRC del archivo de [Kaggle](https://www.kaggle.com/datasets/shyambhu/hands-and-palm-images-dataset), con los metadatos de [11K Hands](https://sites.google.com/view/11khands/home). Se identificaron 2.348 imágenes palmares de adultos, con 95 identificadores distintos. El muestreo de conveniencia limita la diversidad. Se agrupó por persona antes de obtener las etiquetas. Los registros en final/real.json omiten la identidad original. Las huellas permiten comprobar la selección. La fotografía original, los módulos de Kaggle y sus licencias no se redistribuyen. Referencia de la colección, Mahmoud Afifi, *11K Hands. Gender recognition and biometric identification using a large dataset of hand images*, Multimedia Tools and Applications, 2019.

| Etapa | Personas | Fotos candidatas | Fotos con algún recorte | Recortes |
|---|---:|---:|---:|---:|
| Entrenamiento | 70 | 1.736 | 815 | 1.793 |
| Selección | 10 | 297 | 151 | 315 |
| Prueba | 15 | 315 | 165 | 348 |

Vision localizó el extremo y la articulación distal del índice, medio, anular y meñique. Se rechazaron distancias anómalas, contornos unidos o discontinuos, bandas sin dos paredes y áreas inverosímiles. Se acotó la etiqueta a la primera porción distal orientada con el dedo, con límite en la articulación. Este filtro favorece dedos bien separados. Se descartan a menudo los más difíciles. No se entrenó la red con pulgares etiquetados. La prueba limpia evalúa máscaras aproximadas en recortes prealineados. No cuantifica cuántas puntas se encuentran automáticamente en una mano nueva.

Una red tipo U-Net de dos reducciones recibe RGB 32 × 32 en un cuadrado de 2,2 diámetros. La salida predice tejido de la punta objetivo que queda visible. Se entrenó con entropía cruzada binaria y pérdida Dice durante 18 épocas en CPU. El criterio de selección fue la media en validación de IoU menos la mitad de la proporción de píxeles del operador erróneamente incluidos en la máscara, sobre siete condiciones. Se seleccionó la época 18. Las transformaciones simulan otros fondos, cambios de tono, dedos laterales, oclusión por un dedo descubierto o cuatro colores de guante, ruido y desenfoque. El operador se genera geométricamente. Una textura de guante real puede producir errores diferentes. Los conjuntos alterados comparten las mismas 348 puntas de prueba. Se usó un umbral de 0,5 en la evaluación de píxeles. El máximo desacuerdo absoluto entre PyTorch y Core ML en el control de exportación fue inferior a 0,000029.

El archivo final/ajuste.json guarda las siete métricas por época en el orden limpio, libre con fondo y transformaciones, piel, azul, marfil, negro y gris. En final/prueba.json, operador es la proporción de píxeles del oclusor que la red marcó como pulpejo. Estos errores de máscara y los falsos positivos de cronometraje tienen distintos denominadores.

## Integración y límites de uso

1. El camino original busca una falange y la sigue hacia atrás. Mantiene los controles de pliegue, uña, movimiento, zona vecina, luz, canales y recuperación. Si entrega una lectura, se conserva.
2. Si la única punta con actividad se perdió por oclusión dudosa, se exige retirada lateral progresiva o cambio central marcado, con diferenciación del movimiento común. La red debe indicar centro tapado en los dos cuadros anteriores al inicio y despejado en el primero visible, uno intermedio y el final. La predicción no fija el comienzo ni el fin. La red se usa como condición adicional en lecturas recuperadas. No sustituye el círculo donde se integra el color.
3. Si el rechazo se debe al adelanto de una mitad, se comprueban la misma punta, la estabilidad anatómica, dos pares de discos opuestos, el cociente verde/rojo y el verde en las cuatro zonas. Se exige un tramo terminal acotado y acuerdo con el cruce central. No se admiten dos rescates simultáneos. La abstención se conserva si falta la red o falla la comprobación. Las nuevas lecturas quedan identificadas en el CSV por apertura_segmentada o mitades_segmentadas.
4. En rechazos de geometría, el mapa de revisión muestra solo propuestas repetidas en cuadros vecinos. Si un contorno está incompleto, Vision se repite con una media vuelta. Se cotejan dedo y eje antes de intentar la máscara aprendida o la separación de paredes con la semilla corregida. Una propuesta adicional no desplaza una región ya marcada. El mapa naranja por sí solo nunca entrega un tiempo.

## Auditoría

El programa recibe rutas de vídeos, sin tiempos de referencia. Las etiquetas se cruzan después. Cada vídeo negativo que produce tiempo cuenta como falso positivo. En una maniobra positiva, la cobertura solo exige un tiempo. La categoría completa exige también que el centro permanezca como máximo a 0,35 radios del centro programado, que el círculo de color quede fuera del operador en todo el seguimiento, que el error de retirada sea como máximo 0,10 s y el error de duración como máximo 0,50 s. Son tolerancias de ingeniería elegidas en pruebas anteriores. Las referencias programadas y el tratamiento de la matriz de rotación figuran en Research/Palmar/audit.py.

Se compararon las tres alternativas sobre la misma colección histórica. Solo se recalcularon los rechazos que podían entrar en las nuevas ramas. Las dos primeras alternativas ejecutaron 1.400 archivos, la tercera 2.058 de 23.270. Se reutilizó la salida de 2.1.4 para las demás decisiones. El archivo filtro.jsonl permite verificar esa sustitución. Se ejecutaron ambos motores de principio a fin en los 1.740 vídeos de reserva, con las mismas familias de simulación y semillas diferentes. No se seleccionó la versión por el resultado de la reserva. El análisis por bloques conserva las cinco apariencias vinculadas a su escena y remuestrea dentro de cada familia y escenario. Las repeticiones no son pacientes. Los límites obtenidos describen variación del simulador.

Las coordenadas de los 65 puntos revisados durante el desarrollo se mantienen en Research/Optica/anotaciones.py. Los otros 52 puntos se fijaron tras congelar el mapa y antes de examinar sus predicciones. La tabla centros.csv permite comparar el centro manual aproximado, la pertenencia al contorno y la identidad del dedo. Las tolerancias son 30 píxeles en I-MICRO a 1920 × 1080 y 10 en Allen a 360 × 272. Solo se evaluaron dedos con marcas, en dos vídeos reutilizados. Los centros no evalúan la precisión de todo el contorno, ni contabilizan todas las marcas fuera de esos puntos.

## Reproducir el entrenamiento

Usar una copia de trabajo separada. El entrenamiento vuelve a guardar el modelo y las métricas. Se emplearon Apple Silicon, macOS 26.6, Swift 6.3.3, Python 3.12.16, OpenCV 5.1.0, NumPy 2.5.5 en preparación, PyTorch 2.8.0, coremltools 9.0 y NumPy 2.3.5 para la red. El guion acepta rutas absolutas a los dos entornos Python y al ZIP. Se bloquea si la selección de imágenes cambia. Con otra versión de Vision pueden variar los puntos. Se conserva final/pose.txt para repetir los recortes originales.

~~~bash
./Research/Segmenta/alinear.sh /ruta/python-cv /ruta/palm.zip /ruta/python-torch
~~~

Para repetir solo la exportación, con build/patches.npz ya generado, copiar final/pesos.pt a build/pad.pt y ejecutar entrenar.py con --export. Para recrear los nuevos vídeos desde cero, en una copia sin los lotes presentes, ejecutar ./Research/Segmenta/reserva.sh /ruta/python-cv. Los cambios de versión del codificador pueden alterar los bytes. Para reproducir exactamente las películas, usar el ZIP distribuido.

El fichero cribado.csv conserva las decisiones de inclusión de las fuentes candidatas. El análisis de los reproductores públicos fue puntual. Las referencias que no permitían comprobar la vista palmar, la oclusión y la retirada se excluyeron. No se distribuyen grabaciones privadas ni películas de terceros.

## Control de anatomía en una tercera filmación real

En el [suplemento de Q-CRT](https://link.springer.com/article/10.1186/s40560-019-0382-4) se colocan sensores en un dedo con la uña hacia la cámara. La revisión de los 24 instantes automáticos generaba 15 contornos en seis imágenes en el primer mapa de 2.1.5. La revisión final requiere que dos puntas vecinas coincidan en aspecto ungueal en recortes de 4 y 2,2 diámetros en dos imágenes seguidas para omitir el mapa. Esto recuperó la abstención visual de 2.1.4. Los 117 centros de los otros dos vídeos se reevaluaron sin cambios. Los 52 puntos adicionales eran inéditos para la evaluación inicial del mapa y se reutilizaron en este último control de regresión. El mecanismo de tiempo ya estaba congelado. El mapa didáctico se ejecuta después de una abstención, sin posibilidad de dar un tiempo. Esta salvaguarda se ensayó en la misma toma en que se diseñó. Un dorso sin uñas distinguibles puede escapar al veto.

## Análisis posterior de los fallos

En la serie nueva ambos motores se equivocaron en los controles banco5/0171 y sala5/0007. Se probó acortar la duración del desacuerdo exigida por el veto de mitades, manteniendo fijo el límite de ocho puntos de diferencia. La mayor racha de desacuerdo continuo fue de cero segundos en el primero y 0,133 s en el segundo. El umbral de 0,10 s eliminó el segundo y quitó 59 lecturas de maniobras. El de 0,20 s perdió 16 lecturas y dejó ambos fallos. Se conservó la regla de 0,30 s. El análisis posterior de las 358 lecturas está en final/reserva215/piloto.csv y no se usó para modificar el motor. Los vídeos pasan a ser material de desarrollo para futuras versiones.
