# Qué reconstruye Capilar

Se estima cuánto cambió el color de la superficie del pulpejo respecto del reposo, suponiendo una iluminación fija. El objeto de aprendizaje es una matriz de 38 ventanas por 13 regiones por tres canales de color. Para construir la referencia del simulador se integran la reflectancia difusa y los coeficientes ópticos de cada región, sin iluminación variable, pulso, componente especular, deformación ni exposición de la cámara. Se usa una gamma fija de 2,2. El [informe de reconstrucción](reto/README.md) detalla la geometría, los supuestos y las diferencias entre la región material y la observada.

Una cámara RGB individual puede admitir varias explicaciones físicas del mismo cambio de color. Esta estimación depende de cómo se simularon el tejido y la cámara. El modelo no mide directamente flujo sanguíneo y el color ideal no es observable en los videos reales disponibles.

## Cómo se conserva la separación de los datos

El algoritmo de seguimiento se ejecuta a partir del MP4. Se observa una muestra de reposo y después 38 ventanas de 250 ms, con centros de 0,50 a 9,75 s respecto a la retirada estimada. En cada ventana hay 13 zonas centrales, 114 puntos intermedios, ocho del anillo y 15 de falange. Se usan 96 descriptores ópticos previos, 37 estimaciones del lector 83, 39 cambios RGB corregidos por periferia y seis componentes de reposo. En los restauradores sin memoria el color no depende de los 37 descriptores previos. El reloj sí puede consultarlos. La predicción es retrospectiva y una nueva lectura se anuncia a los 9,9 s del inicio estimado.

Las 1.526 columnas de supervisión contienen estado, fecha, clase, enlaces entre variantes, intervención, déficit y cambios de color bajo luz fija. Ninguna forma parte de la matriz de 178 entradas del predictor. Los pares se construyen dentro de la misma mano. Los primeros dos ciclos usan 2.671 perfiles de 84–87 y del banco simétrico anterior. Se excluyen las dos tomas contradictorias que tenían idénticos fotogramas. Los tres ciclos siguientes agregan 89–92 hasta 5.052 perfiles. El 88 elige pesos y los ciclos 93–95 se usan para calibrar. Todos esos datos, incluso los exámenes históricos, pasan a ser desarrollo. No se usa la reserva 2.1.5 ni el video personal.

Los nuevos exámenes proceden de [336 manos separadas por semilla](simulador/README.md) y de 96 manos adicionales en un diseño factorial. Los pares con y sin rebote comparten T90. Los controles incluyen detenciones, nulos, actividad sin cruce en diez segundos, destellos y una falsa recuperación cromática sobre una detención. Los intervalos descriptivos se estiman con 10.000 remuestreos por mano. En la serie de desarrollo cada lote puede motivar el siguiente cambio. El candidato que llega a la confirmación queda fijado con los cinco resultados antes de comparar 101 y el reto. Las comparaciones posteriores no se usan para elegir un suplente.

## Cómo leer el resultado

Un acierto requiere que el tiempo se anuncie después del cruce simulado y se desvíe menos de 0,50 s. Una abstención no es un falso. Anunciar antes del cruce o en un control sí lo es. Se mantienen por separado cobertura, aciertos, proporción de aciertos entre cifras válidas y error medio absoluto. Se controla cada video en el que aparece un falso, también frente a 82B. La decisión se rige por el [protocolo previo](Protocolo.md). Los 13 centros comparten una geometría de referencia. No se ha demostrado su correspondencia anatómica exacta en pacientes.

## Reproducción

El paquete incluye el panel HTML, ejemplos, redes, auditoría y tablas. El verificador de resultados requiere únicamente Python estándar. Las funciones de inferencia y de entrenamiento requieren además el repositorio de Capilar con sus versiones anteriores y dependencias. En el directorio Research/Ciclos96 del repositorio se puede ejecutar lo siguiente con el entorno de investigación local.

```sh
python3 -B verificar.py
python3 -B auditoria/pruebas.py
. ./entorno.sh
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
"$P" -B pruebas96.py
"$P" -B permutar97.py
"$P" -B lector96.py --ciclo 97 --color cambio97.csv r101/muestra0-0.mp4
```

El lector local mantiene 85 como referencia predeterminada. Se selecciona la versión experimental con la opción de ciclo. El CSV de color se crea en un archivo nuevo y registra cambios RGB estimados sobre el reposo, junto al déficit previsto. Si no se obtuvo un perfil no se genera una curva. Un archivo de color puede existir aunque no se haya admitido un tiempo.

La reconstrucción completa de los bancos requiere los MP4 y perfiles históricos del entorno de investigación. Los generadores, sellos y comprobaciones se incluyen en simulador y reto. Los scripts banco96.py, fabricar96.py y ensayar96.py preparan la entrada de entrenamiento y las pruebas locales. Para 98–100 se usa el argumento adicional ampliar. La [guía de réplica](nube/README.md) explica la verificación sin conexión y el coste potencial de reentrenar. Para evitar sobrescribir sellos, repetir en una copia separada. La reproducción de cada lector ya entrenado se hace con ciclo96.py K evaluate. Los resultados por lote, la prueba de color y las relecturas individuales se publican por separado.
