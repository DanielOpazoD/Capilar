# Capilar 36 · Cuánto video hace falta después de la recuperación

**Resultado experimental.** Es posible conservar algunas mediciones con menos de cinco segundos de video adicional. Con tres segundos después de recuperar el 99 % del color simulado, Capilar 36 midió 73 de 320 maniobras y acertó en 55. Capilar 35 con su protección midió 23 y acertó en 8. Capilar 36 se abstuvo en 247 de 320. El problema principal sigue siendo reconocer los rellenos lentos. La parada automática tiene errores que impiden recomendarla.

Las aplicaciones para iPhone y Mac conservan su motor. No se emplearon videos personales, pacientes ni la reserva 2.1.5. La evaluación es sintética, sin validación clínica ni comparación con personas.

## Qué segundo se está contando

El **T90** se mide desde el primer movimiento de retirada del dedo del operador hasta el instante en que queda el 10 % del déficit del tejido del pulpejo presionado. Se mantiene el origen aunque la zona tarde en quedar descubierta. La medición primaria de 36 no necesita el color previo a la presión como referencia.

El **tiempo extra** describe cuánto más se grabó. Como la curva puede aproximarse indefinidamente al reposo, elegimos **T99** como sustituto del final prácticamente completo en estas simulaciones. No conocemos la correspondencia entre ese instante y el final que percibiría un observador. Por eso también cortamos los archivos tomando T90 como referencia. El T99 simulado fue posterior al T90 en una mediana de 3,81 s en el examen. La diferencia varía con la forma y la duración de la curva.

La verdad del simulador solo determina los cortes y la evaluación en el examen. El lector recibe una grabación sin saber qué corte es, si hay recuperación o qué tiempo debería medir. La modalidad secuencial revisa un segundo a la vez, sin conocer el final real.

## Examen de grabaciones recortadas

[Plan y ampliaciones](Plan.md) · [Inventario](datos/integridad.json) · [Resultados por duración](datos/resultado.json) · [Desglose de errores](datos/desglose.json)

En el examen se usaron 160 manos nuevas, 320 recuperaciones y 320 controles sin recuperación en el objetivo. Las mismas películas se cortan a diferentes instantes. Un acierto exige error absoluto **estrictamente inferior a 0,50 s**. La cobertura divide las cifras por las maniobras observables. La precisión de la tabla divide los aciertos por las cifras emitidas. El error absoluto medio se calcula entre las cifras.

| Tiempo extra tras el T99 | Maniobras | Cifras 35 → 36 | Aciertos 35 → 36 | Cobertura 36 | Precisión 36 | Error medio 36 |
|---|---:|---:|---:|---:|---:|---:|
| 1 s | 320 | 15 → 50 | 6 → 39 | 15,6 % | 78,0 % | 0,38 s |
| 3 s | 320 | 23 → 73 | 8 → 55 | 22,8 % | 75,3 % | 0,35 s |
| 4,5 s | 320 | 32 → 74 | 11 → 56 | 23,1 % | 75,7 % | 0,40 s |
| 5 s | 320 | 32 → 73 | 10 → 59 | 22,8 % | 80,8 % | 0,31 s |
| 7,5 s | 315 | 47 → 71 | 13 → 53 | 22,5 % | 74,6 % | 0,40 s |
| 10 s | 312 | 69 → 71 | 20 → 55 | 22,8 % | 77,5 % | 0,43 s |

Trece cortes positivos y sus trece controles emparejados excedían los 40 s totales y se excluyeron del denominador correspondiente. Los tres cortes breves sumaron 150 aciertos en 197 cifras sobre 960 intentos. En los tres cortes de 5 a 10 s hubo 167 aciertos en 215 cifras sobre 947 intentos. Son repeticiones de 320 maniobras. En el primer grupo, 98 de 320 maniobras tuvieron alguna lectura, 72 acertaron en la primera lectura disponible y 43 tuvieron dos cifras consecutivas correctas separadas por 0,25 s o menos. Esta comparación utiliza tiempos de corte conocidos por el evaluador. No simula una orden de detener la cámara.

Con 5.000 remuestreos por mano, la cobertura en los cortes breves fue de 20,5 % (intervalo del 95 % de 16,6 a 24,5 %), la precisión de 76,1 % (67,0 a 84,2 %) y el error medio de 0,38 s (0,30 a 0,48 s). Con 5 a 10 s las cifras respectivas fueron 22,7 % (18,5 a 26,9 %), 77,7 % (69,8 a 84,9 %) y 0,38 s (0,30 a 0,48 s). Estos datos no demuestran equivalencia ni un tiempo óptimo universal.

