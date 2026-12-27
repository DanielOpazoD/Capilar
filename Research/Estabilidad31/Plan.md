# Capilar 31 · Plan previo al examen

Se mantiene la definición de Daniel. El reloj arranca con el primer movimiento de retirada del dedo del operador sobre el pulpejo de la persona evaluada. Se estima el tiempo hasta el 90 % de recuperación. En la simulación se conoce cuándo queda 10 % del déficit programado. El objetivo es que el error absoluto de una cifra sea estrictamente menor de 0,50 s. La app instalada, el prototipo de iPhone y la reserva 2.1.5 permanecen intactos.

## Hipótesis y condiciones

El ruido de cámara y la forma del tramo inicial pueden ocultar diferencias reales en el final. Se comprobará si entrenar al reloj para que concuerde entre repeticiones, sin perder la respuesta a cambios tardíos reales, reduce la variabilidad y mejora los aciertos. Un reloj que siempre diera el mismo tiempo sería perfectamente repetible y poco informativo.

Se fija la admisión de 30, incluidas las abstenciones por seguimiento. Se reutilizará su lector congelado y se exigirá igualdad de la decisión en cada archivo. La cobertura y las falsas alarmas del ensayo principal quedarán iguales por construcción. Un control con cifra sigue siendo un falso positivo aunque cambie el valor. El resultado de cada archivo sólo puede usar sus píxeles y su reloj. Las claves de familia, de cámara, de ruido y la duración verdadera sirven exclusivamente para desarrollo y evaluación.

## Material y separación

* Se permiten los seis bancos de formación originales de 30 y 1.080 réplicas independientes de ruido de 180 familias de formación. Las 396 réplicas de 66 familias de Selección se reservan para elegir un modelo junto a las originales de Selección. Calibración de 30 queda para los intervalos. Los exámenes previos quedan fuera de todo ajuste.
* En el examen se reservan 3.480 archivos primarios de 420 familias nuevas. Se repetirán con otra semilla de ruido todas las condiciones de un tercio de esas familias, elegidas al azar antes de evaluar. Son 1.160 réplicas. Se verifican los identificadores, semillas, trayectorias, huellas de archivos y coincidencia de las condiciones que deben permanecer constantes.
* Se mantienen separados los 2.304 videos con recuperación, incluidos 1.144 de 6 s o más, y los 1.176 controles primarios sin recuperación. Las repeticiones nunca aumentan el denominador principal.

| Banco | Familias | Primarios | Señales | Lentas | Controles | Réplicas |
|---|---:|---:|---:|---:|---:|---:|
| Tiempos cruzados con luz | 96 | 960 | 768 | 384 | 192 | 320 |
| Inicio común, final diferente | 96 | 768 | 576 | 384 | 192 | 256 |
| Cámara y curvas diferentes | 72 | 720 | 576 | 288 | 144 | 240 |
| Habitual | 96 | 672 | 384 | 88 | 288 | 224 |
| Señuelos luminosos | 60 | 360 | 0 | 0 | 360 | 120 |

## Lectura de resultados

1. Comparación primaria emparejada con 30 mediante aciertos entre las 2.304 señales y entre las 1.144 lentas. Mostrar tanto la fracción sobre el total como entre las cifras. Separar el error absoluto medio, sesgo, intervalos, lecturas y casos perdidos.
2. Comparar en las mismas repeticiones admitidas el cambio absoluto mediano y su percentil 95. Informar cuántas parejas se pierden por seguimiento o decisión del detector. Comparar sensibilidad al cambio de duración verdadera dentro de escenas con inicio idéntico, distinguiendo con y sin foco.
3. Cuantificar incertidumbre por remuestreo emparejado de familias dentro de cada banco. Describir por separado duración, cámara, guante y presencia de vecinos. Las familias simuladas no representan una muestra de pacientes.
4. Fijar el estimador y sus umbrales en Git antes de puntuar los exámenes. El éxito conjunto requiere ganar aciertos en el total y en lentos, reducir el error absoluto medio, mejorar la repetibilidad sin comprimir la respuesta a cambios reales y conservar admisiones. Los resultados parciales e inciertos se conservan aunque no cumplan todo. Cualquier nuevo ajuste posterior requiere otro examen.

