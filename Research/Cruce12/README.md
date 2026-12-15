# Capilar 2.1.12 · Comprobación del color cerca del 90 %

La compilación 31 conserva el T90 observado desde el primer movimiento de retirada. En la **confirmación de 320 escenas simuladas**, tres intervalos pasaron a incluir una cifra en los originales. Las tres quedaron dentro del margen técnico. Los casos ganados fueron recuperaciones lentas con varios dedos, luz fija, poca compresión y una diferencia de contraste inducida entre lados del pulpejo. **La ganancia desapareció con la recompresión**. Tampoco hubo ganancia en las escenas generales.

Para revisar una toma, abre **Ver T90 y motores → Color cerca del 90 %**. Cuando aparece el aviso de falta de confirmación local, conviene revisar el original de la cámara. Si hay un posible reflejo, su aviso tiene prioridad en el panel principal. Puede haber cifras inexactas incluso con concordancia local. Esta evaluación técnica no demuestra rendimiento clínico ni superioridad sobre observadores humanos.

## Comparación con 2.1.11

Cada flecha va de 2.1.11 a 2.1.12 en el mismo archivo. Una lectura puede ser una cifra con intervalo o solo un intervalo. El error absoluto medio (EAM) se calcula en segundos sobre las cifras visibles, redondeadas a centésimas. La columna «Fuera» cuenta una cifra si el tiempo interno o el visible se aparta de la referencia más de **0,15 s o el 5 % de la referencia, lo que sea mayor**. Este margen es una regla de laboratorio. Cualquier lectura en un control, incluido un intervalo con aviso, cuenta como falso positivo (FP).

| Serie y archivo | Lecturas / completas | Cifras | Solo intervalo | Fuera | EAM visible (s) | FP / controles |
|---|---:|---:|---:|---:|---:|---:|
| Confirmación · original | 100/200 | 19 → 22 | 81 → 78 | 3 → 3 | 0,18442 → 0,16566 | 1/100 → 1/100 |
| Confirmación · CRF 18 | 94/200 | 10 → 10 | 84 → 84 | 3 → 3 | 0,26846 → 0,26846 | 0/100 → 0/100 |
| Confirmación · CRF 26 | 70/200 | 4 → 4 | 66 → 66 | 2 → 2 | 0,35426 → 0,35426 | 1/100 → 1/100 |
| Primera · original | 278/480 | 44 → 54 | 234 → 224 | 2 → 2 | 0,15980 → 0,15134 | 3/400 → 3/400 |
| Primera · CRF 18 | 262/480 | 29 → 29 | 233 → 233 | 5 → 5 | 0,18584 → 0,18584 | 2/400 → 2/400 |
| Primera · CRF 26 | 188/480 | 12 → 12 | 176 → 176 | 7 → 7 | 0,35784 → 0,35784 | 2/400 → 2/400 |

Se conservaron las lecturas, los rechazos y los tiempos anteriores. La reducción del EAM obedece a las cifras incorporadas. En confirmación, el EAM interno original pasó de 0,18455 a 0,16610 s. Las tres cifras nuevas tuvieron EAM visible de 0,04683 s. En la primera serie fueron diez con EAM visible de 0,11412 s. Para cada toma se verificaron el pulpejo seleccionado, el inicio, el ajuste y los límites del intervalo.

| Recuperaciones originales | Confirmación · cifras | Primera · cifras |
|---|---:|---:|
| Generales | 6 → 6 de 120 | 15 → 15 de 240 |
| Contraste lateral inducido | 13 → 16 de 80 | 29 → 39 de 240 |
| Menos de 5 s | 4 → 4 de 60 | 9 → 9 de 120 |
| Al menos 5 s | 15 → 18 de 140 | 35 → 45 de 360 |
| Varios dedos | 14 → 17 de 156 | 34 → 44 de 385 |
| Un dedo objetivo sin vecinos | 5 → 5 de 44 | 10 → 10 de 95 |
| Operador con guante | 10 → 12 de 100 | 18 → 23 de 240 |
| Operador sin guante | 9 → 10 de 100 | 26 → 31 de 240 |

Las categorías se solapan. En confirmación, dos de las tres incorporaciones estaban limitadas por repetición de color y una por resolución temporal. Las diez de la primera serie tenían límite de resolución temporal. La prueba binomial exacta bilateral sobre los pares discordantes de originales da p = 0,25 en confirmación y p = 0,00195 en la primera serie, usada para decidir la entrega. Tres casos nuevos son evidencia limitada. Con cero FP añadidos en 100 controles de confirmación, el límite superior binomial unilateral del 95 % para la tasa de FP añadidos en cada calidad es todavía 2,95 % bajo el supuesto de ensayos independientes.

