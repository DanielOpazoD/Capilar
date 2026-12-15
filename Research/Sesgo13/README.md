# Capilar 2.1.13 · Retraso del T90 y repetición de color

**Decisión de entrega.** El cruce observado sigue siendo el tiempo principal. La compilación 33 ofrece un segundo cálculo, **T90 entre cambios**, para revisar algunas cifras. El origen de ambos es el primer movimiento de retirada del operador. El ajuste con asíntota libre sigue disponible como contraste separado. Se mantienen el pulpejo, la trayectoria, la referencia final, los cuatro cortes y el intervalo anterior.

El cálculo alternativo redujo la tendencia a medir de más en los originales de las tres series. En una copia comprimida de la réplica añadió un error que el cruce observado no tenía. Se incumplió el criterio de cero errores nuevos. La diferencia de error medio en los originales de cierre es compatible con una ganancia pequeña o nula. Estos ensayos técnicos no demuestran exactitud clínica ni ventaja frente a una persona.

## Qué se ve en la app

Abre **Ver T90 y motores**. Cuando hay dos valores, **Ver observado** y **Ver estimación** saltan a los respectivos momentos del mismo vídeo. La diferencia de la tarjeta se calcula con las dos cifras visibles. Los CSV conservan la diferencia previa al redondeo. Si falta información suficiente se omite la tarjeta. Una estimación más corta también puede equivocarse.

## Evaluación por archivo

Se simularon 1.600 escenas. Cada una dio un original ya codificado y dos copias H.264, CRF 18 y 26, generadas por separado a partir del original. Se verificó que las tres versiones compartían los tiempos de todos los fotogramas. Son 4.800 archivos relacionados. Cada fila compara los dos métodos sobre las mismas escenas de una calidad. Se evita sumar las copias como evidencia independiente.

- **Base** es el T90 observado de 2.1.12. Se conserva en 2.1.13. La flecha indica qué ocurriría al utilizar el T90 entre cambios donde está disponible y el observado en los demás casos. La comparación incluye todas las cifras.
- **Lecturas** incluye cifras e intervalos. **Revisadas** cuenta las cifras con segunda estimación. El error absoluto medio (EAM) y el sesgo medio usan los valores internos en segundos. Un sesgo positivo indica sobreestimación.
- **Fuera** cuenta un error si el valor interno o el visible a centésimas supera el margen técnico, el mayor de 0,15 s y el 5 % del tiempo de referencia. La referencia descuenta del tiempo programado la fracción de cuadro hasta la primera retirada observable. **FP** incluye cualquier lectura en un control, aunque sea un intervalo con aviso.

| Serie y calidad | Lecturas / completas | Cifras | Revisadas | EAM (s) | Sesgo (s) | Fuera | FP / controles |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cierre · original | 110/200 | 26 | 16 | 0,1367 → 0,1185 | 0,1237 → 0,0828 | 2 → 2 | 0/100 |
| Cierre · CRF 18 | 98/200 | 12 | 7 | 0,2215 → 0,1914 | 0,2163 → 0,1854 | 4 → 4 | 0/100 |
| Cierre · CRF 26 | 79/200 | 5 | 3 | 0,2218 → 0,2022 | 0,2218 → 0,1998 | 3 → 3 | 0/100 |
| Réplica · original | 214/400 | 42 | 19 | 0,1585 → 0,1447 | 0,1136 → 0,0879 | 6 → 5 | 1/200 |
| Réplica · CRF 18 | 200/400 | 24 | 7 | 0,2787 → 0,2735 | 0,1654 → 0,1520 | 9 → 9 | 2/200 |
| Réplica · CRF 26 | 141/400 | 9 | 2 | 0,3418 → 0,3352 | 0,3418 → 0,3352 | 5 → 5 | 1/200 |
| Desarrollo · original | 219/400 | 37 | 22 | 0,1250 → 0,0972 | 0,1124 → 0,0699 | 2 → 0 | 0/200 |
| Desarrollo · CRF 18 | 207/400 | 17 | 6 | 0,2060 → 0,1712 | 0,1719 → 0,1350 | 4 → 2 | 0/200 |
| Desarrollo · CRF 26 | 150/400 | 4 | 2 | 0,1117 → 0,1018 | 0,0636 → 0,0366 | 0 → 0 | 0/200 |

