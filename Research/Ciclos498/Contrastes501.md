# 501 · ¿Qué diferencia queda entre una recuperación lenta y una detención?

[Datos y resultados](Contrastes501.json) · [Generación y análisis](contrastes501.py) · [Pruebas](pruebasContrastes501.py)

Estudio retrospectivo de los **21 errores de lado** en los que 496 informó un tiempo inferior a ocho segundos pese a un T90 de ocho o más. Son 16 manos sintéticas del histórico 496. Entre ocho y 8,5 s hay 17 de esos errores en 14 manos. El análisis describe estos fallos seleccionados y queda fuera de la decisión del lector. Una pareja comparte mano, secuencia, origen e intervención. Una película alcanza el 90 % y su gemela se detiene al 89 o 89,5 %. La pregunta es cuándo y dónde se vuelven distinguibles.

## Lo que revelan los errores originales

| Hasta este instante, incluido | Películas con todos los cuadros idénticos, 8 a 8,5 s | Todos los errores tardíos | Curvas de tejido todavía idénticas, todos |
|---|---:|---:|---:|
| Cruce propuesto por 496 | 16/17 | 20/21 | 20/21 |
| Medio segundo después del propuesto | 5/17 | 9/21 | 8/21 |
| Un segundo después del propuesto | 1/17 | 5/21 | 5/21 |
| 8 s físicos tras la retirada | 3/17 | 7/21 | 7/21 |
| T90 real de la recuperación completa | 0/17 | 0/21 | 0/21 |
| Decisión retrospectiva de 496 | 0/17 | 0/21 | 0/21 |

La cifra se sitúa en el reloj físico sumando la retirada estimada y restando la verdadera. Se incluyen solo los cuadros disponibles hasta esa fracción de segundo. La decisión se toma mucho después, a 9,9 s de la retirada estimada. Por eso un desacierto al fechar el T90 puede coexistir con evidencia suficiente de que ocurrió una recuperación.

En 20 de los 21 casos ya hay una explicación para el silencio inicial. La trayectoria completa y la que se detendrá **aún siguen la misma curva** en el instante propuesto. Ni siquiera una grabación perfecta distinguiría ambas trayectorias hasta entonces. Después, una diferencia en un único píxel basta para perder la igualdad exacta. Para estudiar cuánto de esa diferencia conserva su localización se usa una segunda prueba.

## Intervenciones emparejadas

Se fijaron la geometría de cada mano, la iluminación elegida en 496, el contraste, el operador, el patrón espacial y las 301 muestras de recuperación desde la retirada hasta los 10 s a 30 cuadros/s. Cada condición repite las dos trayectorias. Se cruzaron los cuatro factores siguientes.

| Factor | Intervención |
|---|---|
| Cámara, `arm` | Movimiento de origen con o sin una rotación, cambio de escala y deriva adicionales antes de regular la ganancia |
| Vecino, `neighbor` | Activar o desactivar la variación de color y brillo del dedo contiguo. Se conserva la respuesta de exposición del simulador |
| Traslación, `motion` | Añadir o no un desplazamiento de la película RGB tras la retirada, antes de la curva de iluminación y la codificación |
| Codificación, `crf` | RGB sin pérdida y H.264 4:2:0 a CRF 18 o 28. Solo la comparación 28 frente a 18 mantiene el mismo formato de color |

El movimiento propio de la escena está presente incluso cuando se desactivan las dos perturbaciones adicionales. El diseño permite comparar 8 versiones de cada escena en tres codificaciones con su propia detención, en total **384 parejas y 768 películas**. Las 16 manos son las unidades independientes. Las 14 de la banda principal aportan 112 parejas por codificación.

## Cómo se mide la huella de color

En cada píxel se resta el verde de la detención al de la recuperación. La referencia es la diferencia entre las gemelas RGB sin pérdida en esa misma condición. En los píxeles donde la referencia cambia, se cuentan signos concordantes menos signos opuestos por píxel de referencia. Para comprobar localización se descuenta el promedio de esa misma comparación tras desplazar horizontalmente el mapa observado un tercio de la imagen en cada dirección, con retorno circular. Un cuadro sin soporte RGB recibe cero ventaja local.

La persistencia exige cinco cuadros consecutivos terminando en el instante evaluado, cada uno con soporte, acuerdo neto positivo y ventaja local positiva. Es un criterio de dirección y localización. No exige un umbral de amplitud ni prueba que el ojo o el lector distingan esos desenlaces. La referencia RGB comparada consigo misma sirve para comprobar que la huella existe y está localizada. **La detención gemela y el tiempo real solo se conocen en el laboratorio.** Usar este indicador como predictor de una grabación individual produciría una fuga de información.

## Cuándo se distingue la diferencia

Solo se incluyen las 14 manos de 8 a 8,5 s. Cada columna tiene 112 parejas. Las ventanas de tiempo fijo usan la retirada verdadera del simulador. Los tiempos relativos al T90 usan el cruce de la trayectoria completa.