### Qué falló

- **Compresión.** De 22 cifras originales en confirmación, solo cinco siguieron siendo cifras en CRF 18 y tres en CRF 26. Las demás cifras de las copias proceden de intervalos o rechazos originales. El resultado de una copia puede cambiar en ambos sentidos.
- **Final de la curva.** En confirmación, los ocho errores puntuales de las tres calidades corresponden a seis escenas. Todos los tiempos fueron demasiado largos y en seis archivos la retirada era exacta. En la primera serie fueron 14 errores en 12 escenas, todos tardíos, con 13 retiradas exactas. La diferencia entre el error del instante final y el del inicio reproduce el error de duración. Las correlaciones de pendiente, color repetido y posición entre fotogramas clave son exploratorias. No se aplica ninguna corrección fija.
- **Reflejos.** Los FP fueron destellos coloreados. En confirmación quedaron una cifra en el original 0179 y un intervalo sin aviso RGB en la copia CRF 26 de 0130. En la primera serie se concentraron en 0862, 0866 y 0887. Dos de los tres FP originales fueron cifras. El aviso no elimina el error.
- **Intervalos y cortes.** En confirmación las bandas incluyeron la referencia en 94/100, 88/94 y 63/70 lecturas completas, por orden original, CRF 18 y CRF 26. El ancho medio en originales fue 4,52 s. En la primera serie fueron 270/278, 255/262 y 177/188, con 4,64 s de ancho medio en originales. Ningún corte recibió una cifra. En los 20 cortes de confirmación hubo 6, 8 y 4 intervalos, de los cuales solo 4, 4 y 2 incluyeron la referencia. En los 80 cortes iniciales la incluyeron 10/28, 10/23 y 7/20. Las bandas no tienen cobertura estadística garantizada.

## Cómo se toma la decisión

La comprobación requiere meseta estable, ajuste, cuatro sectores y datos RGB suficientes. Se usa la misma trayectoria del pulpejo. El tiempo principal sigue siendo el cruce observado. La comprobación complementaria mide el primer cruce en verde y en luma aproximada (0,299 R + 0,587 G + 0,114 B) sin suavizado temporal adicional, para el conjunto y las seis parejas de sectores. Resta la mediana de los últimos 0,76 s por sector. Se examinan además los cuatro cruces sectoriales.

La proyección auxiliar emplea T50, T63 y T80 con la forma ajustada `p` y el tiempo del pico de palidez visible `t_pico`. Para cada fracción `L` calcula `((t_L^p − t_pico^p) / (−log10(1 − L)))^(1/p)` y toma la mediana. Esta proyección y los canales comparten imágenes y pueden equivocarse juntos.

Para un T90 observado `c`, se usa una tolerancia interna `m = max(0,15 s, 0,05 × c)`. Se exigen al menos dos cambios de color antes del cruce y dos desde él en la ventana de un margen a cada lado. Dos sumas deben quedar dentro de `m`. Ambas parten de la duración del cuadro del cruce más la diferencia absoluta entre cruce y ajuste.

1. La suma espacial añade la mayor desviación de sectores y parejas.
2. La temporal añade la mayor pausa local de color y la mayor diferencia del cruce con el verde, la luma o la proyección inicial.

La nueva vía para añadir una cifra requiere además un cruce de al menos 5 s, una limitación anterior por resolución o color repetido, identidad fiable, concordancia con el reposo, control vecino estable, ausencia de aviso RGB, fracción oculta estimada de hasta el 10 % y seguimiento de al menos tres veces el T90. Se mantienen las comprobaciones previas de contraste, concordancia entre parejas y estabilidad al alternar fotogramas.

### Decisiones tras las pruebas

El [plan de pruebas](Plan.md) separa la serie inicial de la confirmación. El primer candidato retiraba la cifra si el color se repetía en la segunda mitad, el canal más discrepante se apartaba más de dos márgenes y la proyección inicial se desviaba al menos medio margen en la misma dirección. Retiró una cifra correcta en CRF 26 (0912) y ninguna errónea. La compilación 31 conserva el aviso de discrepancia extrema, con los mismos límites, y mantiene esa cifra. Se repitió la primera serie completa y se comprobó que fue el único cambio de presentación frente al candidato.