### Si el operador deja de grabar cerca del T90

| Extra tras el T90 | Cifras / 320 | Aciertos | Error medio | Cifras en 114 lentos de 6 s o más |
|---|---:|---:|---:|---:|
| 1 s | 9 | 3 | 0,86 s | 0 |
| 2 s | 42 | 31 | 0,48 s | 0 |
| 3 s | 46 | 31 | 0,44 s | 1 |
| 4,5 s | 63 | 45 | 0,45 s | 4 |
| 5 s | 58 | 44 | 0,38 s | 5 |
| 10 s | 72 | 54 | 0,37 s | 9 |

Con una duración elegida al azar entre 3,25 y 17,25 s tras la retirada, independientemente del tiempo de relleno, se observaron 270 cruces antes del corte. Hubo 64 cifras y 51 aciertos, con error medio de 0,41 s. Las 50 recuperaciones restantes acababan después del corte y ninguna recibió cifra.

### Qué se gana y qué se pierde frente a 35

| Lector sobre los 1.907 cortes pos-T99 | Cifras | Aciertos | Aciertos entre cifras | Error absoluto medio |
|---|---:|---:|---:|---:|
| 35 con la protección de 21,25 s | 218 | 68 | 31,2 % | 0,95 s |
| 35 sin protección, solo diagnóstico | 889 | 339 | 38,1 % | 0,94 s |
| 36 sin límite de dispersión, solo diagnóstico | 1.047 | 544 | 52,0 % | 0,76 s |
| **36 principal** | **412** | **317** | **76,9 %** | **0,38 s** |
| 36 con doble confirmación | 397 | 303 | 76,3 % | 0,39 s |

Los lectores seleccionan grupos muy diferentes. Solo 19 cortes pos-T99 tuvieron cifras tanto en 35 protegido como en 36. En esos 19 se redujeron los aciertos de 9 a 6 y el error medio subió de 0,64 a 0,73 s. Frente a 35 sin protección, en los 241 cortes comunes se pasó de 147 a 171 aciertos y de 0,49 a 0,44 s. El resultado global combina la precisión del reloj con el efecto de abstenerse. No significa que cada tiempo individual haya mejorado.

### Errores y abstenciones

Con 3 s después del T99, entre 114 maniobras lentas hubo 11 cifras, 7 aciertos y 0,34 s de error medio. En los 103 rechazos hubo 49 por incertidumbre, 36 por seguimiento o identidad, 17 por evidencia insuficiente de cambio local y uno por final incierto. Entre las 320 maniobras de todas las duraciones se abstuvo en 247 por esos mismos motivos, respectivamente 98, 92, 35 y 22.

En el total de cortes pos-T99 de los lentos, 36 acertó en 33 de 61 lecturas sobre 671 intentos. El lector 35 protegido acertó en 67 de 200. De 6 a menos de 8 s el nuevo lector solo acertó 9 de 28 cifras, con error medio de 0,71 s. Desde 8 s acertó 24 de 33 con 0,34 s. Se perdió cobertura de los lentos. El límite de dispersión favorece las recuperaciones rápidas.

### Controles, cortes prematuros y estabilidad

- Una falsa alarma es una cifra cuando el pulpejo objetivo no se recupera. Se evaluaron 4.467 cortes de 320 controles diferentes. En 35 protegido hubo dos archivos con una alarma cada uno y en 36 ninguno. La unidad independiente es la familia. Cero eventos en 160 familias deja un límite superior unilateral del 95 % de aproximadamente 1,85 % por familia bajo muestreo independiente del mismo simulador.
- Una cifra prematura se cuenta aparte cuando el video termina antes del T90 del tejido. Al cortar medio segundo antes, hubo 0/320 en 36, 0/320 en 35 protegido y 4/320 en 35 sin protección. Al omitir el límite de dispersión de 36 apareció una cifra prematura. En calibración también se observó un fallo con el lector principal.
- [Prueba de estrés](datos/rampas.json). Otras 64 familias, cada una con un T90 entre 12 y 18 s y una rampa incompleta, se cortaron a 5, 8 y 10 s tras la retirada. No se emitieron cifras en los 384 cortes.
- Al pasar de T90 +3 s a T90 +10 s, solo 39/320 archivos tuvieron cifra en los dos cortes. La mediana del cambio absoluto fue 0,13 s y la de la pendiente absoluta 0,019 s/s. Nueve superaron 0,25 s de diferencia y 40 archivos cambiaron de admisión. Desde T99, entre +3 y +10 s hubo 52/312 con ambas lecturas y cambio mediano de 0,079 s. Los objetivos de las medianas se alcanzaron en el subconjunto común, con poca cobertura.

