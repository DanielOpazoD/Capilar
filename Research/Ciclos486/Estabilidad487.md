# Capilar 487 · ¿Se sostiene el cruce al retirar una parte del pulpejo?

[Estimador](estabilidad487.py) · [Pruebas sintéticas](pruebas487.py) · [Auditoría de desarrollo](evaluar487.py) · [Resultados](Resultados487.json)

## Qué se conserva

El tiempo cero sigue siendo el comienzo de la retirada estimada. Se recibe la superficie óptica de 468, corregida por 481 cuando corresponda. Se conservan exclusivamente celdas visibles durante los 19 instantes entre 0,5 y 9,5 s, con registro inicial válido y contraste inicial de al menos 2. Se exigen nueve celdas, dos dimensiones espaciales y al menos el 55 % del contraste total inicial. Una celda que se pierde en un momento se excluye de toda la trayectoria. Este panel fijo usa la disponibilidad futura de muestras y exige una lectura retrospectiva.

El plano de reposo se divide en dos mitades por la coordenada horizontal y cada mitad se divide por la vertical. Las cinco lecturas usan la superficie completa y la exclusión de cada uno de los cuatro sectores. Cada lectura mantiene su conjunto de celdas durante toda la toma. Se pondera por contraste inicial, se limita la influencia de las celdas más intensas y se recortan valores alejados de la mediana regional. Se repite el análisis de tiempo en cada lectura. Las curvas comparten tejido y errores de cámara, de modo que sus acuerdos son una comprobación de sensibilidad.

## Primer paso por el 90 %

La ganancia desde la observación a los 0,5 s hasta el contraste inicial se estima con los datos de los primeros 6,5 s del panel fijo. La familia de trayectorias de 475 permite inicio inmediato o latencia de 0,2 o 0,4 s con pesos previos de 0,60, 0,25 y 0,15. Esta preferencia por un inicio inmediato es una hipótesis de trabajo. Una exponencial normalizada por la primera muestra no identifica por sí sola la latencia. El ajuste con los 19 instantes compara continuidad y detención al 89 o 89,5 %.

Se interpola el primer cruce descendente del déficit del 10 %. Se conservan tanto el momento como los desacuerdos posteriores aunque la curva vuelva a cruzar. Se exige el primer segundo completo desde la primera muestra bajo el corte y ninguna vuelta posterior por encima del 11 % de déficit. Esta exigencia impide confirmar cruces cuya primera muestra útil sea posterior a 8,5 s. Una toma corta puede quedar sin confirmación.

El filtro examina también el acuerdo espacial al final, el ajuste frente a la alternativa de detención y la distancia entre el cruce observado y la mediana del ajuste. Para que `time` contenga una estimación se requiere corroboración en las cinco lecturas, coherencia de lado de 8 s, cambio del ajuste ≤0,4 s y desplazamiento del cruce interpolado ≤0,5 s al retirar cualquier sector. La cifra se refiere al T90 del ajuste. La categoría que se muestra y el tratamiento de los tiempos ≥8 s corresponden al decisor principal.

## Salida para el decisor

| Campo | Lectura |
|---|---|
| `first`, `coverage` | Número de celdas completas y fracción del contraste inicial que representan. |
| `prefix`, `gain`, `forecast` | Mediana del tiempo y ganancia del tramo hasta 6,5 s, y mediana del ajuste completo suponiendo continuidad. |
| `event`, `late`, `uncertainty` | Apoyo relativo a continuidad, peso de los T90 ≥8 s bajo continuidad y amplitud entre cuantiles 10 y 90 en segundos. |
| `crossing`, `sustained`, `retained` | Primer cruce interpolado, persistencia en la malla completa y número de exclusiones donde persiste. |
| `shift`, `flips`, `crossShift`, `crossFlips` | Mayor cambio de tiempo y cantidad de cambios de lado entre las exclusiones, separados para ajuste y cruce directo. `observed` cuenta exclusiones con algún cruce. |
| `rebound`, `overshoot` | Máximo déficit menos 0,10 en el segundo de seguimiento o en todo el tramo posterior, respectivamente. |
| `reversed`, `reversals` | Déficit posterior al primer cruce superior al 11 % en la malla completa y cantidad de exclusiones que presentan ese rebote. |
| `end`, `decline`, `agreement` | Déficit medio de los dos últimos instantes, descenso respecto a los dos anteriores y peso que apoya el cruce al final. |
| `veto` | Contradicción en la malla completa y al menos tres exclusiones. Incluye rebote, déficit persistente compatible con detención o caída de color que vuelve a alejarse del corte. |
| `kept`, `stable`, `time`, `score` | Exclusiones corroboradas, verificación completa, estimación auxiliar si la supera e índice de respaldo parcial. |

