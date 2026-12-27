# Capilar 660 · Corrección del color medio del pulpejo

[Explorar una toma simulada](Luz665.html) · [Resultados de desarrollo](Colordesarrollo.csv) · [Pesos](PesosColor660.json)

## Una sola toma, dos reconstrucciones

El estimador 609 describe el cambio de cada zona respecto al reposo. En la ronda anterior, 654 mejoró el color medio durante recuperaciones completas con iluminación cambiante. En los reflejos y algunas sombras, trasladar sus predicciones a todas las zonas podía introducir color donde la simulación no atribuía cambio alguno al tejido.

La fusión aplica la misma corrección a las 13 zonas en cada instante. Conserva así la distancia entre cualquier pareja de zonas de 609. Cambia la media de los tres canales en función de lo que ven ambas redes. Se trabaja con 22 × Δlog(R/G), 22 × Δlog(B/G) y 22 × Δlog(G). La estimación es relativa al tejido en reposo.

Si A es el mapa de 609 y B el de 654, la reconstrucción H en el instante t y la zona j se define así.

```text
D(t)   = media_zonas B(t) − media_zonas A(t)
H(t,j) = A(t,j) + w × D(t)     con 0 ≤ w ≤ 1
```

El peso w es uno por toma, común a los 101 instantes y los tres canales. Se evalúa retrospectivamente. Esta restricción evita que una conmutación entre modelos parezca una transición tisular. Si la iluminación cambia varias veces, un solo peso podría corregir de manera insuficiente una parte del vídeo.

## Cómo se aprende w

1. La entrada del selector contiene 77 rasgos. Incluyen la concordancia inicial de las reconstrucciones, su diferencia en el tiempo, la forma espacial, el movimiento, la textura y el cambio de los ocho testigos. La máscara de posición permite prescindir de datos del giroscopio.
2. Para el ajuste se conoce T, el mapa bajo luz fija del simulador. En los pesos 0, 0,25, 0,5, 0,75 y 1 se calcula la derivada de la pérdida absoluta por zona. Es la media de D × signo(H − T), donde signo(0) vale cero. Para estabilizarla se divide por la media de |D| y se pondera cada muestra por esa misma magnitud.
3. Cinco regresores de árboles estiman esas derivadas en una toma aislada. Se ordenan las predicciones para respetar la convexidad. El primer cambio de derivada de negativa a positiva, interpolado por tramos, sitúa el mínimo. Si todas son positivas se conserva la media de 609. Si todas son negativas se usa la media de 654.
4. Se entregan 103 rasgos a la siguiente etapa, incluidos w, las derivadas, la ganancia estimada y la proyección temporal de la reconstrucción. El peso y la ganancia estimada carecen de calibración probabilística. El cruce de la proyección es un rasgo interno. El valor 10,1 en ese rasgo indica ausencia de cruce respaldado por el contraste inicial y por cuatro de cinco muestras. El reloj final decide por separado si emite un T90 en los primeros 8 segundos.

La etiqueta de escenario, la causa, el origen, el tiempo programado y las contrapartes de una familia quedan fuera de la lectura. El ajuste del selector usa 36.864 exposiciones de las 1.536 familias generales de e658 y f658. Las series g659 y h659 se usaron para comparar resultados de desarrollo. Estos grupos se habían empleado en la ronda anterior. La confirmación de esta ronda requiere familias distintas.

## Verificación en desarrollo

Errores absolutos por zona en las 1.536 familias generales de g659 y h659. Se promedian 101 instantes, 13 zonas y tres canales en escala logarítmica. Las tres exposiciones de la misma familia son correlacionadas. La tabla de desarrollo también informa los intervalos descriptivos de diferencias entre métodos, tras promediar las exposiciones dentro de cada familia.

| Escenario | 609 | 654 | 660 | Peso medio de 654 |
|---|---:|---:|---:|---:|
| Llegada | 0,04491 | 0,03748 | 0,03131 | 39,6 % |
| Llegada con deriva de luz | 0,06326 | 0,04005 | 0,03781 | 55,7 % |
| Recuperación parcial con luz | 0,04705 | 0,05744 | 0,04253 | 33,5 % |
| Sombra | 0,04316 | 0,08209 | 0,03323 | 18,0 % |
| Reflejo | 0,00068 | 0,06435 | 0,00080 | 2,1 % |
| Cambio extendido a los testigos | 0,00007 | 0,02963 | 0,00010 | 0,4 % |
| Conjunto de ocho escenarios | 0,02667 | 0,04922 | 0,02130 | 21,0 % |

El error disminuyó frente a 609 en seis escenarios y aumentó ligeramente en reflejos y cambios extendidos. El error de la forma espacial de 660 coincide por construcción con el de 609. Una mejora cromática por sí misma es insuficiente para demostrar un aumento de cobertura de T90. Se requiere comparar por identidad los falsos positivos y las anticipaciones. Todo el análisis procede de simulaciones.

## Reproducción

Desde esta carpeta, preparar los bancos de señales y cargar `source entorno.sh`. La variable `CAPILAR_654` admite `mps` en un Mac compatible. La ejecución con CPU es la predeterminada. El entrenamiento escribe por omisión una copia en `build/ciclos660/PesosColor660.json` y rechaza sobrescribirla. La inferencia usa el archivo del repositorio. Se pueden repetir los pasos sin cachés de mapas.

```bash
"$P" -B -m unittest pruebas_color660
"$P" -B entrenar660.py
"$P" -B auditar_color660.py desarrollo
"$P" -B entrenar660.py --extraer e658 f658 g659 h659 e664 f664 g665 h665
"$P" -B auditar_color660.py --preparar 664 665
"$P" -B luz665.py
```

Una vez cerradas y guardadas las decisiones 664 y 665, ejecutar `"$P" -B auditar_color660.py 664 665` para obtener las tablas de selección, confirmación y ambas etapas juntas. El ejemplo del visor es el de la ronda 659, familia 11350003 de e651 con deriva de luz. Los mapas del visor expresan cambios relativos en porcentaje para un canal a elección. La referencia de recuperación programada es una magnitud distinta.
