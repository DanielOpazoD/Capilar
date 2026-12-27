# Capilar 246–250 · Rellenos de 6 a menos de 8 segundos

[Panel con las dos curvas](Panel.html) · [Lecturas individuales](Tomas.csv) · [Criterios previos](Protocolo.md) · [Reproducción](Reproducir.md)

**Se mantiene el 244 como referencia de investigación.** El 250 completo mejoró la cobertura y el error medio del examen 251, pero introdujo una falsa medición en el archivo histórico. En una confirmación independiente hubo más aciertos a costa de mayor error medio. La aplicación instalada permanece intacta. Estas pruebas con simulaciones, fotografías y videos de desarrollo no validan el método en pacientes.

## Qué se observó

El objetivo es el tiempo desde que el operador empieza a retirar el dedo hasta recuperar el 90 % del cambio de color simulado del pulpejo. La decisión utiliza 9,9 s después de la retirada estimada. El valor numérico se conserva para el análisis. Cuando se acepta un cruce estimado en 8 s o más, el lector experimental muestra «≥8 s». Una abstención no equivale a ese resultado.

Una cifra válida exige que el cruce verdadero se haya producido a la hora de emitir el resultado. Una cifra en un control o emitida antes del cruce cuenta como falso positivo (FP). El acierto exige un error absoluto menor de 0,50 s. La cobertura incluye las pérdidas de seguimiento en el denominador. La precisión de tiempo es la proporción de aciertos entre cifras válidas. El error absoluto medio también se calcula entre las válidas.

## Prueba principal

El [examen 251](banco/README.md) incluyó 1.920 MP4 de 240 manos simuladas, 864 recuperaciones y 1.056 controles. Se registraron 1.902 perfiles. Entre 480 recuperaciones de 6 a menos de 8 s hubo 475 perfiles. Los pesos y la política quedaron [sellados](Sello.json) antes de la evaluación. La referencia 2.1.5 no se utilizó.

| Lector, 6 a <8 s | Cifras / 480 | Cobertura | Aciertos | Precisión de tiempo | Error absoluto medio |
|---|---:|---:|---:|---:|---:|
| 232 | 91 | 18,96 % | 82 | 90,11 % | 0,2154 s |
| 238 | 88 | 18,33 % | 79 | 89,77 % | 0,2087 s |
| 244 | 91 | 18,96 % | 82 | 90,11 % | 0,2154 s |
| 250 completo | 94 | 19,58 % | 85 | 90,43 % | 0,2102 s |

El 250 acertó en el 17,71 % de todas las recuperaciones lentas. Las tres mediciones adicionales, en tres manos, tuvieron un error medio de 0,111 s. El 244 dio tiempos en 34 manos con recuperaciones lentas y el 250 en 37. De las 386 omisiones del 250 en este tramo, la primera condición incumplida fue el cruce en 236, el margen óptico en 128, la geometría en ocho, la información óptica en ocho, la falta de seguimiento en cinco y otra discrepancia en una.

Los 30.000 remuestreos bayesianos por mano dentro de los grupos dan un intervalo central del 95 % de +0,13 a +1,47 puntos porcentuales en cobertura y de −0,0137 a +0,0002 s en error medio de los lentos. La diferencia de error es pequeña y compatible con ausencia de mejora. Los remuestreos solo reponderan las manos observadas.

En los 94 videos de 6 a menos de 8 s que midió el 250, responder siempre siete segundos habría dado 58 aciertos. El 250 obtuvo 85. La pendiente de la regresión del tiempo estimado frente al simulado fue 0,706. El intervalo de tiempos estimados sigue demasiado concentrado alrededor del centro en ese subconjunto. El panel separa los ocho tramos de 0,25 s.

| Grupo | Recuperaciones | Válidas 244 → 250 | Aciertos 244 → 250 | Error medio 244 → 250 |
|---|---:|---:|---:|---:|
| Examen completo | 864 | 197 → 200 | 180 → 183 | 0,1891 → 0,1868 s |
| Reto lento, contraste base | 192 | 15 → 17 | 11 → 13 | 0,3065 → 0,2877 s |
| Reto lento, contraste alto | 192 | 68 → 68 | 63 → 63 | 0,2075 → 0,2053 s |
| Confirmación adicional, solo lentos | 192 | 51 → 55 | 46 → 48 | 0,2079 → 0,2238 s |
| Histórico, todas las duraciones | 7.808 | 1.879 → 1.900 | 1.758 → 1.777 | 0,2007 → 0,2020 s |

El reto de contraste es un subconjunto del examen. Las restantes 96 recuperaciones lentas del examen proceden de los otros bancos. La [confirmación](banco/Confirmacion.md) utilizó 384 MP4 adicionales de 48 manos y la misma política congelada. La cobertura en ese grupo aumentó del 26,56 % al 28,65 % y los aciertos entre válidas bajaron del 90,20 % al 87,27 %. Hubo dos aciertos entre las cuatro incorporaciones. No hubo FP en los 1.056 controles del examen ni en los 192 de la confirmación, ni errores de un segundo en estos dos grupos.

## Qué impide adoptar la ampliación

