# 417 · ¿Desapareció la diferencia al comprimir?

Pregunta retrospectiva sobre simulaciones. Dado un único perfil completo de 38 ventanas, ¿cuán probable es que la recuperación y su detención gemela tengan exactamente los mismos píxeles YUV decodificados desde el inicio hasta el cuadro del T90 simulado inclusive? Ambas trayectorias reciben la misma etiqueta. Una diferencia minúscula en el fondo basta para perder la igualdad exacta. La etiqueta no asegura que la información conservada proceda del pulpejo. El estimador usa también ventanas posteriores al cruce y solo sirve para análisis retrospectivo.

## Método y separación

- CPU local. Se usaron los perfiles históricos abiertos que 408 había preparado en `screen.npy`. Proceden de 400 y 406. Solo se incluyen recuperaciones y detenciones, con 80 manos para el ajuste (1.280 perfiles, 252 positivos) y otras 16 de 406 para calibración (256 perfiles, 48 positivos). La separación se fijó con la semilla 417.
- Entre las 32 manos de 406 usadas para ajustar, hubo 50 comparaciones con la misma entrada RGB, CRF 18 y 28 y distinta etiqueta de pérdida. Una penalización adicional exige mayor riesgo en la versión que perdió la diferencia. Se verifican huellas de entrada y se excluyen de esa comparación las escenas de 400, cuyas entradas cambian entre compresiones.
- Regresión logística regularizada sobre 102 resúmenes en tres ventanas de 14, 12 y 12 muestras. Usa las 13 zonas corregidas por iluminación, sus diferencias espaciales, el campo local y el apoyo cromático. Mide dispersión, escalones, cambios de dirección y variación común. Se recalibran pendiente e intercepto con manos separadas. La función `perdida417.score(x)` recibe únicamente perfiles de `datos402.expand`. Si todas las zonas están vacías devuelve 1 como alerta de falta de señal.
- La referencia procede de `sameThroughT90` en las auditorías de píxeles. Las tomas sin evento carecen de gemelo y quedan fuera de las métricas de pérdida. Este estimador desconoce la probabilidad clínica de una detención.

## Diagnóstico abierto de 412 tras congelar 417

Entre 384 parejas de 48 manos, 71 seguían idénticas al cruce. La discriminación de pérdida medida por AUC fue 0,710 sobre las recuperaciones (intervalo percentil 95 % de 0,582 a 0,832 con 1.000 remuestreos por mano) y 0,708 sobre las detenciones. Brier 0,139 frente a 0,151 al usar la frecuencia de calibración. Ordenó correctamente 97 de 118 comparaciones discordantes de recodificación. Las dos trayectorias de cada par y las versiones recodificadas están correlacionadas.

El rendimiento depende de la compresión. La AUC entre recuperaciones fue 0,496 en CRF 18 y 0,658 en CRF 28. Parte de la capacidad aparente proviene de reconocer el tipo de codificación. Al separar por riesgo se obtiene lo siguiente con el lector final de 412.

| Grupo | Perfiles | Cifras | Aciertos conjuntos | MAE en segundos | Falsos positivos |
|---|---:|---:|---:|---:|---:|
| Todos | 960 | 104 | 68 | 0,530 | 10 |
| Riesgo inferior a 0,50 | 760 | 99 | 65 | 0,524 | 10 |
| Riesgo de al menos 0,50 | 200 | 5 | 3 | 0,637 | 0 |

Solo 1 de las 10 falsas confirmaciones tenía pérdida exacta. En el subgrupo de 7 a 8,5 s, 13 de 16 recuperaciones con riesgo alto tenían pérdida y ninguna recibió cifra. El veto aislado a 0,50 eliminaría tres aciertos sin evitar falsos positivos. Se recomienda conservar la puntuación para investigar las abstenciones. Una puntuación baja tampoco confirma recuperación. Las cifras son experimentales y carecen de validación clínica.

## Reproducción

Desde Ciclos408, con los bancos históricos reconstruidos y tras cargar su entorno, ejecutar lo siguiente.

```sh
. ./entorno.sh
cd ../Ciclos414
"$P" -B perdida417.py
"$P" -B pruebas417.py
"$P" -B pruebas417.py --diagnostico
```
