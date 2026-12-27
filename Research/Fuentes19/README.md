# Capilar · revisión experimental de 0,50 s

15 de diciembre de 2026. En Mac, abrir **Ver T90 y motores → Revisión experimental · 0,50 s**. En iPhone se encuentra bajo la gráfica del color. El resultado principal y el CSV se conservan. Para las cadencias estudiadas de 19 a 37 cuadros por segundo, la revisión muestra el cruce observado si lo admite el selector y, en otro caso, conserva el intervalo. La opción no aparece si falta el modelo. El objetivo de error se evaluó únicamente en simulaciones. El error de una toma real sigue siendo desconocido.

## Resultados

En 720 recuperaciones completas originales, el número de cifras con error absoluto estrictamente inferior a medio segundo pasó de 42 a 55, un aumento relativo del 31 %. La cobertura de cifras correctas pasó del 5,8 % al 7,6 %. Todavía es baja y varía mucho según la fuente.

| En los mismos originales | Principal | Revisión opcional |
|---|---:|---:|
| Cifras emitidas por cada método | 45 | 55 |
| Por debajo de 0,50 s | 42/45 | 55/55 |
| Error absoluto medio | 0,199 s | 0,152 s |
| Error máximo incluyendo redondeo | 1,776 s | 0,333 s |
| Solo intervalo | 329 | 319 |
| Sin lectura | 346 | 346 |
| Cifras en controles sin relleno | 0/360 | 0/360 |
| Intervalos falsos | 1/360 | 1/360 |
| Cifras en videos interrumpidos | 0/120 | 0/120 |

El selector permite 21 cifras donde el principal solo mostraba un intervalo. También se abstiene en 11 cifras anteriores, incluidas las tres erróneas y ocho correctas. En las 34 compartidas el valor es idéntico. De las 21 adicionales, seis ya estaban disponibles en la comparación voluntaria de la ronda 17. En un control sin palidez quedó un intervalo falso con cuatro avisos de reflejo. De los 120 cortes, 55 siguen mostrando un intervalo. Las 374 lecturas sobre 720 completos (51,9 %) incluyen los intervalos. Este mecanismo no recupera rechazos de la etapa de imagen.

## Dependencia de la fuente

Cada fila de la tabla siguiente corresponde a las mismas 175 recuperaciones completas. Se usaron además los mismos 92 controles y 33 cortes en cada formato. Los originales sintéticos son de 162 × 288 píxeles. Las diferencias incluyen nueva codificación y no aíslan el efecto del contenedor.

| Variante | Con lectura | Aciertos/cifras principales | Aciertos/cifras de revisión |
|---|---:|---:|---:|
| Original H.264 del subconjunto | 85 | 11/11 | 13/13 |
| H.264 con imagen girada y orientación por metadatos | 82 | 7/8 | 11/11 |
| HEVC CRF 20 | 52 | 0 cifras | 0 cifras |
| H.264 recomprimido CRF 24 | 53 | 0 cifras | 0 cifras |

El mayor error de la revisión en las copias fue 0,454 s. Dos cifras quedaron entre 0,40 y 0,50 s. No hubo lecturas en controles de este subconjunto ni cifras en cortes. Las copias no se cuentan como sujetos independientes. Al agrupar por maniobra, hubo 17 escenas con alguna cifra aceptada por el selector y ninguna con cifra en los cuatro formatos.

En los dos formatos más comprimidos aparecieron 78 avisos de color repetido y 74 discrepancias entre cruce y ajuste en 105 completos con intervalo. Pueden coincidir. En otra comprobación, las seis variantes locales a 1080p de un solo ejemplo en HEVC y H.264 dieron cifras de 1,42 a 1,43 s. El códec por sí solo no determina la utilidad de la señal. La comprobación con un original privado conservó su intervalo y carece de referencia independiente.

| Subgrupo de originales | Completos | Aciertos principales | Aciertos de revisión |
|---|---:|---:|---:|
| Con guante | 360 | 24 | 31 |
| Sin guante | 360 | 18 | 24 |
| Un solo dedo objetivo | 360 | 30 | 38 |
| Varios dedos | 360 | 12 | 17 |
| 30 cuadros/s | 180 | 8 | 17 |
| 36 cuadros/s | 174 | 11 | 7 |
| Curva mixta | 160 | 0 | 0 |

Los subgrupos se superponen. La disminución a 36 cuadros/s y la falta de cifras en curvas mixtas son limitaciones importantes. En el [ensayo separado de alta cadencia](AltaCadencia.md), la revisión en dos fases obtuvo 16/16 dentro del margen, frente a 17/17 del método vigente. Recuperó seis cifras pero descartó siete correctas. Se mantiene fuera de la aplicación. [Resultados de 50 y 60 cuadros/s](alta.json).

## Alcance y método

El cronómetro empieza con la primera retirada visible. La referencia es t90_visible. El error se evalúa tanto en el cruce interno como en el valor presentado a centésimas y se exige que el peor sea menor que 0,50 s. El promedio usa el valor interno. Cada método se evalúa sobre sus propias cifras. La reducción de error medio se debe a la selección.

Se entrenaron 110 árboles de profundidad máxima tres con 2.586 registros estables de desarrollo de las rondas 16 y 17. El objetivo de entrenamiento usa un margen de 0,42 s. Se exploraron umbrales con archivos históricos de la ronda 17 y se congeló la regla antes de abrir los resultados nuevos. Se excluyó la reserva 2.1.5. El modelo considera identidad, estabilización, luz, repetición, dispersión y forma de la curva. No usa nombre, etiquetas, semilla ni tiempo de referencia como predictores. Fable 5.2 recomendó comparar fuentes pareadas, vigilar los errores próximos al límite y no sumar las copias como evidencia independiente.

El límite inferior binomial exacto al 95 % para 55/55 es 93,5 %. Con 0/360 cifras falsas la cota superior unilateral al 95 % es 0,83 %, y con 0/92 por variante es 3,20 %. Estas cifras describen la simulación. No establecen rendimiento clínico. El selector no garantiza el error de un caso concreto. Ninguna decisión reemplazó el resultado principal.

El ensayo suma 1.200 originales y 900 copias, además de 280 casos nativos de alta cadencia. Los 154 puntajes calculados en el ensayo principal coincidieron con Python dentro de 3 × 10⁻¹⁶. Se verificaron de nuevo los 80 registros con alguna cifra tras integrar el selector. Pasaron cinco controles RGB y cinco MP4. Se compiló para macOS y para iOS sin firma de distribución. No se ensayó en el teléfono físico.

[Plan previo](Plan.md) · [Métricas completas](resultado.json) · [Cómo reproducir](Reproducir.md)