En las 17.856 lecturas históricas por motor, con variantes comprimidas y 10.048 controles, los FP pasaron de tres a cuatro y los errores de al menos un segundo de nueve a diez. Se compararon los identificadores individuales. El único incumplimiento del protocolo principal fue **un FP histórico nuevo**, suficiente para descartar la ampliación. No se reajustó la política al verlo.

La [pareja del banco 215](Pareja.json) tiene una pausa, dos dedos y ninguna mano enguantada. Con la recuperación completa, el T90 simulado fue 7,636 s y el candidato estimó 7,726 s. En la detención gemela, a los 9,75 s solo se había recuperado el 89,42 %. El 250 estimó 7,600 s y asignó un 97,15 % al cruce. En ambas escenas el margen respecto de la falange superó dos unidades de dispersión. El reloj y los testigos coincidieron incluso cuando la señal era insuficiente. El 244 se abstuvo en las dos. Las curvas interactivas son las trayectorias latentes del simulador, no valores que el algoritmo pudiera observar.

### Análisis posterior del reloj aislado

El [lector conservador](lectorConservador.py) conserva exactamente la admisión y la hora de decisión del 244. Solo cambia el tiempo calculado con la corrección del 250, limitada en este grupo a 0,018 s. Los tres FP históricos permanecen y no aparece ninguno adicional por construcción. Se verificó cada fila y se volvieron a procesar los dos archivos del fallo.

| Casos compartidos | Válidas | Aciertos 244 → reloj aislado | Error 244 → reloj aislado |
|---|---:|---:|---:|
| Examen, 6 a <8 s | 91 | 82 → 82 | 0,2154 → 0,2135 s |
| Examen, todas las duraciones | 197 | 180 → 180 | 0,1891 → 0,1879 s |
| Confirmación | 51 | 46 → 46 | 0,2079 → 0,2074 s |
| Histórico | 1.879 | 1.758 → 1.760 | 0,2007 → 0,2004 s |

La ganancia media en los lentos del examen es de aproximadamente dos milésimas de segundo y la cobertura queda igual. Esta comparación exploratoria no cambia el veredicto sobre el motor completo.

## Las cinco propuestas

1. **246 · Captura.** Se añadió al código del iPhone una [protección opcional del rojo](Captura246.md) antes del bloqueo. Solo se activa con alerta persistente y verde suficiente. Pasó 32 comprobaciones de señales y la compilación para dispositivo sin firma. Falta medir su efecto en un teléfono físico.
2. **247 · Color.** Una regresión robusta usa el reposo, las diferencias RGB, la dispersión espacial, el recorte y los testigos para estimar el cambio medio de color bajo luz constante. En los 475 perfiles lentos disponibles, el [error medio del cambio de verde](EfectoColor.json) fue de 10,72 niveles de 255 en el centro, 9,43 al restar la referencia y 2,12 tras reconstruir. El objetivo es el cambio medio de 13 zonas en la simulación. No se recuperan los píxeles originales ni se garantiza invertir la compresión.
3. **248 · Identidad del tejido.** El lector compara cuatro sectores registrados para medir sensibilidad. El [seguimiento nativo experimental](tejido/README.md) de textura central se probó aparte sobre imágenes reales con oclusiones generadas. La versión estricta evitó admisiones en 2.016 sustituciones u oclusiones pero retuvo 635 de 835 aciertos limpios. Recuperar puntos restableció 835 con una admisión falsa y un borde contaminado. Se dejó fuera del lector. Son errores de posición, distintos de los FP de T90.
4. **249 · Probabilidades.** Se aprendió P(meseta dado cruce) y P(detención dada ausencia de cruce). En 1.902 perfiles del examen, las inversiones de orden entre meseta y cruce pasaron de 210 a cero. El Brier de cruce pasó de 0,11525 a 0,11394 y el de meseta de 0,11341 a 0,11182. Menor es mejor. La meseta requiere cruce, déficit final absoluto ≤5 % y rango ≤2 % en cinco ventanas. La coherencia lógica no garantiza calibración individual.
5. **250 · Especialistas.** Ocho redes y cuatro familias combinaron aumento de contraste tenue y discriminación de detenciones. Se usaron 6.285 perfiles de entrenamiento y 1.915 de selección. El [experimento en cuatro GPU L4](nube/README.md) completó 25.600 pasos. En desarrollo la política nueva añadió seis tiempos lentos acertados. La combinación usa margen diferencial respecto de falange y desacuerdo temporal. Las [consultas a Opus y Neon](Colaboracion.md) se hicieron sin compartir grabaciones.

La factura definitiva puede cambiar. La estimación con espera es USD 0,4300 en la ronda y USD 27,1488 acumulados desde el ciclo 77 de USD 100 autorizados. [Cierre de recursos y permisos](nube/Cierre.json) verificado.

## Siguiente hipótesis

Estudiar si una misma decisión sobrevive al pasar de la captura previa al codificador al MP4, especialmente en pares de detención y cruce con contraste tenue. Separar el efecto de la compresión del efecto de las referencias de iluminación. Mantener fija la admisión conservadora hasta comprobar la propuesta en nuevas manos y controles independientes.
