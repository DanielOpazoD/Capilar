# Banco pareado de captura 454

La pregunta del banco es cuánto cambia la observación de una misma escena al guardarla con compresión y qué diferencias quedan entre una recuperación completa y una interrupción cercana al corte. La referencia RGB representa el fotograma de 8 bits que entrega el simulador antes de la conversión a YUV. La captura del sensor, el procesado del iPhone, su resolución y los datos clínicos reales quedan fuera de esta comparación.

## Unidad experimental

Cada semilla genera una mano sintética con tres trayectorias y tres codificaciones por trayectoria. Para estimar variabilidad se deben mantener juntas las nueve películas de la mano. Se reutilizan el motor y las familias cinéticas de otros ciclos, con semillas nuevas. Examen y réplica proceden del mismo generador.

| Grupo | Manos | T90 < 6 s | 6 a < 7 s | 7 a < 8 s | 8 a 8,5 s | Controles | Películas |
|---|---:|---:|---:|---:|---:|---:|---:|
| Desarrollo | 16 | 2 | 4 | 6 | 4 | 32 | 144 |
| Examen | 24 | 3 | 6 | 9 | 6 | 48 | 216 |
| Réplica | 24 | 3 | 6 | 9 | 6 | 48 | 216 |

Los conteos de T90 y controles son por codificación. En examen y réplica hay 30 manos con cruce entre 6 y menos de 8 s, 12 con cruce a partir de 8 s y 96 controles por codificación. Una mano con T90 exactamente a los 8 s pertenece al último estrato. Para el desglose más fino se usan ocho estratos de tiempo definidos en cuadros en `banco454.FRAMES`.

- **Llega**. Primer cuadro desde el inicio de la retirada en que la recuperación media ponderada de 13 zonas alcanza el 90 %. Tiempo físico programado en la simulación a 30 fps, con observación hasta 10 s tras la retirada.
- **Detenida**. La misma recuperación se interrumpe simultáneamente en todas las zonas al llegar al 80, 85, 88, 89 o 89,5 % de media. Es un control negativo para el T90. Cambiar el corte a 88,5 % convertiría en positivos 24 de los 48 controles detenidos de examen y réplica por cada codificación.
- **Nula**. Sin déficit programado en el tejido objetivo. Carece de denominador para normalizar la recuperación. Puede haber operador, movimiento, luz variable y cambio de color en otro dedo.

Se asignan seis factores binarios mediante columnas ortogonales por bloques aleatorios de ocho manos. Son la cinética de Hill o biexponencial, el contraste del tejido, la caída adicional de luz, dos componentes de movimiento y el distractor. En cada grupo hay la mitad de manos por nivel de cada factor y por estrato de tiempo la diferencia es de una mano como máximo. La asignación entre manos permite explorar asociaciones y no determina el efecto individual de estos factores. El distractor introduce intencionadamente un cambio de color y brillo en un dedo sin presión en la mitad de las manos. En examen y réplica se simulan 25 manos con guante y 16 con tres dedos. Se desactiva el foco artificial localizado sobre el objetivo.

## Sensibilidad a la definición de recuperación

En las 30 manos de examen y réplica con T90 de 6 a menos de 8 s, el cruce del 88,5 % se adelanta una mediana de 0,517 s, con un rango de 0,333 a 0,667 s. En 13 de 30 manos queda a menos de 0,5 s del T90. Quince de los 30 controles interrumpidos emparejados alcanzan el 88,5 %. Los cálculos se obtienen restando `crossings["88.5"]` de `T` una vez por mano según la trayectoria latente. El resultado describe la definición del objetivo en el generador. El momento en que una persona percibe la recuperación requiere una medición diferente.

## Comparación por píxel

Los tres archivos por trayectoria reciben una secuencia idéntica, verificada por SHA-256. Se usa H.264 RGB sin pérdida con CRF 0 y H.264 YUV 4:2:0 con CRF 18 o 28. Las diferencias entre RGB y las otras dos variantes incluyen la transformación de color y el submuestreo. La comparación entre CRF 18 y 28 mantiene constante ese procesamiento.

