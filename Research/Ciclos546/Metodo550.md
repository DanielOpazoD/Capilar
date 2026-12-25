# Capilar 546–550 · Qué mide el experimento

Se estudia el primer instante en que la recuperación **global** programada en el pulpejo cruza el 90 %, contado desde el comienzo de la retirada del operador. El modelo infiere ese fenómeno a partir de color, textura y movimiento. El porcentaje del simulador no es una medida directa de perfusión sanguínea en una persona. La prueba se centra en clips con solo 1,7 a 2,2 segundos después de la retirada. Si el T90 cae fuera de ese intervalo, la decisión apropiada para este lector es abstenerse. No se emplea la abstención para clasificar la gravedad.

## De la cámara al reloj

| Ciclo | Qué se implementó | Qué lo pondría en duda |
|---|---|---|
| 546 | Una estimación de la silueta del operador al soltar y otra del blanqueamiento temprano en 169 posiciones. La máscara de 545 acota el soporte de tejido. | Que tapar una región prediga su cambio de color tan bien como estudiar su aspecto. |
| 547 | Fiabilidad independiente de las medias azul, verde y roja. Se descuenta el cambio de luz observado en ocho parches de la falange. | Que la mayor disponibilidad de dos canales produzca cambios espurios cuando el rojo se recorta. |
| 548 | Gradientes en dos ejes, primera y segunda diferencia temporal y desplazamiento normal aparente. | Que el modelo funcione igual al permutar las trayectorias antes de calcular vecinos. |
| 549 | Ondas desde el centro, el borde, la izquierda o la derecha, aplicadas en 13 regiones materiales antes de iluminación y compresión. | Que el signo conocido de la onda apenas pueda identificarse o que el códec oculte su desenlace. |
| 550 | Redes que integran mapas, memoria temporal y probabilidad de cruce. Propuesta de rescate solo en abstenciones de 544. | Errores nuevos en controles o antes del cruce, pérdida de identidad, aumento excesivo del error o falta de réplica. |

El detector de retirada de 544 usa hasta 2,12 s desde el principio del archivo. La malla se ancla 0,6 s después de la retirada detectada. En las entradas internas se reconstruyen también posiciones anteriores al anclaje. El cálculo es retrospectivo. La prueba de causalidad de las redes comienza con esa localización ya fijada. No se afirma que toda la aplicación pueda emitir en directo desde el primer fotograma.

La silueta se supervisa con el área visible del operador en la proyección a la cámara en el instante cero. La referencia de cambio temprano se construye únicamente en desarrollo y auditoría con el gemelo sin respuesta, exigiendo coincidencia de posición y de instante entre los dos clips. Se mide la diferencia de la media logarítmica del verde y el azul respecto del rojo, entre 0,53 y 0,60 s. Se escala por 0,09 y se recorta entre cero y uno. Es un índice óptico. Ni el contorno ni este índice cuantifican fuerza o presión. Ningún gemelo, identificador, tiempo verdadero ni máscara ideal entra al lector de un video individual.

El seguimiento hereda los desplazamientos locales y la verificación de pertenencia de 545. Exige que el centro esté en la zona comprimida y que al menos el 80 % de las posiciones pertenezcan al dedo objetivo durante al menos el 80 % de instantes auditables. Es una comprobación geométrica con referencia simulada. Un movimiento transitorio o un deslizamiento dentro del mismo dedo puede pasarla. En la decisión real solo se usan las estimaciones disponibles desde la cámara.

El cambio de cada canal se calcula en logaritmos respecto de dos muestras tempranas. Se resta el desplazamiento estimado en la falange. La fiabilidad se reduce de manera gradual cerca del negro y de la saturación tanto en la referencia como en el instante actual. Se mide sobre la media de cada parche, que puede ocultar recorte parcial. El mapa sigue siendo fijo aunque se pierda un canal. La red recibe por separado la señal y su fiabilidad. Al perder el rojo se conserva un contraste de intensidad de azul y verde corregido con las referencias. Una iluminación local que afecte solo al pulpejo puede imitar ese contraste.

Para reducir el coste, la red agrupa los 169 puntos contiguos en 49 vecindades. Recibe 31 instantes a 15 muestras por segundo, desde los 0,40 s hasta los 2,40 s con una marca de validez. Se calculan diferencias hacia atrás de la señal suavizada sobre tres instantes. La componente normal del desplazamiento se estima mediante el gradiente temporal y espacial regularizado. Su unidad interna es celdas por segundo. No mide la velocidad de la sangre ni la posición 3D exacta de los capilares.

## Experimento de propagación

