# Capilar 218 · ¿Se conservó información suficiente para distinguir una recuperación?

La pregunta es si una sola película permite advertir que la compresión podría ocultar un cambio de color. En una simulación se puede comprobar qué habría ocurrido si la misma recuperación se hubiese detenido. Esa segunda toma se utiliza solo al evaluar la advertencia. El lector de T90 conserva sus decisiones.

## Qué calcula la aplicación experimental

El [indicador](indicador218.py) calcula en una sola película qué proporción de bloques cálidos conserva casi la misma cromaticidad durante 125, 250 y 500 ms. Promedia las tres proporciones. Emite una advertencia exploratoria desde 0,5 y devuelve un resultado indeterminado si faltan imágenes o bloques elegibles. El [protocolo](Protocolo.md) fija las escalas, la regla y el contraste antes de puntuar ambas series, en el commit `983ca2d`.

La función `evaluar(frames, fps)` recibe fotogramas BGR de ocho bits y una cadencia constante. `pelicula(path)` adapta los MP4 al mismo formato. El código que calcula el indicador no recibe el tiempo de referencia, la compresión declarada, los nombres de archivo o el gemelo. Se guardan los numeradores y denominadores de las tres escalas para reconstruir cada puntaje.

## Bancos y referencia

- El [banco anterior](../../Ciclos210/frontera/README.md) aporta 64 manos y 768 MP4. Ya se conocían los resultados de igualdad de píxeles cuando se diseñó la pregunta.
- El [nuevo banco](frontera218.py) incorpora 32 manos y 384 MP4. Sus semillas son 12000001–12000032. Cada combinación de dos cámaras, dos contrastes y cuatro condiciones ópticas aporta una mano por mitad del intervalo de 1 a 8 segundos. En conjunto se cubren 32 subintervalos iguales con un T90 continuo aleatorio por subintervalo.

Cada mano tiene una recuperación libre y detenciones al 85 %, 88,5 % y 89,8 %. Se conserva la misma anatomía, calendario de luz, movimiento, cámara y retirada. El renderizado envía cada secuencia RGB una sola vez a FFmpeg. Se codifica simultáneamente con el CRF nativo, 17 y 35. Estas películas se denominan nativa, fina y fuerte. Las sumas del flujo RGB y de los MP4 permiten auditar las correspondencias. La serie fuerte es una prueba extrema de compresión en imágenes pequeñas. El modelo de cámara y el de tejido siguen perteneciendo a la misma familia de simuladores.

La [auditoría](auditar218.py) comprueba los tiempos continuos de referencia en el campo de 13 zonas, la igualdad local hasta la bifurcación, los límites de cada control y el primer cuadro con alguna diferencia de píxeles. El [resumen](Integridad.json) y las [escenas](Escenas.json) cubren todas las tomas. Los perfiles de registro se vinculan al MP4 mediante su SHA-256. Si una toma nativa coincide con una fina en metadatos, clave y todos los bytes, se reutiliza su perfil mediante la comprobación de identidad del banco anterior.

## Interpretación del contraste

Se toma el puntaje de la recuperación libre, se emite la advertencia y solo después se compara la secuencia con sus tres controles. Una pérdida significa que al menos un control conserva todos los píxeles idénticos hasta el plazo indicado. El objetivo primario es T90 más 250 ms. Los otros plazos son secundarios. Se cuenta una observación por mano y codificación, sin filtrar pérdidas de seguimiento o geometría. Una sola diferencia de píxel puede bastar para descartar la igualdad exacta sin hacer medible el relleno.

La sensibilidad indica qué proporción de esas pérdidas marca el indicador. La especificidad indica qué proporción de tomas ya diferenciables queda sin advertencia. El área ROC mide cuántas veces una pérdida recibe un puntaje mayor que una toma diferenciable, concediendo medio punto al empate. El intervalo descriptivo usa los percentiles 2,5 y 97,5 de 2.000 remuestreos de manos, manteniendo juntas sus tres codificaciones. Los remuestreos sin ambas clases se excluyen solo del cálculo del área y se indica cuántos tienen ambas. El resultado combinado puede reflejar diferencias entre codificaciones. Para conocer la utilidad adicional importan los resultados dentro de cada serie.

## Rendimiento del indicador

La regla marcó 8 de las 9 pérdidas del banco nuevo. También emitió 33 advertencias entre las 87 tomas que ya presentaban alguna diferencia de píxel. **Solo 8 de las 41 advertencias correspondían a pérdida exacta de información según este criterio.** La regla se mantiene como diagnóstico experimental. Usarla para rechazar automáticamente una película sacrificaría muchas tomas.

| Banco y codificación | Pérdidas advertidas | Advertencias falsas | Especificidad | Área ROC e intervalo de remuestreo |
|---|---:|---:|---:|---:|
| Anterior, tres series | 22/24 | 64/168 | 61,9 % | 0,910 (0,843–0,962) |
| Anterior, fuerte | 18/20 | 19/44 | 56,8 % | 0,789 (0,661–0,906) |
| Nuevo, tres series | 8/9 | 33/87 | 62,1 % | 0,851 (0,743–0,945) |
| Nuevo, fuerte | 8/9 | 12/23 | 47,8 % | 0,749 (0,563–0,914) |

