# 675 · Qué ocurre cuando cambia la iluminación del mismo tejido

**El mayor obstáculo en estas simulaciones aparece antes de calcular el tiempo.** El lector 674 ajusta una cifra que ya fue aceptada por 663C. Si la iluminación altera la decisión de medir, ese ajuste temporal no se ejecuta. Se examinó esta decisión por separado, sin modificar ningún lector.

## Tres exposiciones de la misma familia

La [primera comparación](Deriva675.csv) es exploratoria. Se emparejaron las 3.072 familias históricas de los dos exámenes de 674 por identificador. Se exige que la recuperación programada y su origen coincidan entre exposiciones. Cada una tiene una llegada hasta 8 s, seis controles y un caso posterior a 8 s. Se excluyeron las simulaciones de luz nueva, que carecen de las tres exposiciones. La base conserva su iluminación propia. Al aplicar la deriva se añade un campo de color variable a los contrastes después de la retirada.

| Exposición | Cifras en 3.072 llegadas | Pérdidas frente a base | Ganancias | Falsas alarmas en 18.432 controles | Anticipaciones en 3.072 casos tardíos |
|---|---:|---:|---:|---:|---:|
| Base | 1.181 | — | — | 123 | 3 |
| Cambio de tono | 1.264 | 74 | 157 | 148 | 33 |
| Deriva | 366 | 844 | 29 | 47 | 0 |

La cobertura cae del 38,44 % al 11,91 % al añadir deriva. En el grupo general pasa de 657 a 219 cifras en 1.151 llegadas. Entre 7,5 y 8 s pasa de 147 a 37 en 768 llegadas. En las 337 llegadas aceptadas tanto en base como con deriva, la distancia media entre los tiempos de las dos exposiciones aumenta de 54,0 ms con 663C a 54,9 ms con 674. Esta distancia evalúa repetibilidad entre exposiciones. Es diferente del error frente al T90 programado.

Con deriva localizada en el centro se pierden 271 de 291 cifras de base. Con deriva periférica se pierden 284 de 310, lateral 153 de 282 y uniforme 136 de 298. Los perfiles corresponden a familias distintas. Tampoco se comparan las mismas familias entre las bandas de intensidad programada. La pérdida bruta en las bandas baja, media y alta es del 57,1 %, 73,0 % y 83,6 % respectivamente. Los cortes de las bandas son 0,35 y 0,60 en la escala del simulador. La perturbación se aplica a señales de color sintéticas, sin una equivalencia calibrada en lux o en ajustes de cámara del teléfono.

## Intervención con intensidad controlada

Se fijó [el plan](Plan675.md) antes de esta segunda prueba. Se mantuvo el campo espacial de cada familia y solo se cambió la amplitud de su evolución posterior a la retirada. Se procesaron 512 familias nuevas de ocho escenas con cuatro exposiciones, para 16.384 entradas de señales sintéticas. Cada exposición fue evaluada de manera individual. El lector no recibe la otra exposición ni los datos del simulador.

| Escala simulada | Cifras en 512 recuperaciones | Cifras en 320 de 6 a 8 s | Cifras en 128 de 7,5 a 8 s | Alarmas en 3.072 controles | Aparecen frente a base | Desaparecen frente a base |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 192 (37,50 %) | 100 | 27 | 20 | 0 | 0 |
| 0,20 | 101 (19,73 %) | 52 | 10 | 11 | 3 | 12 |
| 0,45 | 64 (12,50 %) | 34 | 6 | 7 | 3 | 16 |
| 0,75 | 38 (7,42 %) | 19 | 2 | 2 | 2 | 20 |

La cobertura disminuyó en promedio. En 17 familias se pasó de abstención a cifra al aumentar la perturbación en algún paso. No se observaron anticipaciones en los 512 casos tardíos con ninguna de las cuatro exposiciones. En el grupo general se pasó de 103 a 26 cifras en 192 llegadas. Con el perfil de luz centrado, de 53 a una en 131. Con el periférico, de 36 a una en 104. Con el uniforme, de 54 a 16 en 145. La comparación de amplitudes está emparejada en cada perfil. Faltaría variar el perfil en cada una de las mismas escenas para atribuir diferencias a la geometría.

**El recuento total oculta errores nuevos.** En la exposición más intensa desaparecieron las 20 alarmas de base y aparecieron dos distintas. En al menos una exposición con deriva se activaron [seis controles distintos](Controles675.csv) que no daban una cifra en la base. Cinco combinan recuperación parcial y luz, y uno contiene sombra. Dos se activan en dos intensidades, por lo que sumar las altas de las tres intensidades contaría dos veces esos casos. Esto compara una misma regla de admisión ante cambios de entrada. Al comparar 674 y 663C sobre entradas idénticas, las admisiones coinciden por diseño.

## Decisión y reproducción

Se mantiene 674. El estudio 675 mide cobertura y falsas alarmas. No ajusta los tiempos ni entrena otro modelo. La siguiente hipótesis es estimar cuánto del cambio local persiste al reconstruir la iluminación desde zonas externas al tejido comprimido. Conviene controlar la geometría y la intensidad de la luz dentro de cada familia, probar en escenas nuevas y comparar los controles por identidad. Recuperar todas las cifras de base también recuperaría sus falsas alarmas.

El [desglose](Escala675.csv) se puede comprobar con la [matriz de admisiones](Mascara675.npz), que solo contiene etiquetas de simulación e indicadores booleanos. Sus ejes son familia, escala creciente y ocho escenas en el orden del generador. La primera es la llegada, las seis siguientes son controles y la última es tardía. Para repetir la auditoría de las tres exposiciones se requieren las predicciones del examen y réplica de 674. La intervención de 512 familias se puede ejecutar por separado.

```bash
source entorno.sh
"$P" -B deriva675.py
"$P" -B escala675.py --workers 8
"$P" -B -m unittest pruebas675
```

Los resultados de esta simulación no predicen la cobertura ni la seguridad en pacientes. El instante de retirada y el área comprimida ya están dados.