En los originales de cierre mejoraron 12 cifras, empeoraron cuatro y diez quedaron idénticas. El intervalo exploratorio del 95 % para el cambio del EAM fue de −0,0403 a +0,0025 s con 5.000 remuestreos pareados por escena. Las 26 cifras representan solo el 13 % de las recuperaciones completas. Hubo 84 intervalos sin cifra y 90 rechazos. La banda anterior incluyó la referencia en 107 de las 110 lecturas. Ninguno de los 20 cortes de cierre tuvo cifra, aunque hubo siete intervalos en originales. Ningún corte de las otras dos series recibió una cifra.

### En qué grupos cambió el error

| Originales de cierre | Cifras | Revisadas | Mejoran / empeoran | EAM anterior → alternativo (s) |
|---|---:|---:|---:|---:|
| Operador con guante | 12 | 6 | 5 / 1 | 0,1058 → 0,0938 |
| Sin guante | 14 | 10 | 7 / 3 | 0,1631 → 0,1398 |
| Varios dedos | 21 | 15 | 11 / 4 | 0,1199 → 0,0988 |
| Sin vecinos | 5 | 1 | 1 / 0 | 0,2071 → 0,2017 |
| T90 de al menos 5 s | 23 | 15 | 11 / 4 | 0,1377 → 0,1192 |
| T90 menor de 5 s | 3 | 1 | 1 / 0 | 0,1287 → 0,1134 |
| Grupo general | 7 | 2 | 2 / 0 | 0,1632 → 0,1528 |
| Contraste lateral inducido | 19 | 14 | 10 / 4 | 0,1269 → 0,1059 |

Los grupos se solapan. En cierre, 19 de las 26 cifras proceden de escenas con contraste lateral inducido, luz fija y poca compresión. El tamaño del resto de los grupos limita la interpretación. Los dos errores originales de cierre, 0246 y 0281, persistieron sin una segunda estimación. En desarrollo el EAM de las seis cifras rápidas aumentó de 0,0785 a 0,0815 s.

## Por qué se mantiene el cruce observado

En CRF 18 de la réplica, la cifra de 0430 entró en el margen y la de 0059 salió de él. El recuento se mantuvo en nueve errores. La escena 0059 simula tres dedos, operador sin guante y exposición variable. La retirada coincidió con la referencia. El tiempo real programado desde ese fotograma fue 5,758 s. El cruce observado dio 5,515 s y la interpolación 5,453 s. El error pasó de −0,243 a −0,305 s frente a un margen de 0,288 s. El verde, el ajuste y la proyección temprana apuntaban a un retorno posterior. Aquí la interpolación agravó un adelanto previo.

Se repitió únicamente esa escena variando la amplitud del cambio de exposición. Se mantuvieron la semilla, el movimiento, el ruido y la curva. Con factor 1 se reprodujeron los tres archivos originales byte por byte. En CRF 18, con exposición constante, el cruce fue 5,632 s y la interpolación se abstuvo. Con factor 0,5 pasó de 5,618 a 5,479 s. Con factor 1,5 solo hubo un cruce de 5,690 s y al invertir el cambio de exposición hubo un intervalo. La incidencia depende de la grabación y su codificación. Una sola escena no permite atribuir una causa general ni justifica cambiar los umbrales. Véase la [prueba de exposición](resultados/exposicion.json).

El único FP en originales de las tres series se debió a un destello simulado en 0351 de la réplica. También hubo intervalos falsos por destellos en las copias. La nueva estimación no se activó en esos controles. Se conservaron los FP anteriores.

## Cómo funciona y qué se descartó

La interpolación se aplica después de aceptar una cifra estable. Se excluyen rescates de meseta, luz compensada, cociente cromático local, aviso de reflejo y discrepancia extrema. El algoritmo sigue los píxeles que permanecen en la misma coordenada y cuadrante del pulpejo. Exige dos cambios observados que delimiten una repetición idéntica y una variación de al menos medio nivel RGB de la media de otras dos zonas durante la pausa. Un cambio de zona o la salida del disco corta la secuencia. Esta prueba no asegura que un mismo píxel represente exactamente el mismo tejido durante un movimiento.

La duración máxima del tramo es el menor valor entre 1 s y tres márgenes internos. Un margen interno equivale al mayor de 0,15 s y el 5 % del cruce observado. Se aplica interpolación lineal en los tiempos de cuadro de una ventana de un margen por lado más 0,10 s para el filtro. Se vuelve a calcular el cruce conjunto al 90 % con la proyección RGB y el filtro originales. Se excluyen pico y referencia final. Se exigen dos o más sectores con información, un tiempo posterior al T80, dentro de la banda original y separado del cruce observado por al menos medio cuadro y como máximo un margen. Se mantiene el intervalo original como incertidumbre del cruce observado. No se ha calibrado un intervalo independiente para la interpolación.