Los índices no están calibrados clínicamente. `score` puede ser positivo aunque la decisión quede pendiente. Un panel insuficiente deja los tiempos vacíos y el veto desactivado. El argumento opcional `samples` se admite por compatibilidad. Toda la inferencia usa la malla, sin recurrir a datos imputados por 482 ni a nombres, etiquetas o codificaciones.

## Qué mostró el banco histórico

Se analizaron 1.296 archivos de 144 manos simuladas de 484. Cada mano tiene una recuperación y dos controles en tres codificaciones. Las distintas codificaciones son observaciones relacionadas. Se revisaron expresamente los fallos previos para desarrollar los indicadores de rebote y los requisitos de estabilidad. Los resultados describen desarrollo retrospectivo.

En la banda de 7,5 a 8,5 s de las dos últimas series de 484, 96 de 144 videos disponían de un panel fijo suficiente. En 22 de esos 96 el ajuste cambió de lado al excluir algún sector. Entre los 74 con cruce interpolable en las cinco lecturas, 20 cambiaron de lado según el sector excluido. Un solo parche puede decidir la clasificación.

| Resultado en las dos últimas series | 484R | 487 aislado | 484R con veto de 487 |
|---|---:|---:|---:|
| Recuperaciones útiles en todos los tiempos | 38/192 | 9/192 | 34/192 |
| Falsos positivos en controles | 4/384 | 0/384 | 0/384 |
| Lado equivocado | 9 | 1 | 8 |
| Emisiones en la banda | 41/144 | 11/144 | 36/144 |
| Útiles en la banda | 25/144 | 6/144 | 22/144 |

Se considera útil una cifra en el lado correcto con error <0,5 s para los tiempos breves o una clasificación correcta de ≥8 s para los prolongados. También se contabiliza como falso positivo cualquier emisión previa al cruce real.

Los cuatro falsos positivos previos tenían una vuelta posterior a más del 11 % de déficit en el panel completo y al menos tres exclusiones. Tres pertenecían a la mano 31039009 y ya se distinguían durante el primer segundo después del cruce. En la mano 31039032, CRF 18, el primer segundo parecía consistente. Después llegó a quedar un déficit del 12,63 %, pese al apoyo relativo de 0,90 a la hipótesis de continuidad. Ese caso motivó examinar también el resto del registro.

El veto habría descartado asimismo cuatro resultados útiles. En las dos primeras series, donde 484R registraba cero falsos positivos, se habrían perdido dos de 36 resultados útiles. En el bloque original de desarrollo, el reloj aislado emitió 1,7 s en un control sin blanqueamiento y sin confirmación de contacto. El acuerdo espacial puede ser muy alto en tejido equivocado. Conviene contrastar por separado la identidad anatómica y reservar estos indicadores para corroborar o cuestionar otros lectores.

## Reproducción

Desde esta carpeta, las doce pruebas sintéticas requieren NumPy. La auditoría necesita OpenCV y las cachés históricas de 484 en `build/ciclos480`. Reconstruye las superficies corregidas y vuelve a generar el JSON.

```bash
source ./entorno.sh
"$P" -B pruebas487.py
"$P" -B evaluar487.py
```