Para cada mano, la recuperación global *p* y las diferencias locales *uᵢ* se combinan como **pᵢ = p + 0,8 uᵢ p(1 − p)**. La media de los *uᵢ* ponderada por tejido vale cero y su magnitud no supera uno. Por ello cada curva es monótona, permanece en el intervalo permitido y el promedio sigue siendo exactamente (p). La prueba comprueba la igualdad en los 301 instantes. Es una familia construida para poner a prueba al lector, sin afirmar que sea la dinámica habitual de un dedo humano.

La velocidad importa especialmente cerca del final. En el desafío una curva se detiene al 89 o 89,5 % y la otra al 90,5 o 91 %. Se conservan mano, ruido, cámara, códec y duración dentro del par. También se genera un control sin respuesta del objetivo. La señal de un dedo vecino puede seguir presente. La comparación óptica adicional usa el núcleo verdadero de la compresión para medir cuánto cambia la imagen al cruzar y al final del clip. Esta geometría queda completamente fuera de las predicciones.

## Aprendizaje y separación de datos

La red tiene dos convoluciones espaciales, dos convoluciones temporales causales y una unidad recurrente GRU. Se supervisan presencia de respuesta, cruce, T90, recuperación global, identidad y residuo logarítmico. Se añade una pérdida de orden entre el positivo y su control después del cruce. El grupo de comparación recibe la señal promediada y replicada. Los otros tres grupos reciben posiciones mezcladas con dinámica, posiciones correctas sin derivadas explícitas y posiciones correctas con dinámica. Las trayectorias de un mismo punto viajan juntas al mezclar. La última comparación debe interpretarse frente a ambos controles, promedio y mezcla.

Las cuatro inicializaciones por grupo reutilizan las mismas semillas y condiciones de optimización. Se elige la época por pérdida en manos separadas. Un video aporta varios fotogramas y las codificaciones de una misma mano están correlacionadas. Se remuestrean manos completas 10.000 veces. Las diferencias de error comparan los mismos cruces visibles sobre la misma geometría. La proporción de pares bien ordenados otorga medio acierto a un empate. No es una sensibilidad ni implica que se puedan emitir dos decisiones correctas.

La propuesta de rescate requiere identidad fiable, masa de señal, concordancia óptica, estabilidad temporal y acuerdo de relojes. Conserva las cifras preexistentes. Entre las abstenciones elegibles estima una mezcla a partes iguales del reloj anterior y la mediana de ocho relojes espaciales. La confianza combina evidencia anterior y persistencia del nuevo grupo en tres instantes. El corte se fijó en desarrollo como el máximo entre 0,65 y el peor caso inseguro más 0,015. Estas puntuaciones e intervalos empíricos no equivalen a una probabilidad clínica calibrada. El experimento de forzar una respuesta y la comprobación de un umbral nominal de 0,5 son diagnósticos auxiliares. No se utilizan para sustituir la decisión registrada.

## Reproducción

El paquete contiene las matrices de pesos, una mano de control con nueve variantes, la política congelada y las observaciones reducidas que permiten recalcular la tabla completa sin los videos. La extracción de parches desde los videos originales y el reentrenamiento requieren el repositorio y los bancos de desarrollo. Los archivos auxiliares de la nube, cualquier identificador de cuenta y el material privado quedan fuera del paquete.

Desde la carpeta de este documento, en un entorno con Python, NumPy, PyTorch, OpenCV, scikit-learn y joblib, se pueden repetir las comprobaciones sin red.

```sh
export PYTHONPATH="../Huella545:../Ciclos540:../Ciclos528:../Ciclos534"
python3 -B verificacion550.py
python3 -B evaluar550.py replay
python3 -B sensibilidad550.py
python3 -B panel550.py
```

El comando `python3 -B lector550.py ruta/al/video.mov` permite probar el candidato experimental con una toma vertical corta a 30 fotogramas por segundo que comience durante la presión. El lector puede abstenerse. La posición y el color de un teléfono real requieren una validación separada. No está integrado en el resultado de la aplicación.

En el repositorio de investigación se parte de la extracción de Huella545. `silueta546.sh` reconstruye las referencias geométricas, `contacto546.py` ajusta los dos campos y `matrices550.py desarrollo ajuste` separa matrices y etiquetas. Las matrices de desarrollo son la única carga de datos a la nube. El código de entrenamiento está en [train550.py](train550.py) y [nube/entrenar550.py](nube/entrenar550.py). Las entradas y pesos tienen sumas de verificación. Las pruebas unitarias de [pruebas550.py](pruebas550.py) necesitan los parches históricos. La generación usa [panel550.sh](panel550.sh) y [ondas549.sh](ondas549.sh). Una vez creados los bancos y los pesos, se ejecuta [procesar550.sh](procesar550.sh) con los grupos ajuste, examen, replica y ondas. El archivo [Sello550.json](Sello550.json) fija las versiones examinadas. No se debe volver a calibrar sobre estos paneles.