En las 36 cifras de confirmación, contando archivos vinculados, el control local marcó 27 con apoyo limitado o discrepancia extrema. Incluyó los 8 errores y también 19 de 28 aciertos. Entre las 9 cifras respaldadas hubo cero errores. En la primera serie hubo un error entre las 29 cifras respaldadas. Se mantiene el aviso como información para revisar el vídeo. Usarlo como veto descartaría demasiadas cifras correctas.

También se ensayó una recodificación más a CRF 18 en las 14 copias con cifra de la confirmación, correspondientes a 12 escenas. Se consideró alerta perder la cifra o desplazarla más del margen interno. Doce perdieron la cifra, incluidos 4 de 5 errores y 8 de 9 aciertos. Se descartó recomprimir automáticamente en la app.

## Exportación

El CSV técnico conserva las primeras 105 columnas y añade doce al final. Las magnitudes temporales van en segundos desde la retirada o como duraciones y diferencias. Una celda vacía indica que no se pudo evaluar esa comprobación. Los campos de diagnóstico no habilitan por sí solos una cifra. Comprueba siempre `t90_presentacion`.

| Columnas | Interpretación |
|---|---|
| `cruce_verde_s`, `cruce_luma_s` | Tiempo al 90 % en verde y luma |
| `proyeccion_inicial_s` | Mediana de las proyecciones de los tres cortes anteriores |
| `pausa_local_s` | Mayor tramo sin cambio RGB simultáneo en las cuatro zonas cerca del cruce |
| `desviacion_zonas_s`, `desviacion_pares_s` | Máxima diferencia absoluta de los sectores y de las parejas respecto al cruce |
| `suma_espacial_s`, `suma_local_s`, `tolerancia_local_s` | Sumas espacial y temporal y su límite común |
| `cambios_antes_90`, `cambios_desde_90` | Recuentos de cambios en la ventana local |
| `apoyo_cruce_local` | `concordancia_local`, `apoyo_limitado` o `discrepancia_extrema` |

## Diseño y reproducción

Son **1.280 escenas sintéticas y 3.840 archivos**. La unidad de análisis es la escena. El original ya está codificado. Las dos copias H.264 (libx264, preset medium, CRF 18 y 26) se hicieron por separado a partir de este. Se comprobó la igualdad de todos los tiempos de cuadro con ffprobe. La referencia de duración resta al T90 programado el desfase entre la retirada continua y su primer fotograma observable. Los motores solo reciben rutas de vídeos.

La primera serie reunió 480 recuperaciones completas, 80 cortes y 400 controles. Una vez fijada la compilación 31, se usaron 200 completas, 20 cortes y 100 controles con semillas nuevas y el mismo generador. En ambas series, la mitad de cada estrato lleva guante y la mitad de los controles reproduce luz coloreada. El grupo lateral usa tiempos de 5,1 a 8,6 s, grabación posterior de 3,6 veces el T90 y CRF 6 en origen. No se usaron respuestas de observadores, vídeos particulares ni la reserva 2.1.5 en estos ensayos.

Desde la raíz de un clon con el historial de esta rama, en macOS con Swift, FFmpeg con libx264, ffprobe, NumPy y OpenCV, indica una carpeta de salida que todavía no exista. El ensayo genera los vídeos y compila cuatro versiones. Se usaron Swift 6.3.3, FFmpeg 9.1, Python 3.12.16, NumPy 2.5.5 y OpenCV 5.1.0. Las versiones de codificación y decodificación pueden afectar los resultados.

```bash
PYTHON=python3 THREADS=6 bash Research/Cruce12/ensayar.sh ../cruce12-nuevo
```

El programa compara la referencia `516237a`, el primer motor `69c31ad`, su interfaz `62beced` y la entrega `407c9e1`. Los resultados de la primera serie se guardan en `resultados/` y los de confirmación en `conf/resultados/` dentro de la carpeta nueva. En este informe se incluyen los siguientes archivos.

- [Primer candidato](resultados/primero.json), [entrega](resultados/entrega.json) y [errores de inicio y fin](resultados/extremo.json).
- [Confirmación](resultados/confirmacion/confirmacion.json), [errores de inicio y fin](resultados/confirmacion/extremo.json) y [sensibilidad a otra recompresión](resultados/confirmacion/sensibilidad.json).
- [Nueve casos de desarrollo del candidato](resultados/regresion.json) y [comprobación de entrega](resultados/regresion-entrega.json).
