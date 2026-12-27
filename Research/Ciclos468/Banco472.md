# Capilar 472 · Qué información sobre una recuperación lenta sobrevive a la compresión

El [banco anterior](../Ciclos462/Banco466.md) incluía manos con dedos vecinos y controles que se detenían antes del 90 %. En esta ronda se aumenta la frecuencia de vecinos que cambian de color, guantes, movimiento y detenciones muy próximas al corte. Se analiza qué diferencias entre una recuperación completa y una interrumpida son aún visibles en los píxeles. La referencia es la curva programada del tejido en el simulador. La transferencia al iPhone y la validez clínica quedan pendientes.

## Diseño previo a la lectura

| Partición | Semillas | Manos | 2 a <6 s | 6 a <7 s | 7 a <8 s | 8 a 8,5 s | Controles | Archivos |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Desarrollo | 31027019–31027026 | 8 | 1 | 2 | 3 | 2 | 16 | 72 |
| Examen | 31028033–31028056 | 24 | 3 | 6 | 9 | 6 | 48 | 216 |
| Réplica | 31029001–31029024 | 24 | 3 | 6 | 9 | 6 | 48 | 216 |

Las columnas temporales cuentan una recuperación por mano. Cada mano aporta además una detención al 89 o al 89,5 % y una escena sin blanqueamiento del objetivo. Las tres escenas se codifican en tres formatos cada una. Examen y réplica suman 432 archivos de 48 manos, con 108 recuperaciones de menos de 8 s (90 de 6 a menos de 8 s), 36 prolongadas de 8 a 8,5 s y 288 controles a partes iguales entre detenciones y ausencia de blanqueamiento. La unidad de remuestreo es la mano con sus nueve archivos juntos.

Dentro de cada bloque de ocho manos se equilibran por parejas cuatro factores binarios mediante columnas de Hadamard. Se alternan curvas de Hill y biexponenciales, contrastes de 1,1 y 2,65, iluminación estable y en descenso, y niveles 0 y 2 de `arm90` (conservación del movimiento original o adición de rotación, cambio de escala y deriva de cámara). La traslación adicional de cámara y el cambio de color del dedo vecino se activan cada uno en seis de ocho manos mediante la unión de dos columnas ortogonales. La traslación adicional usa el desplazamiento simulado multiplicado por 1,5 después de la retirada y acompaña siempre al nivel 2 de `arm90`. El diseño prioriza condiciones adversas y limita las atribuciones causales a un único factor.

Se seleccionaron rangos consecutivos de semillas a partir del primer indicador aleatorio del simulador para enriquecer los guantes. Se verificó que concuerda con el guante generado en cada escena. En las 48 manos reservadas hay 32 con guante, 36 con traslación adicional y 36 con cambio de color del vecino. En 27 coinciden guante y vecino, y en 22 coinciden las tres dificultades. La evolución del vecino es intencional y se mantiene en los controles. Nueve manos muestran tres dedos. Los índices 0, 1 y 2 del objetivo aparecen en 18, 29 y 1 manos respectivamente, lo que impide medir con precisión el rendimiento específico en el índice 2.

## Sensibilidad al nivel de recuperación

El reloj parte del comienzo de la retirada del operador. Se registran 301 valores a 30 Hz, incluido el instante inicial, hasta 10 segundos. Para cada nivel de 60 a 95 % en pasos de medio punto se toma el primer cuadro en que lo alcanza la media ponderada de 13 zonas. La serie interrumpida sigue esa misma media hasta el límite fijado, con tolerancia de 10⁻⁹. Hay 24 detenciones de cada tipo entre examen y réplica. La escena sin blanqueamiento carece de denominador de recuperación.

| Corte | Completas con cruce en 10 s | Detenidas con cruce | Diferencia media frente al T90 de las completas con ambos cruces |
|---|---:|---:|---:|
| 85 % | 48/48 | 48/48 | −1,422 s |
| 88,5 % | 48/48 | 48/48 | −0,497 s |
| 89 % | 48/48 | 48/48 | −0,335 s |
| 89,5 % | 48/48 | 24/48 | −0,164 s |
| 90 % | 48/48 | 0/48 | 0 s |
| 95 % | 21/48 | 0/48 | +2,286 s |

Se cuenta una vez cada episodio. Adelantar el corte al 88,5 % desplazaría la referencia casi medio segundo en promedio y reclasificaría las 48 detenciones por definición. El T95 queda censurado en 27 recuperaciones. El promedio de la última fila describe solo las 21 restantes. Para comparar lectores entre rondas se necesitan los mismos archivos y el mismo criterio de referencia.

## Qué conserva cada formato

Cada terna recibe los mismos cuadros RGB de ocho bits. Se verifica su huella antes de codificar y se compara la decodificación RGB sin pérdida con la entrada original. OpenCV recuperó exactamente los 81.990 cuadros de las 168 secuencias RGB. Los otros dos formatos emplean H.264 YUV 4:2:0 con CRF 18 o 28. Comparar ambos mantiene la misma conversión de color. Compararlos con RGB incorpora además el efecto del submuestreo y la conversión.

