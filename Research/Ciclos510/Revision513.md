# 513 · Revisar una cifra breve frente al cruce observado

En los históricos sintéticos 496, 502 y 508, la [revisión](revision513.py) identificó 7 de las 40 cifras breves emitidas por 496 en recuperaciones de ocho segundos o más. Cada corrección corresponde a una mano distinta. Seis aparecen en RGB sin pérdida y una en CRF 18. No hubo correcciones en CRF 28. La cobertura queda idéntica por diseño.

## Dictamen por toma

El lector solo considera cifras de 496 entre 7,5 s y menos de 8 s con seguimiento válido. Esa franja representa el medio segundo de tolerancia solicitado alrededor del límite. Para reemplazar la cifra por un aviso ≥8 s a los 9,9 s de la retirada estimada se exige lo siguiente.

* A los 8 s queda al menos el 10 % del déficit local. El primer cruce local sostenido, interpolado y confirmado con dos muestras consecutivas, ocurre entre los 8 y los 9 s. La proyección de la curva local debe situarlo entre 8 y 9,9 s.
* El déficit medio de las dos últimas muestras es como máximo del 10 %. La señal mejora respecto al tramo anterior por encima del ruido y las cuatro referencias ópticas concuerdan en la dirección de esa mejoría. Las medidas proceden de `luz488.estimate` y están correlacionadas.
* Tanto la red 494 como la estimación de riesgo 495 puntúan la recuperación con al menos 0,8. El tiempo neuronal está entre 7,5 y 9,9 s. La mayor desviación entre miembros de la red para el tiempo general y para la estimación condicionada a menos de ocho segundos no excede de 0,15 s.

Si la revisión no se activa, el dictamen previo se conserva. La dispersión de la red no es un intervalo de confianza. La red y el ajuste óptico pueden compartir sesgos.

## Desarrollo y sensibilidad

| Histórico | Archivos | Cifras con T90 ≥8 s | Corregidas | Nuevas falsas prolongaciones | Cambios en controles |
|---|---:|---:|---:|---:|---:|
| 496 | 864 | 21 | 6 | 0 | 0 |
| 502 | 576 | 7 | 0 | 0 | 0 |
| 508 | 432 | 12 | 1 | 0 | 0 |
| Total | 1.872 | 40 | 7 | 0 | 0 |

Se corrigieron 6 de las 32 cifras breves para T90 de 8 a 8,5 s. Las otras 116 cifras emitidas con T90 realmente inferior a ocho segundos y las 9 cifras incorrectas en controles permanecieron intactas.

Para estudiar la sensibilidad del límite de dispersión se tomó el menor valor por mano entre controles y recuperaciones previas a 8 s que superaron las demás condiciones. Se usó el mayor límite de la rejilla de 0 a 0,25 s en pasos de 0,05 s estrictamente inferior a todos esos valores. Dejar fuera un histórico a la vez conserva 0,15 s en los tres casos. Esta comprobación solo evalúa el límite. Las demás condiciones se exploraron con estos históricos y el resultado no constituye una validación independiente.

| Límite en segundos | Errores corregidos | Nuevas falsas prolongaciones |
|---:|---:|---:|
| 0,100 | 0 | 0 |
| 0,125 | 2 | 0 |
| 0,150 | 7 | 0 |
| 0,175 | 7 | 0 |
| 0,200 | 8 | 2 |
| 0,250 | 8 | 3 |

**Solo tres manos negativas** llegaron al filtro de dispersión. La ausencia de errores nuevos puede no reproducirse en otras manos. Se requiere un examen separado y un recuento por archivo de falsos positivos, prolongaciones y aciertos perdidos.

Desde esta carpeta ejecutar `python3 -B -m unittest -v pruebasRevision513`. Las dos [pruebas históricas](pruebasRevision513.py) requieren los tres archivos de evaluación previos y verifican que retirar las etiquetas y los metadatos produzca exactamente la misma decisión.
