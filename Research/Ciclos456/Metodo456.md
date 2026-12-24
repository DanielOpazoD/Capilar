# Capilar 456 · Qué puede identificar un ajuste exponencial

[Abrir el experimento interactivo](Identidad456.html) · [Resultados agregados](Resultados456.json) · [Ajustes por película sintética](Ajustes456.json) · [Comparación de cortes](Percepcion457.md)

**Decisión experimental.** Excluir esta reconstrucción de las decisiones del lector. La velocidad de una exponencial y el porcentaje respecto de su propio techo se pueden estimar simultáneamente. Acreditar que el tejido recuperó el 90 % del cambio completo requiere una referencia o hipótesis adicional sobre ese cambio.

## Una señal compatible con dos desenlaces

La prueba `synthetic()` construye la misma traza visible en ambos casos. El valor en el instante de retirada es 120 y el techo es 127,12. La señal sigue la ley 120 + 7,12 × (1 − 10^(−t/6)). El ajuste obtiene R² = 1 en los dos casos y estima 6 s al 90 % de su propio recorrido.

| Reposo independiente hipotético | Cambio completo | Fracción máxima respecto del cambio completo | T90 resultante |
|---:|---:|---:|---:|
| 127,12 | 7,12 | 100 % | 6,00 s |
| 128,00 | 8,00 | 89 % | No lo alcanza |

Es una demostración matemática con amplitud de referencia desconocida. El mismo problema puede afectar a una estimación con muchos fotogramas o con ruido despreciable. La observación independiente del reposo permitiría contrastar ambas explicaciones si el encuadre, el tejido y la iluminación son comparables. Su uso en la app sigue limitado a comprobación.

## Qué reprodujimos

