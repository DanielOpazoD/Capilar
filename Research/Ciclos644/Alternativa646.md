# Capilar 646 · Cuánto informa una sola toma

**En el origen general, el selector amplio recuperó cinco cifras de solo dos familias durante la calibración.** Los T90 simulados de esas familias fueron 1,71 y 4,57 s. Las cinco fechas tuvieron un error inferior a 0,5 s. El avance en ese origen es pequeño y no demuestra una mejora en sus recuperaciones lentas. La mayoría de las cifras adicionales proceden de otras luces.

## Hipótesis y alcance

Una red que ve durante el ajuste dos respuestas de la misma familia puede aprender qué rasgos separan una llegada real de una compensación óptica. Durante el uso recibe una sola respuesta. Se intentó recuperar abstenciones de 641S sin reemplazar sus cifras, sin reabrir sus vetos a 636 y sin añadir falsas mediciones ni anticipaciones por identidad.

El ejercicio solo considera las cachés de 625, 631 y 638 de cuatro bancos históricos. e642 y f642 sirvieron para ajustar los pesos. g643 y h643 sirvieron para comparar variantes y elegir los márgenes. Ambos conjuntos son de desarrollo. No se usaron exámenes nuevos, grabaciones privadas ni GPU en esta rama.

Cada bloque de dos bancos contiene 4.096 familias, de las que 1.536 pertenecen al origen general. Las tres exposiciones repiten esas familias. Una exposición es una oportunidad de medir y **no** un sujeto independiente. El origen, las referencias y las identidades de las familias quedan fuera del vector de inferencia.

## Alcance temporal y aprendizaje

Las redes previas observan 10 s después de una retirada conocida. La cola de 638 abarca desde 8,6 hasta 10 s y su fase final desde 9 hasta 10 s. Este lector retrospectivo conserva la fecha de 639, dentro de (0, 8] s. No estima el momento de la retirada ni acorta el plazo de observación.

Se confrontaron 24.828 filas con soporte de entrada en ajuste. Se formaron 15.509 parejas válidas de llegada y control de la misma familia y exposición. De ellas 7.530 eran mixtas. Los 140 predictores describen relojes, puntuaciones, incertidumbre, color residual, actividad óptica y sus diferencias dentro de cada toma.

- Seis redes de 140 → 48 → 20 → 1 con activación SiLU, abandono del 10 % durante el ajuste y 650 pasos AdamW por red. Cada paso incluye 128 tomas individuales y 128 parejas.
- La pérdida combina clasificación binaria y una penalización suave cuando la puntuación del control supera la de la llegada. Cuatro redes comparan con mixtas y dos con todos los controles. Tres redes enfocan el término individual en las abstenciones con reloj dentro de la ventana. Las otras tres usan todas las tomas con soporte.
- Para cada red se guardan medias y escalas del ajuste. La lectura individual usa NumPy y no estima parámetros del resto del lote. Los pesos de 646 no necesitan PyTorch al leer las cachés.

## ¿Hay evidencia suficiente en la señal?

Entre las abstenciones con fecha interna en ventana, 4.329 parejas llegada–mixta de calibración tuvieron ambas filas disponibles. En general fueron 1.388. Se contó el porcentaje de parejas en que la señal asignó una puntuación mayor a la llegada, con medio acierto por empate. La comparación con la otra escena se usa solo para diagnosticar.

| Puntuación | Orden correcto en ajuste | Calibración | Calibración general | Cifras elegibles por encima del mayor control en calibración | De ellas generales |
| --- | ---: | ---: | ---: | ---: | ---: |
| Menor puntuación de mixta de 639 | 88,43 % | 87,98 % | 84,91 % | 128 | 2 |
| Media de las redes nuevas | 92,38 % | 87,64 % | 85,01 % | 69 | 0 |
| Mezcla a partes iguales | 91,25 % | 88,36 % | 85,81 % | 99 | 2 |
| Margen 646 con ajuste por fecha | 90,01 % | 88,22 % | 85,81 % | 145 | 5 |

Las últimas columnas son un diagnóstico retrospectivo de la separación extrema. Utilizan el propio máximo de los controles y sobreestiman lo que cabe esperar en datos nuevos. La media neuronal perdió parte de la separación observada al entrenar. Para la lectura se conservó el aporte dominante de 639.