## Parada automática sin conocer el T99

[Resultados de la simulación secuencial](datos/secuencia.json) · [Comprobación posterior](datos/revision.json)

Se generaron 80 manos independientes, cada una con un archivo positivo y un control de 35 s de duración total. Hay 20 recuperaciones por estrato. El [lector secuencial](secuencia36.py) analiza prefijos de la grabación cada segundo desde el segundo 4. Necesita dos cifras sucesivas con doble confirmación, diferencia de T90 de hasta 0,25 s, diferencia de inicio de hasta 0,12 s y localización inicial del pulpejo a medio radio o menos. La primera pareja que cumple esas condiciones determina el aviso. El instante se expresa en segundos de grabación, sin incluir cálculo.

| Momento del primer aviso | Lecturas | Aciertos | Error medio |
|---|---:|---:|---:|
| Antes del T90 | 0 | 0 | — |
| Desde el T90 hasta antes del T99 | 4 | 0 | 2,20 s |
| Desde el T99 hasta antes de 5 s más | 9 | 7 | 0,30 s |
| Entre 5 y 10 s tras el T99 | 3 | 3 | 0,15 s |
| Más de 10 s tras el T99 | 2 | 0 | 2,14 s |
| **Total con aviso** | **18/80** | **10** | **0,90 s** |

No hubo avisos en 80 controles. En 62 maniobras faltó un acuerdo suficiente. Solo una de las 40 recuperaciones desde 5 s obtuvo aviso y fue incorrecto. El recuento de nueve lecturas dentro del plazo deseado requiere conocer el final verdadero al evaluar. Durante el uso, el operador no sabría distinguirlas de las cuatro anticipadas respecto al T99.

Al repetir dos segundos después del aviso, 17 casos todavía tenían video disponible. De ellos, 10 mantuvieron una cifra confirmada a 0,25 s o menos de la anterior, con 7 aciertos iniciales. Dos de las cuatro cifras erróneas anteriores al T99 seguían pareciendo estables. Sobre estas mismas grabaciones, 79 permitían evaluar tanto T99 +3 como T99 +7 s. A +3 s hubo 8 aciertos en 14 lecturas y a +7 s hubo 11 en 14. Son análisis posteriores. No se usaron para modificar la regla.

**Decisión.** La herramienta principal lee el archivo recibido. La simulación de parada es independiente y no se ha integrado en la cámara. No hay evidencia suficiente para aconsejar detener una grabación real al primer aviso ni para fijar un mínimo universal.

## Representación y entrenamiento

Gemini 4 Neon, con esfuerzo XHigh, sugirió contrastar el uso del final de la grabación como referencia y probar si el reloj se mueve al agregar segundos. La nueva consulta a Fable 5.2 con esfuerzo máximo quedó bloqueada por su límite de uso. Se conservaron sus observaciones de la ronda anterior. No se enviaron videos personales.

