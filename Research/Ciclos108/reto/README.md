# Intervenciones ópticas de Capilar 108

Estos retos evalúan un modelo fijado de antemano con 144 manos nuevas. Conservan la misma familia de simulación que el desarrollo. Su propósito es comparar condiciones de captura dentro de cada mano. La transferencia a videos reales requiere evidencia independiente.

## Luz y movimiento

Las semillas 5000001–5000096 producen 768 MP4 a 30 Hz. Cada mano tiene cuatro parejas. Dentro de cada pareja, el primer video contiene una recuperación y el segundo una detención. La intervención se aplica por igual a ambos desenlaces.

| Índices | Condición |
|---|---|
| 0, 1 | Referencia sin intervención añadida |
| 2, 3 | Foco móvil |
| 4, 5 | Movimiento de cámara |
| 6, 7 | Foco y movimiento |

Se cruzan dos familias de cámara y dos grupos de contraste con cuatro intervalos de T90 gemelo delimitados por 1,30, 4, 6, 8 y 9,50 s. Hay seis manos por combinación. El diseño conserva el [procedimiento físico de la serie 90](../../Ciclos90/reto/README.md). En el grupo aumentado, la intensidad del contraste está ligada al tercio de cada intervalo. Las comparaciones entre duraciones pueden incluir un efecto del contraste.

El auditor decodifica las películas y comprueba los prefijos que deben permanecer idénticos. En cada mano calcula la variación de intensidad bajo el foco y el efecto de la transformación geométrica programada sobre el error de alineación. Los pares con desenlaces latentes diferentes que llegan a ser indistinguibles en imagen se conservan.

## Deriva cromática simétrica

Las semillas 5100001–5100048 producen 192 MP4. El [diseño](Deriva.md) cruza recuperación y detención con presencia o ausencia de la misma deriva cromática local. La deriva está cerca del cruce de la recuperación gemela. El desafío examina esa situación específica y deja fuera otras distribuciones temporales del artefacto.

## Referencia física

Se conserva la [definición del color de la serie 102](../../Ciclos102/reto/README.md#objetivo-de-color). Cada archivo de `build/ciclos108/luz` contiene los objetivos sintéticos de una misma superficie material en trece regiones espaciales, con respuesta de cámara fija y sin reflejos especulares ni cambios de exposición. El reposo está en `rest`. Cada trayectoria tiene 38 instantes de 0,50 a 9,75 s, separados por 0,25 s.

- `canonical` y `rgbCanonical` usan el origen verdadero de la retirada en la escena. El cálculo se puede repetir sin películas ni perfiles.
- `d` y `rgb` se desplazan al origen estimado por la segmentación. Con `valid` falso son ceros de almacenamiento que hay que excluir al calcular errores de color.
- `keys` comprueba la alineación de las filas. Los identificadores, orígenes verdaderos y trayectorias de referencia se reservan para supervisión y auditoría.

La referencia de color modela la reflectancia difusa del simulador. El T90 se define en la curva de déficit y su cruce de 0,10. La coherencia entre ambas construcciones depende de la ley de tejido programada.

## Reproducción

Después de generar los [cuatro lotes principales](../simulador/README.md), desde esta carpeta con la misma ruta de Python en P, ejecutar los siguientes comandos.

```sh
. ./entorno.sh
"$P" -Bu deriva108.py
"$P" -B cierreDeriva108.py
"$P" -Bu generar108.py --workers 8
"$P" -Bu luz108.py --workers 2 109 110 111 113
"$P" -B reconstruir108.py
"$P" -B reconstruirDeriva108.py
"$P" -B probar_color108.py
```

Para dividir el trabajo factorial, `--inicio` y `--fin` delimitan los índices de mano desde cero, con extremo superior excluido. Los rangos se procesan una sola vez y sin solapamiento. El cierre requiere que existan las 96 auditorías por mano. Al generar el intervalo completo, el cierre es automático. Si se divide, ejecutar tras completar todos los procesos el comando siguiente.

```sh
"$P" -B -c 'from cierre108 import seal; seal(2)'
```

Las carpetas `build/ciclos108/estres` y `build/ciclos108/deriva` contienen el manifiesto `reto.json`, los MP4 en `reto/clips`, las observaciones en `raw`, el informe `intervencion.json` y el sello `ready.json`. Los [sellos del factorial](Sello.json) y [de deriva](SelloDeriva.json) se contrastan en la [auditoría conjunta](../simulador/IntegridadGlobal.json).

Las reconstrucciones [principal y factorial](reproducibilidad.json) y [de deriva](reproducibilidadDeriva.json) bloquean la apertura de películas, perfiles y registros del lector. Repiten las escenas para comprobar la igualdad de claves, reposo y trayectorias canónicas. El [control adicional](verificar.json) confronta la integración agrupada y el cálculo directo por píxel en una muestra de los dos primeros lotes de desarrollo.

## Comprobaciones de escena

En ocho manos de 109 y 110 se contrastaron 28.080 valores de canal del atlas con los cálculos sobre píxeles. La máxima diferencia de color fue menor de 0,00000802 unidades en la escala de 0 a 255. La discrepancia máxima de posición fue menor de 0,00000382 píxeles.

En las 48 manos de deriva se verificaron las doce celdas del diseño con cuatro manos cada una. La mitad de las manos tenía guante. Se observaron diferencias de imagen en las 96 parejas con y sin deriva, y en las 96 de recuperación y detención, siempre después del prefijo protegido. El hecho de que cambie la imagen no permite atribuir la causa del cambio.

En el factorial, los 384 contrastes de luz mostraron aumento local de intensidad y las 384 correcciones geométricas redujeron el error de alineación. Las seis reconstrucciones canónicas coincidieron con las referencias almacenadas al impedir el acceso a películas y perfiles. La prueba siguiente se ejecuta por separado y sí compara los MP4.

## Cuando el mismo MP4 admite dos desenlaces

En la mano 5000007, las variantes limpias 0 y 1 tienen desenlaces opuestos. El primer cierre se detuvo al detectar dos archivos idénticos. Se conservaron los dos originales. El cierre ahora permite la repetición únicamente si son gemelos de la misma mano e intervención, de desenlace opuesto, con identidad de bytes e indistinguibilidad confirmada al decodificar.

| Variable simulada | Recuperación | Detención |
|---|---:|---:|
| T90 | 9,473913 s | Sin cruce en 10 s |
| Déficit mínimo y final | 0,0919813 | 0,1023069 |
| Recuperación final | 90,8019 % | 89,7693 % |

[gemelos108.py](gemelos108.py) vuelve a generar el par en una carpeta temporal y registra cada matriz RGB entregada a FFmpeg. El inicio es el fotograma 161 y ambas trayectorias se separan en el 441, contando desde cero. Las entradas RGB difieren en los últimos 21 de 462 fotogramas, con una diferencia máxima de un nivel sobre 255 por canal. Tras la conversión a YUV420p y codificación con libx264 a CRF 27, los archivos son idénticos y reproducen el SHA-256 original. El experimento atribuye la pérdida de información al conjunto de conversión y codificación. El contraste posterior de compresión examina esta pérdida por etapas.

Un lector determinista que reciba solo este video tendrá que emitir la misma respuesta en las dos variantes. Si exige cero falsas emisiones, abstenerse en ambas es coherente. El [informe conjunto](../simulador/IntegridadGlobal.json) registra las claves, el SHA-256, el punto de separación, los extremos y el número de fotogramas diferentes antes de codificar. Esta observación procede de una única pareja sintética.