En otras 1.188 parejas de calibración, la copia y la llegada producen observaciones idénticas. Todos los márgenes empataron. Una regla determinista que mide una de esas llegadas también mide su copia. Los controles mixtos tienen otro problema. Aunque la señal sea distinta, puede parecerse tanto al retorno tisular que el reloj consigue fechar una recuperación aparente.

## Reglas congeladas para el contraste posterior

Ambas exigen que 636 y 641S se hayan abstenido, soporte válido, todas las fechas de 638 en ventana, escasa evidencia de cruce posterior a 8 s, residuo pequeño, relojes próximos y respaldo de los modelos previos. Los cortes exactos se encuentran en `alternativa646.select`. Al aplicar solo estas condiciones a g643 y h643 se obtuvieron 408 llegadas, 16 falsas cifras en mixtas, tres en sombras y una anticipación. La concordancia por sí sola fue insuficiente.

El margen de 646 suma un cuarto de la media neuronal y tres cuartos de la puntuación invertida de mixta de 639. Se resta una penalización que crece linealmente de 0 a 1 entre 4,5 y 5,5 s estimados y permanece en 1 después. Se exploraron ponderaciones, requisitos de estabilidad, cortes fijos y márgenes por duración. Las mixtas más convincentes se concentraron en la segunda mitad de la ventana. La penalización es empírica, sin interpretación fisiológica. El mayor margen de un control elegible fue 3,957 en ajuste y 4,116 en calibración.

- La alternativa amplia requiere un margen mayor de 4,35.
- La estricta exige más de 4,65, máxima actividad de cambio en la cola inferior a 0,10 y máximo déficit de fase inferior a 0,08.

## Cifras adicionales frente a 641S

| Etapa | Regla | Cifras | Familias distintas | Error < 0,5 s | Error absoluto medio | T90 ≥ 6 s | Generales | FP nuevos | Anticipaciones nuevas |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ajuste | Estricta | 74 | 51 | 74 | 0,0555 s | 1 | 2 | 0 | 0 |
| Ajuste | Amplia | 118 | 80 | 118 | 0,0628 s | 10 | 2 | 0 | 0 |
| Calibración | Estricta | 71 | 55 | 71 | 0,0692 s | 1 | 4 | 0 | 0 |
| Calibración | Amplia | 116 | 91 | 116 | 0,0765 s | 15 | 5 | 0 | 0 |

En calibración la regla amplia añadió 45 cifras en base, 41 en tono y 30 en deriva. Del origen general fueron 2, 2 y 1. La estricta añadió 22, 27 y 22, con 1, 2 y 1 del origen general. Ambas recuperaron las mismas dos familias generales. Las cifras de 641S se conservan por diseño, incluidas las falsas alarmas heredadas.

**Recomendación.** Comparar ambas reglas congeladas con 641S sobre familias nuevas. Informar también cualquier falsa alarma por identidad aunque el balance agregado mejore. El margen no es una probabilidad calibrada. La selección después de explorar distintas reglas, las exposiciones correlacionadas y el número pequeño de familias generales limitan la interpretación de los ceros observados. Estos resultados no constituyen validación clínica.

## Reproducción

Desde la raíz de Capilar, con los bancos locales históricos disponibles, se pueden repetir las pruebas y el diagnóstico. El último comando opcional vuelve a entrenar en CPU con un hilo y escribe en una ruta nueva sin reemplazar los pesos.

```sh
export CAPILAR_PYTHON="$PWD/build/r63/verificar/.venv/bin/python3"
cd Research/Ciclos644
. ./entorno.sh
"$P" -B -m unittest pruebas646
"$P" -B entrenar646.py
"$P" -B entrenar646.py --ajustar "$B/replica646.json"
```

`alternativa646.scores(a, f, g, h)` entrega `confianza`, `parejas`, `estricta`, `amplia` y `t`. Solo se incorpora la fecha donde la máscara elegida es verdadera. Si ya se calcularon `d = fusion639.fuse(a, f, g, h)`, la lectura anterior de 636 y la actual de 641S en el mismo orden, `from_decisions(a, f, g, h, d, previous, current)` evita repetir esos cálculos.
