# Capilar 594 · Transferencia a otro simulador

## Pregunta

¿Sigue siendo preciso el lector pasivo cuando la curva de recuperación, las sombras y la pérdida de color se generan con otras ecuaciones? El banco `externo` se construye en el Mac con `desafio594.py`. Conserva las coordenadas de las 13 zonas de interés y los ocho testigos, los tiempos y el formato de observación, sin invocar al generador del entrenamiento. Todo el material es sintético.

## Muestra

Se programaron 400 familias de ocho escenas entre las semillas 5 930 000 y 5 930 399. Hay 50 llegadas por franja de T90. Los límites en segundos son 1, 3, 5, 6, 6,5, 7, 7,5, 7,8 y 7,999. Por ello hay 250 llegadas entre 6 y 8 s. Cada franja contiene 25 tomas con poca luz y 25 con luz normal. El nivel de compresión varía cada 16 familias e incluye tres intensidades. La distribución sirve para examinar fallos y no estima la frecuencia de esos escenarios en pacientes.

Cada familia comparte reposo, textura basal, ángulo, deriva de luz, geometría y ruido. Solo se vuelve a generar una familia completa si falla la estabilidad del primer segundo de reposo. Este control aproxima las tolerancias de DirectSignal564 sobre diez observaciones. La app dispone de más muestras antes de reducir la frecuencia. La cobertura queda condicionada a un reposo estable.

| Escena | Mecanismo programado | Interpretación |
|---|---|---|
| llega | El tejido cruza el 90 % dentro de 8 s | 400 positivos |
| detenida | Se estabiliza entre 87 y 89,98 % | 400 controles ópticos |
| sombra | Gradiente local móvil con espectro parecido al tejido | 400 controles ópticos |
| extendida | Cambio luminoso que alcanza también los testigos | 400 controles ópticos |
| giro | Luz local acoplada al ángulo | 400 controles ópticos |
| mixta | Recuperación parcial enmascarada por un cambio de iluminación | 400 controles ópticos |
| pendiente | Cruce posterior al límite, entre 8,03 y 10,5 s | 400 posibles anticipaciones |
| copia | Se copia exactamente la observación de la llegada, con causa asignada distinta | 400 pruebas de identificabilidad |

El control de copia es deliberadamente extremo. En esa pareja, cualquier lector determinista que use solo color, textura y giro emitirá la misma salida, incluida la abstención. Una respuesta en un positivo implica una en su copia. Si se exige cero respuestas nuevas en estas copias, tampoco podrá haber nuevas respuestas en sus positivos. Se deben mostrar estos casos por separado además del total y verificar la identidad de decisiones por pareja. Las copias no permiten estimar la prevalencia de imitaciones perfectas en video real. Las comparaciones estadísticas deben agruparse por familia.

## Generación y lectura

El reloj arranca al comenzar la retirada. Se conservan 20 observaciones de reposo y 101 desde la retirada, a 10 Hz. El intervalo de 8 a 10 s permite confirmar retrospectivamente la observación. Se supone conocido el instante de retirada. No se simulan aquí la detección del dedo ni los periodos de oclusión. El basal se calcula en el primer segundo anterior a la compresión.

La fracción recuperada es `9 x^k / (1 + 9 x^k)`, con `x = t / T90` y `k` entre 1,28 y 3,10. Cruza el 90 % en el T90 continuo. El retardo local tiene media ponderada cero. Sobre esta señal se superponen el retorno mecánico de los pliegues, la inclinación, un velo brillante, fluctuaciones de iluminación, deriva cromática y ruido. Las sombras adversariales comparten la escala temporal de la llegada y una respuesta de color parecida.

La cámara sintética cuantiza la crominancia de las medias locales en pasos de 1/32, 1/8 o 1/4 de código e introduce persistencia de la observación anterior de 0, 8 o 22 %. No mezcla los datos a través de la oclusión. Es una aproximación para estudiar pérdida de información. Quedan por medir la respuesta de cada cámara y su procesado real.

La salida contiene cambios respecto al reposo de `22 ln(R/G)`, `22 ln(B/G)`, `22 ln(G)`, textura local relativa y dos componentes del giro integrado en grados. Al lector no le llegan el valor absoluto del color, el tiempo verdadero, la familia, la clase ni los canales virtuales de polarización.

## Auditoría reproducible

Con NumPy instalado, ejecutar desde esta carpeta.

```sh
. ./entorno.sh
"$P" -B pruebas594d.py
```

Las siete pruebas verifican el contrato y los cruces, la ausencia de diferencias de clase en el reposo y el giro, la igualdad de las copias en ambos lectores, la reproducibilidad, el reparto de perfiles, el anclaje, la independencia del prefijo frente a cambios posteriores a 8 s y las unidades de color. Se usan semillas separadas de los bancos de evaluación. No se consultan pesos ni predicciones.