| Criterio | RGB sin pérdida | CRF 18 | CRF 28 |
|---|---:|---:|---:|
| Alguna diferencia de píxel hasta el T90 | 112 | 112 | 74 |
| Huella persistente a los 8 s | 64 | 15 | 6 |
| Huella persistente al T90 | 112 | 32 | 15 |
| Medio segundo tras el T90 | 112 | 89 | 50 |
| Un segundo tras el T90 | 112 | 98 | 72 |
| Un segundo y medio tras el T90 | 112 | 107 | 84 |
| Huella persistente a los 9,5 s | 112 | 106 | 85 |
| Huella persistente a los 9,9 s | 112 | 110 | 80 |
| Alguna ventana persistente a 8,5, 9, 9,5 o 9,9 s | 112 | 111 | 98 |
| Ambas películas idénticas, archivo completo | 0 | 0 | 3 |

**Una ventana tardía aporta información que el instante del cruce suele perder con la compresión.** En CRF 28, entre 9,5 y 9,9 s la persistencia aparece en 7 parejas y desaparece en 12. En los 17 errores históricos de la banda, 16 tenían una huella local persistente al decidir. El único que carecía de ella fue la mano 31046022 en CRF 28 con un T90 de 8,5 s. Una diferencia persistente al final permite investigar la evolución previa. Por sí sola no fecha el T90.

En tres intervenciones CRF 28 de una única mano, 31046002, el MP4 completo coincide byte a byte entre una detención al 89 % y un T90 de 8,067 s. Si el lector solo observa ese archivo, ninguna regla puede emitir el aviso correcto para una de las gemelas y abstenerse en la otra. La abstención protege ambas frente a una falsa confirmación. Estas tres situaciones de laboratorio se cuentan por separado de los errores históricos.

## Efecto de cambiar un factor

Variación de la proporción de parejas con persistencia local, en puntos porcentuales. Se promedian primero las diferencias entre condiciones hermanas dentro de cada mano y después las manos. Los intervalos son los percentiles 2,5 y 97,5 de 10.000 remuestreos con reemplazo de las 14 manos completas. Solo describen esta selección de fallos y no corrigen las comparaciones múltiples.

| Cambio | Al T90 | Medio segundo después | A los 9,9 s | Intervalo a los 9,9 s |
|---|---:|---:|---:|---:|
| CRF de 18 a 28 | −15,2 | −34,8 | −26,8 | −40,2 a −14,3 |
| Cámara adicional, CRF 18 | −10,7 | −19,6 | −3,6 | −8,9 a 0,0 |
| Cámara adicional, CRF 28 | −5,4 | −10,7 | −28,6 | −44,6 a −14,3 |
| Cambio del vecino, CRF 18 | +7,1 | −1,8 | +3,6 | 0,0 a +8,9 |
| Cambio del vecino, CRF 28 | −5,4 | 0,0 | −7,1 | −17,9 a +3,6 |
| Traslación adicional, CRF 18 | −3,6 | +5,4 | 0,0 | −5,4 a +5,4 |
| Traslación adicional, CRF 28 | −12,5 | +10,7 | +3,6 | −5,4 a +12,5 |

La combinación importa. Bajo CRF 28 a los 9,9 s, añadir traslación sin la perturbación de cámara cambia la persistencia de 21 a 27 de 28 parejas. Con giro, escala y deriva, la misma traslación la reduce de 18 a 14 de 28. La diferencia entre efectos es −35,7 puntos y su intervalo descriptivo va de −67,9 a −7,1. La perturbación del vecino tuvo efectos variables. Aquí se midió cuánto se conservaba el color de una diferencia conocida. Haría falta estudiar por separado si el lector confundió los dedos.

**Siguiente experimento.** Medir la coherencia de varias ventanas del mismo tejido una vez estabilizada la imagen y comparar con el uso exclusivo del último tramo. Fijar la regla antes de medirla, sin usar las parejas ni sus tiempos verdaderos en inferencia. Exigir que las detenciones y los controles sin blanqueo sigan sin respuesta. Buscar una ventana favorable sin comprobar los falsos positivos podría confundir ruido con recuperación.

## Reproducción

Se verificaron las 96 películas que reconstruyen condiciones originales contra sus SHA-256 históricos. Coincidieron los 48 primeros instantes de divergencia y las 120 ventanas comparables del canal verde. Se usa el entorno de Capilar y las cachés de simulación de 496 para repetir el renderizado. El material de trabajo queda en `build/ciclos498/factorial`.

```bash
cd Research/Ciclos498
bash simular501.sh
bash simular501.sh --measure
bash simular501.sh --report
source ./entorno.sh
"$P" -B -m unittest pruebasContrastes501
```

Las dos primeras órdenes generan y decodifican las películas, omitiendo grupos ya completos. La tercera reconstruye el JSON desde los análisis intermedios. Las pruebas recalculan los contrastes a partir del JSON guardado sin necesidad de disponer de los MP4. Las que cotejan la referencia histórica requieren los datos de 496. En el JSON, las etiquetas con signo + indican cuadros desde el T90 y las demás indican cuadros desde la retirada. `conditions` usa cámara, vecino, traslación y CRF en ese orden. Los vectores de efecto siguen el orden persistencia, alguna divergencia y ventaja local. Las dos primeras magnitudes se expresan como fracciones. Los análisis de +30 y +45 cuadros exigen que ese instante exista dentro de los diez segundos registrados.

Esta simulación seleccionó manos por fallos de un lector anterior. La frecuencia de los fallos, el rendimiento de un teléfono y la utilidad clínica requieren otras pruebas.