[Colisiones472.json](Colisiones472.json) registra la primera diferencia de cualquier píxel o canal BGR entre la recuperación y la detención de cada mano y formato. Se recorre desde el inicio del archivo hasta 15 cuadros después del T90 de la recuperación, inclusive. El campo `firstFrame` indica el primer cuadro distinto respecto a la retirada. Un valor nulo significa que la diferencia seguía sin aparecer al cerrar esa ventana. El campo `sameFile` compara por separado la huella SHA-256 del MP4 completo.

| Formato | Parejas | Iguales hasta T90 | Iguales hasta T90 + 0,5 s | MP4 idénticos |
|---|---:|---:|---:|---:|
| H.264 RGB sin pérdida | 48 | 0 | 0 | 0 |
| CRF 18 | 48 | 0 | 0 | 0 |
| CRF 28 | 48 | 16 | 5 | 1 |
| CRF 28, solo 6 a <8 s | 30 | 9 | 4 | 1 |

Ninguna de las 144 parejas muestra diferencias previas a la retirada. En CRF 28, 5 de 24 controles al 89 % y 11 de 24 al 89,5 % son indistinguibles de la recuperación hasta su T90. Para descubrir cuándo basta seguir observando, la prueba `test_late_frames` prolonga la comparación de las cinco parejas aún idénticas medio segundo después del cruce. La primera diferencia aparece 16, 18, 25 y 40 cuadros tras T90 en cuatro de ellas. La quinta sigue siendo idéntica hasta el final. Un píxel diferente puede deberse al codificador y por sí solo resulta insuficiente para confirmar el cambio del tejido.

Como análisis exploratorio, en CRF 28 persistió la igualdad hasta T90 en 15/24 manos con `arm90 = 0` y 1/24 con `arm90 = 2`, así como en 11/24 con contraste bajo y 5/24 con contraste alto. Las perturbaciones de cámara pueden favorecer que el codificador conserve diferencias entre cuadros y a la vez dificultar seguir el mismo tejido. Haría falta repetir cada escena con y sin esas perturbaciones para aislar su efecto. Estos datos no justifican mover la cámara al grabar.

La **mano 31029012** de réplica tiene un T90 de 6,267 s en la recuperación y se detiene al 89,5 % en el control. Las entradas RGB son distintas y los MP4 con CRF 28 son idénticos. Se conservan ambas etiquetas y ambos archivos en el denominador. Para un lector determinista que solo ve esos píxeles, la única forma de evitar una cifra en este control implica renunciar también a la cifra en esa recuperación. Los 504 archivos tienen 503 huellas SHA-256 distintas, 431 de ellas en los 432 de examen y réplica.

En las 48 parejas la mediana del retraso de la primera diferencia en CRF 28 frente al RGB conservado es de 3 cuadros (0,10 s). Al menos 8 retrasos alcanzan 15 cuadros (0,5 s). Para el cálculo conservador se usa T90 + 16 cuadros como límite inferior cuando el registro está censurado al cuadro T90 + 15. Este retraso mide el efecto del formato sobre la evidencia observable, independientemente del error de un algoritmo.

## Controles y reproducción

Se verificó la disyunción de semillas, identificadores, parejas y huellas de película, RGB de entrada e imagen previa a los cambios de cámara respecto de los bancos 460 y 466, incluidas las dos ampliaciones de 16 manos. Se obtuvieron matrices de observación para los 504 archivos. Los metadatos de `meta` documentan la verdad simulada. Los métodos `banco472.inputs(tag)` y `banco472.profiles(tag)` exponen las entradas para inferencia. Se reserva `banco472.read(tag)` para evaluar tras fijar el lector. La inferencia de cada caso debe excluir las etiquetas, la ubicación real del dedo, las curvas latentes y las películas emparejadas.

Desde `Research/Ciclos468`, con FFmpeg, las dependencias de los entornos anteriores, sus metadatos locales y las aserciones activas, se reproduce el banco con estos comandos.

```bash
source ./entorno.sh
CAP_RENDER=9 bash simular472.sh render
CAP_CPU=7 CAP_COLOR=2 bash simular472.sh capture
"$P" -Bu colisiones472.py
bash simular472.sh profiles
"$P" -B -m unittest pruebasBanco472
```

Los subcomandos de `simular472.sh` admiten las particiones `desarrollo`, `examen` y `replica`. En esta ejecución se solaparon fases entre particiones y se adelantó la extracción de fotos de réplica con la misma función y comprobación de huellas. Las cachés locales están en `build/ciclos468/banco`. Si cambia el generador, se requiere una carpeta de caché nueva. Distintas versiones del codificador o del decodificador pueden cambiar las huellas y la frecuencia de colisiones.
