# 433–434 · Señales regionales y pérdida de diferencias

Evaluación de desarrollo en seis bancos simulados de 400 a 430. Cada vez se excluyó un banco completo, con todos sus gemelos y versiones de compresión. Los 5.760 videos provienen de 288 manos simuladas. La predicción individual usa únicamente las 38 ventanas de la toma. El T90 simulado y la identidad del gemelo sirven para construir los objetivos durante el entrenamiento.

## Qué mide cada señal

- `area` cuenta cuántas de las 13 zonas seguidas conservan un déficit relativo ≤10 % en al menos cinco de las seis últimas ventanas, dividido por 13. La escala de cada zona se fija con las primeras cuatro ventanas. Es una fracción de puntos, sin equivalencia demostrada con superficie anatómica.
- `peak` mide el salto máximo en tres segundos, acotado mediante x/(x+0,25).
- `cross` combina tres representaciones del déficit, ruido, textura, gradientes, extensión persistente y continuidad entre vecinos. La regresión logística incluye una penalización por ordenar la llegada detrás de su detención gemela.
- `lost` estima el riesgo de que ambos videos decodificados sean idénticos en los 15 cuadros que comienzan en el T90 simulado. Hubo 81 pares así entre 2.304. Los 384 pares de 430 reprodujeron los conteos y diferencias YUV de la auditoría previa. La etiqueta abarca toda la imagen. No localiza la causa ni demuestra pérdida de información en el tejido.

## Qué aporta la extensión

| Objetivo y perfiles válidos | Solo máximos | Sin extensión ni vecindad | Completo |
|---|---:|---:|---:|
| Llegada, 5.750 · AUC | 0,709 | 0,849 | 0,856 |
| Llegada · Brier | 0,205 | 0,157 | 0,154 |
| Pérdida, 4.600 · AUC | 0,919 | 0,962 | 0,957 |
| Pérdida · Brier | 0,0281 | 0,0263 | 0,0271 |

Menor Brier es mejor. La extensión mejora la predicción de llegada en cinco bancos, pero perjudica la de pérdida en cinco. Para la próxima ronda conviene evaluar pérdida con el modelo sin extensión. Con el conjunto completo se ordena bien el 88,6 % de 2.300 pares válidos y se separan 1.036 al corte 0,5. Con máximos se logra el 72,0 % y 358, respectivamente. Estas cifras son diagnósticos de las puntuaciones brutas, previos a las decisiones sobre el tiempo o la abstención. En cinco perfiles válidos sin anclas suficientes, el módulo devuelve por precaución cruce cero y pérdida uno. No hay validación clínica.

## Reproducción

Con `screen.npy` en orden de banco y sus CSV históricos, ejecutar desde este directorio. Las etiquetas están archivadas. Regenerarlas requiere los MP4 originales y `uv run --offline --with av==19.1.0 --with numpy python -Bu etiquetas434.py`.

```sh
source ./entorno.sh
export VECLIB_MAXIMUM_THREADS=1
"$P" -Bu entrenar433.py
"$P" -Bu contrastes433.py
"$P" -B -m unittest pruebasEspacio433
```
