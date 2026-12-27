# Capilar para iPhone · Pruebas de la presentación móvil

El motor de cálculo es el de Pulpejo 2.1.16. Usa el primer movimiento de retirada como origen y el cruce observado del 90 % para la cifra principal. Las pruebas que siguen estudian la presentación en pantalla y la reproducibilidad. No establecen exactitud clínica.

## Destello conocido y costo de la protección

En la [primera prueba en el simulador de iPhone](https://github.com/DanielOpazoD/Capilar/actions/runs/49614193651), el MP4 de un reflejo generó un falso T90 de 2,056 s. Falló el doble aviso. La protección de [76a4dea](https://github.com/DanielOpazoD/Capilar/commit/76a4dea) se definió después de ese hallazgo. Bloquea la presentación y la exportación si el motor propone una cifra y se cumple al menos una de estas condiciones.

* El clasificador de color advierte posible reflejo.
* Hubo compensación de luz y tres o cuatro zonas siguen mostrando un patrón de reflejo.

En los demás casos se conserva la presentación y sus advertencias. Una lectura que ya era solo un intervalo todavía puede ser falsa. Este cambio experimental se limita a iPhone. El estudio anterior sobre el [doble aviso](../Cifras17/Luz.md) no justificó cambiar el Mac. La relación entre compensación y aviso apareció durante el desarrollo, por lo que esta comparación retrospectiva puede sobreestimar el beneficio.

Se aplicó la regla a los registros de las [cinco series generales](../Cifras17/README.md) en el Mac y se volvieron a procesar con el código móvil los dos videos afectados. En réplica 0494 se pierde un acierto de 8,24 s con guante. En cierre 0554 se pierde el falso positivo ya conocido. Se incluye toda lectura sobre un control como falso positivo, aunque se presente solo como intervalo.

| Resultado anterior sobre los mismos píxeles del Mac | Motor original | Con protección móvil |
|---|---:|---:|
| Recuperaciones con lectura | 901/2.400 | 900/2.400 |
| De ellas con cifra | 66 | 65 |
| Cifras dentro del margen técnico | 52/66 | 51/65 |
| Controles con lectura falsa | 5/1.200 | 4/1.200 |
| De ellos con cifra falsa | 1 | 0 |

## Nuevo lote de 800 videos

Tras fijar el filtro se generaron 800 escenas sintéticas con semillas distintas de las del trabajo anterior. Se usó el diseño general del simulador con semilla inicial 3551000041. Incluye 480 recuperaciones, 240 controles sin recuperación y 80 cortes anticipados. El diseño combina cuatro curvas y diez tramos de duración, presión con y sin guante, dedos vecinos y variaciones de luz y movimiento. Cada video pasó por PhoneReading en el Mac local. Se comparó la salida del motor con la presentación móvil para esos mismos fotogramas. El teléfono físico, su cámara y el descodificador de iOS quedan fuera de este lote.

Se evalúan las cifras internas y redondeadas respecto del reloj visible de la escena. Ambas deben quedar dentro del mayor de 0,15 s y 5 % del tiempo de referencia. Las lecturas de los cortes tienen su propio denominador.

| Escenas nuevas | Videos | Con lectura | Solo intervalo | Cifra | Cifra en margen |
|---|---:|---:|---:|---:|---:|
| Recuperación | 480 | 171 (35,6 %) | 155 | 16 (3,3 %) | 13/16 |
| Con guante | 240 | 84 | 76 | 8 | 7/8 |
| Sin guante | 240 | 87 | 79 | 8 | 6/8 |
| Varios dedos | 240 | 86 | 79 | 7 | 6/7 |
| Control sin recuperación | 240 | 0 | 0 | 0 | — |
| Corte anticipado | 80 | 26 | 26 | 0 | — |

La tabla es idéntica para ambas presentaciones. La protección no se activó en este lote. No se observaron falsos positivos entre los 240 controles, pero ese resultado no demuestra que el riesgo sea nulo o que la protección reduzca el riesgo en otras escenas. Los grupos por guante y por número de dedos son subconjuntos de las 480 recuperaciones y se superponen.

Para reproducirlo en un Mac con Swift, Python, las dependencias del simulador y FFmpeg, ejecutar desde la raíz del repositorio completo, con un directorio de salida nuevo.

```bash
bash Research/CompararIOS/lote.sh build/prueba-iphone
```

El programa Swift del lote solo recibe rutas de los MP4. El programa Python coteja los identificadores y las etiquetas antes de resumir los resultados. Conserva las abstenciones en los denominadores. Los archivos de detalle se generan localmente. El ZIP para Xcode solo incluye las pruebas breves de regresión.

## Qué pasó al volver a comprimir los videos

Se recodificaron en el Mac los 16 videos de recuperación que habían obtenido una cifra. Los originales eran pequeños y ya estaban comprimidos. Se conservaron las dimensiones y se compararon las marcas de tiempo de todos los cuadros, con un máximo admitido inferior a 0,1 ms. Para el control sin pérdida se comprobó además el SHA-256 de los planos YUV de 8 bits obtenidos con FFmpeg. Las tres copias de cada escena están relacionadas y no aportan participantes ni controles nuevos.

| Variante de las 16 escenas | Cifra | Solo intervalo | Sin lectura | Diferencia máxima entre cifras emparejadas |
|---|---:|---:|---:|---:|
| Original | 16 | 0 | 0 | — |
| HEVC sin pérdida | 16 | 0 | 0 | 0,000 s |
| H.264 con pérdida | 7 | 7 | 2 | 0,197 s |
| HEVC con pérdida | 1 | 9 | 6 | 0,112 s en un único par |

Con HEVC sin pérdida se recuperaron las 16 cifras originales. En las dos variantes con pérdida empeoró la cobertura. En los seis rechazos de la copia HEVC, cuatro correspondieron a indicios de reflejo o sombra, uno a desacuerdo entre zonas y otro a una posible uña. La protección de presentación no se activó en esas copias. Las diferencias surgieron durante el análisis de las imágenes.

Son pruebas de sensibilidad de escenas seleccionadas porque ya daban una cifra. No estiman la cobertura general. Las configuraciones de compresión con pérdida no tienen calidad ni tasa de bits equiparadas. No cabe deducir que un códec sea superior ni extrapolar estas tasas a una toma directa en el teléfono. Conviene importar siempre el original y evitar conversiones intermedias.

Para repetir la prueba, después de ejecutar lote.sh, en la raíz del repositorio completo y con FFmpeg y FFprobe disponibles, ejecutar lo siguiente. La prueba usó FFmpeg 9.1 con libx264 y libx265.

```bash
script="$PWD/Research/CompararIOS/compresion.py"
cd build/prueba-iphone
python3 "$script"
```

## Prueba de la aplicación con el lector de iOS

La [ejecución de la versión 3535322](https://github.com/DanielOpazoD/Capilar/actions/runs/49617981508) incluye compilaciones sin firma de dispositivo con Xcode 16.4 y 26.6, capturas de la aplicación y pruebas de los ficheros temporales y de los resultados. Los simuladores de iPhone SE de tercera generación (iOS 26.2) y iPhone Air (iOS 26.5) dieron los mismos resultados. No se probó la versión mínima de iOS 17. El análisis sobre los mismos píxeles de referencia utiliza los modelos y código de la aplicación.

| Prueba | Mac local, cruce interno | Simulador, cruce interno | Presentación esperada según las pruebas de iOS |
|---|---:|---:|---|
| Ejemplo | 1,383 s | 1,377 s | 1,38 s e intervalo de 1,05 a 1,61 s con aviso local |
| Pulpejo | 1,777 s | 1,793 s | Solo intervalo de 1,59 a 2,09 s |
| Lento | 6,572 s | 6,528 s | Solo intervalo de 4,10 a 9,03 s |
| Patron | — | — | Sin medición |
| Destello | 2,062 s | 2,056 s | Sin medición y sin CSV por indicios de reflejo |

Los cinco casos cumplieron el criterio numérico con píxeles fijos. Al leer los MP4 con el sistema, las cuatro escenas con un cruce interno fallaron la equivalencia numérica estricta. La mayor diferencia en el simulador fue de 44 ms. El momento de retirada se mantuvo. La falta de equivalencia está registrada como fallo esperado en XCTest. Que el flujo de integración termine correctamente no significa que el MP4 produzca el mismo tiempo en todos los dispositivos.

En Destello se activaron los cuatro sectores de reflejo y la compensación de luz tanto en el Mac como en el simulador. El modelo de color dejó de advertir del reflejo al descodificar el MP4 en el simulador. La protección móvil siguió bloqueando la presentación. La prueba de cámara, memoria, tiempo de análisis y variación de color en teléfonos físicos sigue pendiente.

El registro del iPhone Air también mostró una espera entre hilos de distinta prioridad en Reader.swift al solicitar un cuadro. El bloque de fallo esperado de XCTest la agrupó con la discrepancia numérica. Es una advertencia de rendimiento distinta y permanece abierta. La prueba invocó directamente el lector, mientras que la aplicación lo ejecuta fuera del hilo de la interfaz. Hay que comprobar la fluidez en el teléfono real.
