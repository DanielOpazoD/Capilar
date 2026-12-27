# Auditoría exploratoria de las decisiones de 370R

Se recalculó 370R en los 5.264 intentos abiertos de [366–370](../Ciclos366/README.md). El objetivo fue separar tres decisiones. Primero, admitir una lectura adicional. Segundo, estimar el tiempo cuando ya se aceptaba una cifra. Tercero, detectar una contradicción en una aceptación heredada. Se ensayaron varias combinaciones y umbrales, por lo que **todas las cifras de este documento son de desarrollo**. Ningún resultado procede de las nuevas manos de 372–376.

## Muestra y comparación

Hay 722 semillas de mano y 5.257 huellas de archivo distintas. No se compartieron semillas ni archivos entre ajuste (2.164), selección (1.080), histórico (660), primera prueba de 370 (840) y confirmación de 370R (520). Los duplicados dentro de grupo se conservan como intentos. El análisis incluye ejemplos utilizados en el entrenamiento. El subconjunto reciente de 1.360 intentos también se inspeccionó para formular las reglas. No usarlo para validarlas.

En cada fila se recuperaron las entradas de la política por clave, verificando la huella del MP4. Se aplicaron `politica369.predict` y `revision370.refine` para obtener 370R también en los 4.744 registros cuyo CSV inicial solo incluía 370. Para repetir el cálculo se necesitan las tablas `salida_*.json` de 366 en el directorio de cálculo, en `prueba` y en `repeticion/prueba`. Las etiquetas de tiempo, mano, familia, luz programada, compresión y vídeo emparejado se excluyen de la decisión. No se usa información de otras películas durante la inferencia.

Un acierto puntual requiere que el T90 ya se haya alcanzado, error absoluto inferior a 0,5 s y lado correcto de 8 s. Las cifras incluyen errores de lado. El error medio solo incluye las cifras posteriores al cruce. Se conservan todas las abstenciones en el denominador de cobertura. Hubo 2.682 controles y 2.582 recuperaciones, de las cuales 464 duraron menos de 6 s, 1.226 duraron de 6 a menos de 8 s y 892 duraron al menos 8 s.

## Tres experimentos complementarios

**A · Apertura por acuerdo espacial y temporal.** Entre las abstenciones se conserva `politica369.eligible(m,p)`, que exige elegibilidad óptica, estimación del códec y detalle suficiente. Se requiere luz sin descenso marcado según el video, concordancia espacial y evidencia de terminación. Se permite un desacuerdo de tiempos con los lectores anteriores. El reloj emitido es la media de los dos modelos nuevos.

**B · Corrección temporal acotada.** Se aplica solo a cifras heredadas menores de ocho segundos. En el tramo 5,5–6 s se explora recuperar el tiempo de la red cuando 370R había atenuado la corrección. Entre 6,5 y 7,5 s se prueba recuperar parcialmente la señal de la red anterior cuando las dos nuevas estiman poca probabilidad de prolongación. Esta variante conserva exactamente el lado y el instante de verificación.

**C · Abstenerse ante contradicción.** Una lectura menor de 8 s se vuelve dudosa cuando ambas redes asignan al menos 0,70 de masa condicional a la prolongación bajo las tres luces. De 24 contradicciones, ocho fueron controles, 14 prolongados y dos de 6 a menos de 8 s, con solo un acierto. Al exigir además descenso óptico marcado se conservan 18 contradicciones, incluidas seis falsas alarmas, once prolongados y un caso de 6 a menos de 8 s mal medido. La abstención evita afirmar que un control llegó al 90 %.

El pseudocódigo usa las observaciones de una película `m`, la evaluación previa `p`, la evidencia `e` de 369 y la lectura `r` de 370R.

```python
if not r:
    if (
        eligible(m, p) and m["optical"] >= -1
        and m["rank"] >= 0.70 and m["coherence"] >= 0.60
        and 5 <= e["clock"] < 7.5 and e["pmax"] < 0.45
        and e["upper"] <= 0.10
        and (e["strong"] >= 3.5 or e["event"] > 3)
    ):
        return dict(side=-1, t=e["clock"], at=m["start"] + 9.9)
    return None
if r["side"] != -1:
    return r
if e["pmin"] >= 0.70 and m["optical"] < -1:
    return None
t = r["t"]
if 5.5 <= t < 6 and e["pmax"] > 0.1 and t < e["clock"] < 8:
    return dict(r, t=e["clock"])
if 6.5 <= t < 7.5 and e["pmax"] < 0.45 and m["clock"] < t:
    return dict(r, t=max(t - 0.25, (t + m["clock"]) / 2))
return r
```

## Consecuencias medidas

| Variante | Cifras 6 a <8 s | Aciertos 6 a <8 s | Error medio 6 a <8 s | Cifras ≥6 s | Error medio ≥6 s | FP en controles | ≥8 s leídos como cortos |
|---|---:|---:|---:|---:|---:|---:|---:|
| 370R | 227 | 132 | 0,492 s | 295 | 0,670 s | 66 | 66 |
| A | 239 | 140 | 0,489 s | 307 | 0,661 s | 66 | 66 |
| A + B | 239 | 150 | 0,454 s | 307 | 0,634 s | 66 | 66 |
| A + B + C | 238 | 150 | 0,451 s | 295 | 0,578 s | 60 | 55 |

Las doce aperturas corresponden a doce manos, todas con T90 de 6 a menos de 8 s. No se añadieron falsos positivos ni errores de lado por archivo. No hubo anticipaciones. Las correcciones de B ganaron 14 aciertos y perdieron cuatro en ese tramo. En las 187 cifras menores de 6 s con lado informado corto, el error medio aumentó de 0,578 a 0,584 s, manteniéndose los 111 aciertos. El veto C redujo el error al retirar lecturas equivocadas. Las cuatro variantes identificaron solo 10 de 892 prolongados y señalaron dos prolongaciones falsas. Esa carencia persiste.

| Subconjunto reciente | Cifras 6 a <8 s | Aciertos 6 a <8 s | Error medio 6 a <8 s | FP en controles |
|---|---:|---:|---:|---:|
| Principal de ambas rondas · 370R | 41/236 | 28 | 0,383 s | 11/480 |
| Principal de ambas rondas · A + B + C | 45/236 | 36 | 0,324 s | 9/480 |
| Estrés de ambas rondas · 370R | 20/100 | 15 | 0,402 s | 11/200 |
| Estrés de ambas rondas · A + B + C | 20/100 | 15 | 0,403 s | 9/200 |

## Riesgos y decisión experimental

La mejora de aciertos reciente se concentra en las pruebas principales. Bajo descenso de luz, los aciertos no cambian. Las doce aperturas son pocas y cinco proceden de ajuste. La regla A fue sensible a umbrales próximos. Al exigir solo `strong >= 3` en su última condición se abrieron 20 casos con una detención y un error de lado. Al exigir solo `strong >= 4` quedaron tres recuperaciones. Con solo `strong >= 3.5` se abrieron nueve, todas en el tramo objetivo, con seis aciertos. El control óptico de descenso y la calidad de seguimiento merecen conservarse.

Evaluaría A, B y C por separado en nuevas manos, con versiones fijadas antes de abrir resultados. Conviene informar simultáneamente los aciertos por intento, la cobertura, el error en las cifras comunes y las falsas alarmas por archivo. En especial, C debe acreditarse como abstención protectora. La precisión observada en simulación sigue sin sustentar un uso clínico.