## Regla de comparación cerrada antes de elegir

El modelo testigo y el modelo pareado utilizan las mismas 8.015 trayectorias positivas de formación y las mismas 989 copias con seguimiento en ambos miembros. Se conserva la misma inicialización, el orden de familias y la secuencia de perturbaciones adicionales. La diferencia es la penalización por discrepar en el tiempo y en la distribución acumulada de las repeticiones. Se añade otro modelo pareado entrenado con cambios de ritmo comunes a toda la familia después de un instante variable. La fase inicial, la duración real y la alteración de ritmo se mantienen coherentes para la señal y la etiqueta de entrenamiento.

Se probará el promedio de los dos modelos pareados con pesos conjuntos de 25, 50, 75 y 100 % sobre el reloj anterior. Se ensayarán la combinación de media y área de supervivencia, la mediana y el promedio de mediana y centro de la región de mayor masa. La regla de Selección minimiza, dando igual peso a menores y mayores o iguales a seis segundos, la suma de error absoluto medio en segundos y fracción de errores de al menos medio segundo. Se suma un cuarto del cambio absoluto medio en las repeticiones y un décimo de su percentil 95. El testigo y el lector anterior permanecen como comparadores. Se publicarán sus resultados aun si ganan al candidato. En Calibración se elegirá una señal por familia admitida mediante una semilla fija para calibrar el radio del intervalo nominal del 90 %.

Las comparaciones de movimiento de reloj entre tiempos diferentes se harán en los extremos de cada trío de inicio común con la misma iluminación. Se medirá la pendiente sin término constante de la diferencia estimada respecto de la verdadera, tanto con foco como sin foco. Se informa una pendiente conjunta y sus intervalos. También se informará el porcentaje de pares que cambia más que el percentil 95 del ruido del lector de referencia en el mismo sentido que el tiempo verdadero.

## Revisión de Fable 5.2 y extensión previa a puntuar

Fable revisó el diseño y el código con esfuerzo máximo mientras se ejecutaban las tareas de simulación y entrenamiento. Señaló que la mediana de los últimos 1,4 s puede fijar un cero prematuro. Propuso contrastar esta hipótesis y medir el ruido en relación con la sensibilidad a cambios reales. Se mantiene cerrado el primer contraste. Se añade el percentil 95 de los cambios por ruido dividido por la pendiente en inicio común, indicando que resulta inestable si la pendiente se acerca a cero.

El diagnóstico en 522 lecturas del banco de Selección de 30 estimó la diferencia temporal que produciría usar como reposo el déficit verdadero de la ventana final. En 114 tiempos de 8 s o más, el sesgo aparente medio fue de −1,32 s y el de 30 fue de −1,45 s. Al ajustar el error de 30 por T90 lineal y por ese desplazamiento, el coeficiente de este último fue 1,18 (intervalo del 95 % de 1,04 a 1,35). Es una asociación y puede estar confundida por la forma de la recuperación. El diagnóstico se ejecutó después del entrenamiento inicial y antes de abrir el examen, sin intervenir en la selección.

Se añade una prueba independiente de 120 familias, diez archivos por familia, 24 s de observación después de la retirada. En cada MP4 se compara usar 14 s o 24 s para estimar el color final. El inicio, la geometría, el detector de 30 y las observaciones tempranas se fijan con la primera parte. Las últimas muestras sólo deben cambiar la referencia de color. Si no hay un final largo utilizable, se retiene la estimación corta y se contabiliza el caso. Se considera que esta intervención supera el criterio de Fable si el sesgo absoluto medio del reloj de 31 con referencia larga entre los T90 de 8 s o más baja a menos de la mitad del de 30 con referencia corta. También se requiere comparar 31 contra sí mismo y 30 contra sí mismo. Este contraste aísla la referencia final y no añade un lector entrenado con 24 s. Se mantiene la definición de T90.