1. [Registro](observar36.py). Cada prefijo se recorta antes de detectar el movimiento, localizar el contacto, comprobar la identidad y registrar colores. Se conservan las dos mallas de pulpejo, la falange y el fondo. La nueva vía requiere 24 muestras útiles y seguimiento de al menos 2,40 s desde la retirada, además de los controles anatómicos. La malla de la red llega hasta 21,25 s. Un archivo más largo puede influir en el seguimiento retrospectivo. El máximo de lectura es de 40 s.
2. [Formación](datos36.py). Se reutilizaron 10.921 trayectorias de formación previas en cuatro duraciones aleatorias, independientes del T90. De las 43.684 vistas, 10.543 terminaban antes del T90. La rama de prefijo recibió tres entrenamientos de 21 épocas. Si el cruce está por delante, la [pérdida](red36.py) solo exige probabilidad en el futuro para la distribución del T90. Se supervisan también la presencia de la señal, la curva observada y el estado de recuperación. Se penaliza la deriva entre dos vistas posteriores al cruce. Los prefijos de entrenamiento provienen de trayectorias ya registradas, una diferencia importante frente a la relocalización completa del examen.
3. [Rama causal](causal36.py). Dos entrenamientos de 24 épocas usan diferencias de color con la falange y el fondo en el mismo instante, diferencias respecto a instantes anteriores y convoluciones hacia atrás. Esta rama no usa la media del final como color de reposo. Su causalidad se aplica a la serie ya registrada. El seguimiento espacial, el suavizado y la otra rama pueden consultar todo el prefijo disponible.
4. [Decisión](politica36.py). Se promedian ambos tiempos. La falta de evidencia local, la probabilidad de cruce futuro y el desacuerdo impiden emitir una cifra. Se combina la dispersión de la distribución temporal, el desacuerdo con la rama causal y el cambio al ocultar los últimos 0,78 s de la malla. El límite de 0,60 es una puntuación interna, sin garantía de error por debajo de 0,60 s. Para la [elección](datos/desarrollo.json) se usaron las primeras 64 familias de desarrollo. Se congelaron [modelos y política](congelado36.sha256) antes de puntuar.
5. [Intervalos](fijar36.py). De las últimas 32 manos de desarrollo, 19 tuvieron alguna cifra pos-T99. Se tomó por mano su peor error relativo a la dispersión entre esas ventanas y se usó el estadístico de orden 18 de 19 para el intervalo experimental nominal del 90 %. Entre las 412 lecturas pos-T99 del examen cubrió la referencia en 403 (97,8 %), con semiancho mediano de 1,27 s. Es un intervalo amplio, sin garantías externas.
6. [Controles de reproducción](referencia36.py). Se comprobaron hashes y familias. De los cortes de examen se reprodujeron 200 como MP4 independientes sin recomprimir. Se verificaron decisiones anatómicas y matrices. Para la comparación con 35 se recortaron también los MP4 potencialmente admisibles en su vía de 10 s. El requisito adicional de 21,25 s corresponde al lector 35 protegido.

## Cómo probarlo en este equipo

Requiere el entorno y los artefactos locales de [35](../Tejido35/README.md). Los modelos entrenados y archivos de video permanecen en `build/r36`, fuera de Git. Desde la raíz de Capilar se puede ejecutar lo siguiente.

```bash
export PYTHON="$PWD/../work/env/bin/python"
cd Research/Final36
./verificar.sh
. ./entorno.sh
"$PYTHON" analizar36.py /ruta/video.mp4
"$PYTHON" analizar36.py /ruta/video.mp4 --confirmar-meseta --traza /tmp/diagnostico36.json
"$PYTHON" secuencia36.py /ruta/video.mp4
"$PYTHON" ventana36.py /tmp/Capilar36.html
```

[analizar36.py](analizar36.py) devuelve el instante de retirada, T90 desde la retirada, instante final e intervalo cuando admite una medición. En caso contrario indica el motivo. La traza de diagnóstico se guarda en un archivo nuevo y sus estimaciones internas no son resultados aceptados. La opción de doble confirmación exige que ambos modelos asignen más de 50 % al estado de recuperación del 99 % y que todo el intervalo quepa en el seguimiento. La [visualización](ventana36.py) se genera desde el JSON en Git, sin cargar pesos ni videos.

En 10 recortes de desarrollo pos-T99 +3 s con trayectoria, después de calentar ambos motores y alternando el orden, la [mediana local](datos/tiempo.json) de análisis fue 0,390 s en 35 y 0,398 s en 36. Estos tiempos corresponden a un archivo en Mac. La prueba secuencial vuelve a calcular el seguimiento y cuesta más. No se midió rendimiento en iPhone.

[reproducir.sh](reproducir.sh) reconstruye el ensayo en una copia con los bancos previos y sin política 36 existente. Reentrenar con MPS puede cambiar los pesos y resultados. [verificar.sh](verificar.sh) usa los hashes originales y las pruebas de regresión. En el CSV, `T` y `rest` son los tiempos verdaderos T90 y T99, `duration` el tiempo de video disponible desde la retirada, `raw` y `prev` son 35 sin y con protección, `candidate` es 36 antes del límite de dispersión, `final` es el resultado principal y `strict` la doble confirmación. Las casillas vacías indican abstención o un comparador no aplicado. El reloj 35 sin protección se evaluó en el examen principal y no en los cuatro cortes extra de T90.