El [artículo de Goette, Gutierrez y colaboradores](https://link.springer.com/article/10.1186/s40635-026-01001-4) describe una lámina de vidrio sobre el pulpejo del índice, la intensidad roja de la zona, un ajuste exponencial por mínimos cuadrados y un desenlace al 95 %. El [suplemento, secciones 1.1 y 1.2](https://static-content.springer.com/esm/art%3A10.1186%2Fs40635-026-01001-4/MediaObjects/40635_2026_1001_MOESM1_ESM.docx) menciona el lecho ungueal, revisión manual de la región, detección de la retirada por pendiente, un mínimo de rojo y una meseta con variación inferior al 1 % durante un período cuya duración no especifica. El texto disponible no permite resolver de manera inequívoca la relación entre el mínimo observado, la meseta y la exponencial. El código y los videos del estudio no estuvieron disponibles para esta prueba.

La implementación propia usa películas de simulación y decisiones de diseño que se detallan a continuación. **Los resultados son de esta reconstrucción experimental. No estiman el desempeño del programa original.**

1. Se usan las 144 películas de desarrollo de [454](../Ciclos450/Banco454.md). Son 16 manos con tres trayectorias por mano y tres versiones de cada una, RGB preservado y H.264 a CRF 18 y 28. La compresión del dedo en estas escenas introduce oclusión, distinta de la lámina del estudio.
2. Se decodifica cada archivo a 30 Hz con su escala original. El lector previo localiza automáticamente el centro del pulpejo y el inicio de retirada. Se interpola la posición entre sus 38 marcas de 0,5 a 9,75 s. Fuera de estos límites se mantiene la primera o la última posición. Se promedia un cuadrado de 7 × 7 píxeles por cuadro con interpolación bilineal desde 0,46 s hasta 10 s tras la retirada estimada. El recorte inicial evita la fase de mayor oclusión según la convención del lector 342. El reloj comienza en la retirada, no en la primera muestra visible. La mediana del error absoluto del inicio fue 0 y el máximo un cuadro. El seguimiento automático podría desviarse del tejido objetivo.
3. El ajuste busca R(t) = B − A exp(−t/τ). Para cada τ se estiman B y A por mínimos cuadrados. Se exploran 91 constantes entre 0,1 y 20 s en escala logarítmica, refinando alrededor del mejor punto interior. Hay abstención ante señal plana o mínimo en los extremos. El instante al porcentaje p es −τ ln(1 − p/100). La cifra se admite solo dentro de la ventana observada. El ensayo investiga la forma de la curva hasta 10 s. El lector principal conserva su frontera de 8 s.
4. Por la ambigüedad de signo comparamos ascenso de rojo (`red`), descenso (`minusRed`) y una sensibilidad adicional que admite ambos (`freeRed`). También se estudian rojo menos verde y verde invertido. El modelo libre solo aplica los controles numéricos y temporales anteriores. El modelo confirmado exige magnitud ajustada de al menos medio nivel digital, R² ≥ 0,5 y seis cuadros consecutivos que alcancen el objetivo en algún punto de la ventana. La sensibilidad con meseta exige además que el recorrido máximo a mínimo en el segundo final sea inferior al 1 % de la magnitud de la media del canal en ese segundo. Estos límites son exploratorios y propios. No se identifica una meseta observando datos posteriores a la ventana.

## Resultados sobre píxeles

El canal rojo bajó entre los 15 primeros y los 15 últimos cuadros analizados en 41 de las 48 recuperaciones completas. Las medianas de cambio fueron −7,13 niveles en rojo, −26,34 en verde y −20,68 en azul. En las 48 detenciones fueron −6,58, −23,96 y −19,21. La lectura que exige ascenso de rojo quedó sin respuesta en las 48 recuperaciones completas. Se necesita comprobar la dirección óptica en video real.

| Variante con ambos signos | Corte | Emisiones en referencias que cruzan | Error absoluto medio | Aciertos < 0,5 s | Emisiones en detenciones | Emisiones sin blanqueamiento |
|---|---:|---:|---:|---:|---:|---:|
| Libre | 90 % | 33/48 | 2,319 s | 2/48 | 35/48 | 31/48 |
| Confirmación | 90 % | 31/48 | 2,317 s | 2/48 | 31/48 | 6/48 |
| Confirmación y meseta | 90 % | 13/48 | 2,191 s | 0/48 | 13/48 | 5/48 |
| Libre | 95 % | 15/21 | 3,058 s | 0/21 | 32/48 | 31/48 |
| Confirmación | 95 % | 14/21 | 2,866 s | 0/21 | 30/48 | 8/48 |
| Confirmación y meseta | 95 % | 6/21 | 3,602 s | 0/21 | 13/48 | 5/48 |

La comparación usa la referencia del mismo corte y el error medio incluye solo las emisiones con esa referencia observada. De las 48 películas que cruzan T90, 27 no llegan al 95 % en diez segundos. En esas 27, las tres variantes a T95 dan además 15, 15 y 7 cifras, respectivamente. Son respuestas sin cruce observado en la ventana. Las tres codificaciones de cada mano son dependientes. Las columnas de controles contabilizan emisiones en las escenas que se detuvieron antes de T90 y en las que no hubo blanqueamiento.

El error persiste incluso sin cámara. Sobre las fracciones de recuperación exactas de las 16 manos, el mismo ajuste monoexponencial del T90 produjo un error absoluto medio de 1,032 s en ocho curvas Hill y de 2,296 s en ocho curvas de la familia doble. En estas últimas todas las predicciones se adelantaron. El ajuste a T95 sería 1,301 veces el ajuste a T90 para una única exponencial con el mismo origen. Esta conversión no se debe trasladar a otras cinéticas ni utilizar para corregir los tiempos de evaluadores humanos.

## Reproducción

Desde Research/Ciclos456, con los MP4 y los centros rastreados de desarrollo 454 disponibles en build/ciclos450/banco. Las entradas se cotejan por SHA-256. Los colores por cuadro se guardan en build/ciclos456/curvas. Las pruebas de fórmula requieren NumPy, SciPy y OpenCV. La prueba del visor utiliza Playwright con Chromium.

```sh
source ./entorno.sh
"$P" -B extraer456.py
"$P" -B exponencial456.py
"$P" -B -m unittest pruebas456
node pruebasIdentidad456.cjs
```

El experimento interactivo permite mover la referencia en 89 pasos. En 63 se alcanza T90 dentro de los diez segundos, en 17 el cruce sería posterior y en 9 el techo queda por debajo del umbral. El reparto depende del rango y del paso elegidos y no representa una prevalencia.