Para cada pareja completa y detenida se descodifica cada cuadro. El primer cambio se identifica en cualquier canal y posición. `throughT90` y `throughHalf` cuentan las parejas sin diferencias hasta el T90 incluido y hasta 15 cuadros después incluido, respectivamente. `support` cuenta los píxeles con diferencia de al menos dos niveles en algún canal durante 15 cuadros a partir del cruce. Se registra como señal persistente que al menos 10 píxeles superen ese mínimo en al menos 8 cuadros. Es un indicador descriptivo de la escena completa. Los artefactos de codificación pueden propagar cambios a otras regiones. Esta prueba no identifica causalidad fisiológica, visibilidad humana ni precisión del modelo.

[La auditoría de píxeles](Pixeles454.json) incluye las 64 manos. El descodificador recuperó exactamente los 93 741 cuadros de las 192 secuencias RGB. La tabla resume las 48 manos de examen y réplica.

| Codificación | Idénticas hasta T90 | Hasta T90 + 0,5 s | Video completo | Superan el criterio de persistencia |
|---|---:|---:|---:|---:|
| RGB sin pérdida | 0/48 | 0/48 | 0/48 | 20/48 |
| YUV, CRF 18 | 0/48 | 0/48 | 0/48 | 48/48 |
| YUV, CRF 28 | 11/48 | 8/48 | 3/48 | 37/48 |

En las 30 manos de 6 a menos de 8 s, el CRF 28 dejó 9 pares idénticos hasta el T90, 7 hasta medio segundo después y 2 idénticos en el video completo. El RGB conservó alguna diferencia antes del T90 en los 30 pares, al igual que el CRF 18. En la comparación entre las 48 manos de examen y réplica, el CRF 18 retrasó la primera diferencia de 1 a 4 cuadros frente al RGB en 22 pares y conservó el instante en 26.

El indicador de persistencia favorece al CRF 18 frente al original RGB. Esto ilustra su limitación como criterio de calidad. La codificación puede convertir variaciones puntuales de un nivel en bloques de varios niveles e introducir diferencias en regiones vecinas. Una captura RGB conservada íntegramente puede contener señales débiles que este indicador descarta.

De los 576 archivos hay 572 huellas distintas. En las manos 31017014, 31018009 y 31018019 coinciden byte por byte el MP4 de una llegada y el de su interrupción a CRF 28. Hay una colisión de contenido adicional en desarrollo. Todas se conservan. Un lector determinista que solo recibe la película debe devolver lo mismo en ambos integrantes de cada pareja idéntica. No hay duplicaciones de video entre manos.

## Repetición

Desde `Research/Ciclos450` en el entorno histórico del proyecto, con FFmpeg y aserciones activas, se ejecutan las fases siguientes.

```bash
source ./entorno.sh
CAP_RENDER=6 bash simular454.sh render
CAP_DECODER=3 "$P" -B pixeles454.py
"$P" -B -m unittest pruebasBanco454
CAP_CPU=7 CAP_COLOR=2 bash simular454.sh capture
bash simular454.sh profiles
```

Las etapas de `simular454.sh` también aceptan como argumentos las particiones `desarrollo`, `examen` y `replica`. Los archivos intermedios se guardan en `build/ciclos450/banco`. Se generan las observaciones a partir de la película y su huella, manteniendo la ruta de lectura de 448. Las etiquetas y la identidad de la pareja detenida se adjuntan para evaluación. El lector estima la retirada a partir del video. Cambiar las versiones del codificador o descodificador puede cambiar las huellas y los indicadores. La auditoría de píxeles en esta ronda usa los tres canales de la imagen BGR entregada por OpenCV. La auditoría 444 usaba los planos YUV, con un criterio distinto de persistencia.
