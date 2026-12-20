# Intervenciones ópticas de Capilar 114

Estos retos evalúan un modelo fijado de antemano con 144 manos nuevas. Conservan la misma familia de simulación que el desarrollo. Su propósito es comparar condiciones de captura dentro de cada mano. La transferencia a videos reales requiere evidencia independiente.

## Luz y movimiento

Las semillas 5400001–5400096 producen 768 MP4 a 30 Hz. Cada mano tiene cuatro parejas. Dentro de cada pareja, el primer video contiene una recuperación y el segundo una detención. La intervención se aplica por igual a ambos desenlaces.

| Índices | Condición |
|---|---|
| 0, 1 | Referencia sin intervención añadida |
| 2, 3 | Foco móvil |
| 4, 5 | Movimiento de cámara |
| 6, 7 | Foco y movimiento |

Se cruzan dos familias de cámara y dos grupos de contraste con cuatro intervalos de T90 gemelo delimitados por 1,30, 4, 6, 8 y 9,50 s. Hay seis manos por combinación. El diseño conserva el [procedimiento físico de la serie 90](../../Ciclos90/reto/README.md). En el grupo aumentado, la intensidad del contraste está ligada al tercio de cada intervalo. Las comparaciones entre duraciones pueden incluir un efecto del contraste.

El auditor decodifica las películas y comprueba los prefijos que deben permanecer idénticos. En cada mano calcula la variación de intensidad bajo el foco y el efecto de la transformación geométrica programada sobre el error de alineación. Los pares con desenlaces latentes diferentes que llegan a ser indistinguibles en imagen se conservan.

## Deriva cromática simétrica

Las semillas 5300001–5300048 producen 192 MP4. El [diseño](Deriva.md) cruza recuperación y detención con presencia o ausencia de la misma deriva cromática local. La deriva está cerca del cruce de la recuperación gemela. El desafío examina esa situación específica y deja fuera otras distribuciones temporales del artefacto.

## Referencia física

Se conserva la [definición del color de la serie 102](../../Ciclos102/reto/README.md#objetivo-de-color). Cada archivo de `build/ciclos114/luz` contiene los objetivos sintéticos de una misma superficie material en trece regiones espaciales, con respuesta de cámara fija y sin reflejos especulares ni cambios de exposición. El reposo está en `rest`. Cada trayectoria tiene 38 instantes de 0,50 a 9,75 s, separados por 0,25 s.

- `canonical` y `rgbCanonical` usan el origen verdadero de la retirada en la escena. El cálculo se puede repetir sin películas ni perfiles.
- `d` y `rgb` se desplazan al origen estimado por la segmentación. Con `valid` falso son ceros de almacenamiento que hay que excluir al calcular errores de color.
- `keys` comprueba la alineación de las filas. Los identificadores, orígenes verdaderos y trayectorias de referencia se reservan para supervisión y auditoría.

La referencia de color modela la reflectancia difusa del simulador. El T90 se define en la curva de déficit y su cruce de 0,10. La coherencia entre ambas construcciones depende de la ley de tejido programada.

## Reproducción

Después de generar el [lote principal](../simulador/README.md), desde esta carpeta con la misma ruta de Python en P, ejecutar los siguientes comandos.

```sh
. ./entorno.sh
"$P" -Bu deriva114.py
"$P" -B cierreDeriva114.py
"$P" -Bu generar114.py --workers 8
"$P" -Bu luz114.py --workers 2 119
"$P" -B reconstruir114.py
"$P" -B reconstruirDeriva114.py
"$P" -B probar_color114.py
```

Para dividir el trabajo factorial, `--inicio` y `--fin` delimitan los índices de mano desde cero, con extremo superior excluido. Los rangos se procesan una sola vez y sin solapamiento. El cierre requiere que existan las 96 auditorías por mano. Al generar el intervalo completo, el cierre es automático. Si se divide, ejecutar tras completar todos los procesos el comando siguiente.

```sh
"$P" -B -c 'from cierre114 import seal; seal(2)'
```

Las carpetas `build/ciclos114/estres` y `build/ciclos114/deriva` contienen el manifiesto `reto.json`, los MP4 en `reto/clips`, las observaciones en `raw`, el informe `intervencion.json` y el sello `ready.json`. Los [sellos del factorial](Sello.json) y [de deriva](SelloDeriva.json) se contrastan en la [auditoría conjunta](../simulador/IntegridadGlobal.json).

Las reconstrucciones [principal y factorial](reproducibilidad.json) y [de deriva](reproducibilidadDeriva.json) bloquean la apertura de películas, perfiles y registros del lector. Repiten las escenas para comprobar la igualdad de claves, reposo y trayectorias canónicas. El [control adicional](verificar.json) confronta la integración agrupada y el cálculo directo por píxel en una muestra de cuatro manos del lote principal.


## Precisión de la referencia del simulador

Se integraron directamente los píxeles de las trece regiones en cuatro manos del lote 119. Entre 14.040 valores de canal, el mayor error frente a la integración agrupada fue inferior a 0,000008 niveles sobre 255. El desplazamiento máximo entre las posiciones teóricas de cada región y las obtenidas por integración fue menor de 0,000004 píxeles. Estas tolerancias describen la consistencia numérica del generador sintético. La medición del T90 exige otras pruebas.

En las 96 manos de estrés, las 384 parejas de recuperación y detención fueron distinguibles tras codificar. Ninguna se separó antes de lo previsto. La comprobación de intervención detectó el foco y la mejora de alineación al corregir el movimiento en las 384 comparaciones correspondientes. En deriva también fueron distinguibles las 96 parejas ópticas y las 96 parejas de recuperación y detención. El banco incluye 22 manos con guante en deriva y 46 en estrés.
