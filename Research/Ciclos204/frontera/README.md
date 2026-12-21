# Capilar 204 · ¿Qué puede distinguir la cámara cerca del 90 %?

Para cada mano simulada se conserva la escena, incluida la retirada del operador. Una toma permite que el color se recupere. Las otras tres congelan la misma trayectoria a distinta distancia del 90 %. Comparar los píxeles permite separar dos preguntas. ¿Había información para distinguir las trayectorias en ese instante? ¿Supo aprovecharla el lector? Este banco examina la primera pregunta antes de evaluar ningún candidato nuevo.

## Diseño

Las semillas 11200001–11200064 generan 64 manos y 256 tomas de 30 fotogramas por segundo, con diez segundos posteriores a la retirada. Hay dos cámaras simuladas, contraste tisular de 1 o 3,25 con exposición fija de 1, y cuatro condiciones de la escena. Son fondo sin perturbación añadida, foco móvil, movimiento de cámara y ambos efectos. Cada combinación tiene cuatro manos, una por cuartil del intervalo de 1 a 8 segundos. En conjunto, los 64 tiempos se reparten entre otras tantas subdivisiones iguales con un valor continuo por subdivisión. El rango obtenido fue de 1,089 a 7,925 s. Se usaron 20 curvas simples, 27 dobles y 17 con pausa. Los cuatro videos de cada mano comparten la misma forma de curva.

| Posición | Trayectoria | Déficit fijado | T90 de referencia |
|---:|---|---:|---|
| 0 | Recuperación libre | Sin detención | Tiempo continuo programado |
| 1 | Detención en el 85 % | 0,150 | Sin cruce |
| 2 | Detención en el 88,5 % | 0,115 | Sin cruce |
| 3 | Detención en el 89,8 % | 0,102 | Sin cruce |

El generador usa el campo de 13 zonas y el renderizador de `estres90`. Se pondera el déficit de cada zona por su masa de tejido. La escala temporal se resuelve en cada mano para obtener un déficit agregado de 0,10 en el T90. En los controles se interpolan los estados de las 13 zonas entre dos fotogramas hasta alcanzar el déficit de la tabla y se mantiene ese estado hasta el final. La iluminación y el movimiento continúan según el mismo programa. El valor de `ceiling` representa el déficit residual programado. En la posición 0, el cero desactiva la detención. Una recuperación libre puede conservar algo de déficit al terminar el video.

En el manifiesto, `T` vale `null` en los controles. La etiqueta heredada `case=lento` designa la trayectoria con cruce incluso para tiempos breves. Las claves, el orden de las tomas, las posiciones, los tiempos de referencia y los metadatos de simulación solo sirven para organizar la auditoría. La extracción de los perfiles recibe la ruta de cada MP4.

## Prueba de observabilidad

[Auditoría](auditar.py) · [Escenas](Escenas.json) · [Agregados](Integridad.json)

La auditoría comprueba el déficit a tiempo continuo, el primer cuadro tras el cruce, el mismo peso espacial y la igualdad de las 13 trayectorias locales antes de cada bifurcación. Comprueba además que las tres detenciones se sostengan con error absoluto inferior a 10⁻⁸ en el déficit. A continuación decodifica todos los cuadros de las cuatro versiones de cada mano. Para cada uno de los seis pares por mano guarda el primer índice de fotograma en que cambia cualquier píxel. Se exige que ese índice no se adelante al primer cambio del campo latente. La compresión puede retrasar u ocultar una diferencia. Un solo píxel distinto tampoco demuestra que el cambio sea reconocible de forma fiable.

En `Escenas.json`, los índices empiezan en cero. `k0` es el inicio de la retirada programada, `cross` el primer cuadro con déficit igual o inferior a 0,10 y `fork` la separación del control respecto de la curva libre. En `first` se indica el primer cambio entre dos posiciones. Por ejemplo, `03` compara la recuperación con la detención en el 89,8 %. Un valor nulo significa igualdad durante todo el video.