En las 131 cifras de las series anteriores de Cruce12, la mediana de los cuatro cruces por sector aumentó de 22 a 28 los errores de desarrollo. Usar solo fotogramas clave dejó huecos demasiado largos en las copias. Se ensayó la actualización por píxel en la compilación 32.

**Prueba adversa de redondeo.** Una curva suave muestreada en RGB de 8 bits puede producir repeticiones sin compresión. Con la elegibilidad forzada, la compilación 32 empeoró el tiempo en 130 de 240 señales actualizadas en cada cuadro. La compilación 33 exige que al menos un canal del píxel cambie más de un nivel al terminar la repetición. Así se conservaron intactas las 240 señales. En otras 240 con actualización escalonada cada cuatro cuadros, la compilación 33 cambió diez y mejoraron las diez. La protección reduce sensibilidad. En los originales de desarrollo se pasó de revisar 32 cifras a 22, y el EAM alternativo pasó de 0,0797 a 0,0972 s. En la réplica se pasó de 29 a 19 revisiones y de 0,1364 a 0,1447 s.

En las pruebas de señal adicionales, 150 curvas sin retención o con pausa compartida conservaron el tiempo. De 90 señales con retención artificial se revisaron 25 y el EAM bajó de 0,0643 a 0,0442 s. Estas pruebas aíslan la aritmética y omiten las decisiones de segmentación y aceptación.

## Exportación

Las columnas 118 a 122 se añaden al CSV técnico de Pulpejo. El valor principal se conserva en su columna anterior. Las cinco celdas quedan vacías en intervalos y en cifras sin estimación adicional.

| Campo | Significado |
|---|---|
| `t90_entre_cambios_s` | Segundo T90 en segundos desde la retirada |
| `entre_cambios_menos_observado_s` | Diferencia antes del redondeo. Un valor negativo indica un cruce anterior |
| `zonas_interpoladas` | Número de cuadrantes que aportaron tramos |
| `tramos_rgb_interpolados` | Recuento de tramos por píxel. Puede haber varios en el mismo cuadro |
| `mayor_tramo_rgb_s` | Duración del tramo más largo entre dos actualizaciones del píxel |

## Reproducción y datos

El [plan y su enmienda](Plan.md) separan desarrollo, réplica y cierre. La única modificación de cálculo entre las compilaciones 32 y 33 fue el requisito de un salto mayor de un nivel. Se añadió después de la primera serie y antes de leer la réplica. Se mantuvo sin ajustes posteriores. Los vídeos sintéticos de las tres series tienen semillas distintas y comparten generador. No se usó la reserva 2.1.5, material particular ni respuestas humanas para ajustar el método.

Las dos series de 640 se procesaron completas con la referencia y la compilación 32. En la 33 se reprocesaron todas sus cifras, incluidas las de controles. El resto se conserva tras comprobar que la nueva condición solo se ejecuta después de aceptar una cifra. En cierre se procesaron de principio a fin los 960 archivos con 2.1.12 y 2.1.13 compilación 33. El evaluador compara todos los campos anteriores, incluidos inicio, trayectoria, intervalo, rechazos y avisos.

Desde un clon con historial en macOS, usa una carpeta de salida nueva. Se necesitan Swift, Python 3, NumPy, OpenCV, FFmpeg con libx264 y ffprobe. El ensayo genera todos los archivos sintéticos y compila las versiones `d83b8c7`, `7113db0` y `45d100e`. La versión del codificador y del decodificador puede afectar los resultados.

```bash
bash signal-test.sh
PYTHON=python3 THREADS=6 bash Research/Sesgo13/reproducir.sh ../sesgo13-nuevo
```

- La compilación 33 incluye [desarrollo](resultados/prueba-protegido.json), [réplica](resultados/replica-protegido.json) y [cierre](resultados/cierre.json).
- La compilación 32 tiene [primera prueba](resultados/prueba.json) y [réplica](resultados/replica.json).
- El ensayo de redondeo conserva los resultados [sin protección](resultados/escalones.json) y [con protección](resultados/escalones-protegido.json).