Todas las pérdidas del banco nuevo a 250 ms ocurrieron en la compresión fuerte. En nativa se emitieron 14 alertas en 32 tomas y en fina 7 en 32, todas falsas bajo esta definición. En estas dos series faltó la clase con pérdida para calcular el área. Una parte de la discriminación conjunta proviene de comparar codificaciones. Dentro de la serie fuerte se conserva cierta ordenación, con incertidumbre amplia. Los falsos avisos de esta tabla son errores del indicador de retención cromática. No se evaluaron falsos positivos de T90 en este estudio.

| Espera desde el T90 | Manos nuevas con historial idéntico a algún control en nativa | Fina | Fuerte |
|---|---:|---:|---:|
| 0 s | 17/32 | 12/32 | 29/32 |
| 125 ms | 2/32 | 0/32 | 17/32 |
| 250 ms | 0/32 | 0/32 | 9/32 |
| 500 ms | 0/32 | 0/32 | 3/32 |
| 1 s | 0/32 | 0/32 | 2/32 |
| 2 s | 0/32 | 0/32 | 0/32 |

La desaparición de las igualdades exactas a dos segundos en este banco no establece una espera suficiente para medir el T90. En el banco anterior cuatro recuperaciones con compresión fuerte seguían siendo idénticas a algún control al terminar la película.

### Patrón exploratorio de errores

Tras calcular el contraste principal se desglosaron los errores por perturbación. En los dos bancos, las tres pérdidas omitidas a 250 ms coincidieron con movimiento de cámara y compresión fuerte. En cambio, 30 de las 33 alertas falsas nuevas y 59 de las 64 anteriores correspondieron a cámara quieta, con o sin foco móvil. Este patrón es compatible con que el movimiento genere cambios en bloques fijos de la imagen aun cuando no se distinga el tejido. En una ronda futura convendría comparar esos bloques con regiones seguidas sobre el mismo tejido y comprobar que la interpolación del seguimiento no introduzca cambios artificiales.

### Integridad y fuentes de cálculo

La auditoría de 576 pares del banco nuevo no detectó cambios anteriores a la separación física de las trayectorias. Hubo 128 flujos RGB distintos y 361 MP4 con suma distinta. Se obtuvo perfil para las 128 tomas nativas, las 128 finas y 120 de las 128 fuertes. Las pérdidas por seguimiento de la serie fuerte corresponden a dos manos completas. El indicador de píxeles se calculó en todas las películas, incluidas las ocho sin perfil.

| Banco | Conteos por película | Resultados por plazo | Errores por perturbación |
|---|---|---|---|
| 64 manos | [Conteos](Conteos210.json) | [Resultados](Resultados210.json) | [Exploración](Exploratorio210.json) |
| 32 manos | [Conteos](Conteos216.json) | [Resultados](Resultados216.json) | [Exploración](Exploratorio216.json) |

## Reproducir

Desde `Research/Ciclos216/frontera`, con los recursos del simulador local, pesos previos, videos del banco 210 y FFmpeg disponibles.

```sh
. ./entorno.sh
"$P" -B -m unittest test_218
nice -n 10 "$P" -B frontera218.py
nice -n 10 "$P" -B auditar218.py
nice -n 10 "$P" -B puntuar218.py
"$P" -B resultados218.py --publicar
```

El generador funciona con tres trabajadores. Para ocupar hasta cinco al calcular perfiles se ejecutó en paralelo `nice -n 10 "$P" -B apoyo218.py 0` después de publicarse los manifiestos, seguido por `nice -n 10 "$P" -B apoyo218.py 1` al terminar el primer lote. Estas órdenes opcionales solo adelantan trabajo pendiente. La puntuación usa cinco trabajadores una vez finalizada la extracción.

Los MP4 y registros quedan en los grupos `frontera`, `fina` y `fuerte` dentro de `build/ciclos216`. Con los archivos JSON publicados y NumPy se pueden recalcular los puntajes, las tablas y los intervalos sin acceder a los videos ni a los pesos del modelo.

```sh
"$P" -B resultados218.py
```

El [programa de puntuación](puntuar218.py) solo enumera MP4 y evalúa cada uno por separado. El [análisis](resultados218.py) reúne los resultados después. Los conteos siguen el orden de cada mano en las escenas y las posiciones 0, 1, 2 y 3. Los archivos de resultados usan `afterMs=250` para el criterio principal y un valor nulo para el video completo.

El indicador se calcula después de observar la película, incluidos cuadros posteriores al plazo estudiado. Este análisis no demuestra capacidad de alerta en directo ni validez clínica. Puede haber retención cromática por quietud real, o cambios por ruido, luz o desplazamiento. Una película con baja retención puede carecer de información fisiológica útil.