Para cada plazo se incluyen solo fotogramas fechados hasta T90 más el margen de espera. Si un control y la recuperación presentan exactamente el mismo historial de píxeles, cualquier lector determinista restringido a ese historial debe dar la misma respuesta en ambos. Con la exigencia de cero falsos positivos, todavía no puede afirmar el cruce en esa mano. `maxDetectableNoFP` cuenta las manos restantes sobre 64. Es una cota superior necesaria en esta muestra. Un lector retrospectivo que utiliza imágenes posteriores no está sujeto a esa misma cota.

## Resultados de la comparación cuadro a cuadro

| Espera desde el T90 exacto | Idénticos al control del 85 % | Idénticos al del 88,5 % | Idénticos al del 89,8 % | Máximo de cruces detectables sin falsos positivos |
|---|---:|---:|---:|---:|
| 0 s | 2 | 3 | 42 | 22/64 |
| 0,125 s | 2 | 3 | 10 | 54/64 |
| 0,25 s | 2 | 3 | 8 | 56/64 |
| 0,5 s | 1 | 1 | 2 | 62/64 |
| 1 s | 1 | 1 | 2 | 62/64 |
| 2 s | 1 | 1 | 1 | 63/64 |

Las tres columnas centrales pueden contar la misma mano. La cota de la última columna descuenta una sola vez cada mano con al menos un control indistinguible. Incluye las 64 manos antes del filtro de geometría. Los 240 perfiles obtenidos corresponden a 60 manos completas. Las otras cuatro quedaron fuera por geometría en las cuatro tomas.

**Un cuadro de diferencia cambia la pregunta.** A 30 cuadros por segundo, el primer cuadro que alcanza el 90 % puede llegar hasta 33,13 ms después del instante continuo en esta muestra. Si se incluye ese cuadro, quedan 21 de las 64 recuperaciones indistinguibles del control del 89,8 %. Al limitar el video al instante continuo de cruce, quedan 42. Comparar lectores exige fijar qué cuadros están disponibles además de la fecha que informan.

La auditoría no encontró diferencias visibles anteriores a la separación física en ninguno de los 384 pares. El error máximo en el déficit continuo al T90 fue de 1,14 × 10⁻¹³ o menos. El error en las detenciones quedó por debajo de 5 × 10⁻¹⁷.

Hay 254 sumas SHA-256 distintas en las 256 tomas. En la mano 11200033, con contraste base y sin perturbación añadida, los tres controles generaron archivos idénticos entre sí. La recuperación se distinguió de ellos por primera vez a los 9,9 s tras la retirada, 2,953 s después del T90 programado. Los controles se conservan para mostrar la pérdida de resolución al codificar el campo latente. Al cierre del video todas las recuperaciones diferían de sus controles en algún píxel.

## Reproducir

Desde `Research/Ciclos204/frontera`, en una copia completa del proyecto con los recursos del simulador, pesos anteriores, FFmpeg y entorno Python local disponibles.

```sh
. ./entorno.sh
"$P" -B frontera204.py
"$P" -B auditar.py
python3 -B verificar.py
```

La última orden permite recalcular los agregados de observabilidad con Python estándar y los dos JSON publicados. La primera ejecución completa genera `build/ciclos204/frontera/Manifiesto.json`, los videos en `reto/clips` y los perfiles en `registro` mediante `preparar_extra.process` del ciclo 192. Se usan hasta cuatro procesos trabajadores. La auditoría confirma la suma SHA-256 de cada video y su coincidencia con la registrada en el perfil. El recuento de perfiles disponibles no mide la cobertura de T90.

Son datos sintéticos con semillas nuevas, dentro de una familia de simulación ya utilizada. Las detenciones bruscas permiten controlar el punto de separación y simplifican el comportamiento del tejido. Las cuatro observaciones de cada mano están emparejadas. El tamaño de muestra para analizar variabilidad entre manos es 64. Esta prueba no demuestra validez clínica.
