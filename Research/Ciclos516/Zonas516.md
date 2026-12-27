# Capilar 516 · Del déficit local al T90 de la superficie

**Pregunta.** Si el centro recupera el color antes que el resto del área comprimida, ¿cuándo ha recuperado el conjunto el 90 % del contraste? El reloj 516 estima primero la trayectoria de cada celda visible. Después busca el cruce de la curva que resulta de combinarlas. Una celda que llega pronto puede dejar muy poco déficit mientras otra conserva una fracción grande. La mediana de sus tiempos pierde esa información.

## Qué se observa

[datos470.sample](../Ciclos468/datos470.py) obtiene 19 muestras nominales de 0,5 a 9,5 s desde la retirada estimada. Cada ventana tiene ancho propio, por lo que su centro difiere del momento de disponibilidad. La matriz individual tiene 372 canales. Las columnas 248 a 363 permiten leer 25 celdas en una malla 5 × 5 orientada por el eje del dedo y cuatro referencias laterales. Cada celda representa un parche de 5 × 5 píxeles de la malla alineada. Se conserva el índice al mover la malla según el seguimiento. La deformación local y los errores de seguimiento pueden hacer que el parche cubra otro tejido.

Las **13 zonas del simulador** intervienen en la generación del fenómeno. Las **25 celdas de imagen** son muestras de la señal ya proyectada, iluminada, registrada y codificada. Una misma celda puede mezclar varias zonas. El lector carece de acceso a las zonas generadoras. El contraste entre ambas representaciones solo es interpretable por distribución o con una proyección espacial explícita.

## Método y salidas

1. Restar al contraste logarítmico verde menos 0,75 veces rojo la mediana de las referencias utilizables. Exigir al menos dos referencias, soporte central y una huella de blanqueamiento inicial. La transformación exponencial suave posterior es una hipótesis óptica.
2. Con las 16 muestras nominales hasta 8 s, ajustar cada celda con amplitud libre y pesos atenuados para saltos aislados. Se comparan 1.992 curvas de recuperación con distintas latencias, tiempos y formas exponenciales, de Hill y biexponenciales. Cada trayectoria empieza en déficit 1 y alcanza 0,1 en su T90. Los ajustes plausibles contribuyen según su error. Este banco presupone recuperación y por eso el tiempo se interpreta como hipótesis condicional.
3. Exigir al menos seis celdas estables, dos de ellas centrales. Combinar las curvas de déficit por amplitud acotada, ruido y error de ajuste. Congelar curvas y pesos antes de las tres últimas ventanas. Interpolar el primer cruce del déficit 0,1 en la curva agregada. Si queda fuera de la ventana observable, el reloj global queda vacío.
4. Verificar con el soporte común de 8 a 9,5 s que el déficit final ha descendido en centro y periferia, concuerda con la proyección y conserva margen sobre el ruido. Se puede perder la corroboración sin alterar el reloj. Estos controles regionales comparten óptica, seguimiento y referencias.

En [zonas516.py](zonas516.py), `times` guarda la media de los T90 compatibles por celda, con huecos en las rechazadas. `spread` es su rango intercuartílico. `width` resume la dispersión dentro de cada ajuste. `curve` es la trayectoria global de déficit estimada, incluida la proyección final. `time` y `center` son los cruces agregados global y central. `agreement` indica la masa de celdas con tiempo local ≥8 s. `coverage` mide la fracción de peso con soporte común final. `event` y `late` son puntuaciones heurísticas sin calibrar. `confirmed` significa corroboración óptica interna. La política del lector decide si corresponde informar un resultado.

## Desarrollo histórico

Se reanalizaron 160 manos sintéticas de los bancos anteriores, con tres trayectorias y tres codificaciones por mano. Los archivos dentro de una mano están correlacionados. Se exploraron reglas en estos mismos datos. La reserva 2.1.5 y el examen 520 quedan fuera de este análisis.

| Banco | Llegadas | Hipótesis globales en llegadas | Llegadas corroboradas | Detenciones corroboradas por error | Nulas corroboradas por error | Falsas prolongaciones | Falsas cifras cortas |
|---|---:|---:|---:|---:|---:|---:|---:|
| 502 | 192 | 153 | 69 | 10 | 0 | 3 | 10 |
| 508 | 144 | 126 | 56 | 5 | 0 | 3 | 8 |
| 514 | 144 | 124 | 66 | 2 | 0 | 6 | 6 |
| Total | 480 | 403 | 191 | 17 | 0 | 12 | 24 |

Las dos últimas columnas simulan usar el lado de 8 s del reloj 516 en las llegadas corroboradas. Las detenciones y nulas tienen el mismo denominador que las llegadas de cada banco.

Error absoluto medio en segundos sobre las mismas llegadas con hipótesis de los cuatro métodos, se corroboren o no. Se incluye el extremo de 8,5 s.

| T90 programado | Archivos comparables | Curva global | Mediana local | Curva central | Reloj neuronal histórico |
|---|---:|---:|---:|---:|---:|
| Todos | 373 | 0,559 | 0,619 | 0,690 | 0,483 |
| 7 a 8,5 s | 264 | 0,554 | 0,630 | 0,696 | 0,341 |

La curva agregada mejora sobre las dos reducciones espaciales ensayadas. El reloj neuronal histórico sigue ofreciendo menor error en el conjunto. Los 17 controles detenidos corroborados y 12 falsas prolongaciones muestran el riesgo de aceptar la malla de forma autónoma. Se recomienda usarla como evidencia adicional, verificar el seguimiento y exigir acuerdo con otros relojes antes de ampliar cobertura. Evidencia de simulación, sin validación clínica.

## Reproducción

Desde `Research/Ciclos516` con el entorno del proyecto y los archivos históricos de entradas y evaluación.

```bash
source entorno.sh
"$P" -B -m unittest pruebasZonas516 pruebas519
"$P" -B pruebasZonas516.py --historia
```

[La auditoría 519](restaurar519.py) se ejecuta por separado tras el sello y la evaluación. Compara las celdas de cada versión comprimida con su pareja sin pérdida cuando ambas máscaras son válidas. El MAE se expresa en unidades de contraste logarítmico relativo a las referencias, con el recorte de la entrada de la red. El conjunto de ocho predicciones se promedia antes de calcular el error. La diferencia entre el conjunto y la observación se promedia por mano y se remuestrea 10.000 veces por mano. Una diferencia negativa favorece la restauración. Se informa también el subconjunto con retirada estimada coincidente y el tramo nominal de 8 a 9,5 s. Los cambios del parche seguido o de las referencias entre codificaciones pueden contaminar esas diferencias.
