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
