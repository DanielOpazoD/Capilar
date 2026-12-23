# Capilar 385 · Qué parte del color puede recuperarse después de comprimir

La prueba usa 40 manos de estrés ya abiertas en 378. Cada mano tiene una recuperación y una detención con la misma iluminación descendente. Se utilizaron las primeras y últimas 20 semillas de la serie, 29804001–29804020 y 29804081–29804100. Hay 20 recuperaciones de 6 a menos de 8 s y 20 de 8 s o más. El diseño incluye el par idéntico descubierto en 382. No se puede inferir de esta muestra la frecuencia de coincidencias en otras simulaciones ni en videos reales.

## Qué se observó

Para cada uno de los 80 videos se regeneró el flujo RGB justo antes del codificador. Se verificaron las huellas del flujo y del MP4 original respecto al registro de desarrollo. La misma secuencia se codificó con H.264, salida YUV 4∶2∶0, a CRF 17 y 28. El número menor prioriza más detalle. Se midió el cambio producido por toda la cadena, incluida la conversión de color al codificar y decodificar. El RGB de entrada ya contiene iluminación, movimiento y ruido simulados.

Para aislar la compresión se usó el centro anatómico nominal del simulador con la traslación externa conocida en todas las ramas. Se muestreó una malla cuadrada de 17 × 17 puntos y anchura equivalente a un sexto de la imagen. La trayectoria es común a las ramas de cada par, sin compensar toda la deformación interna. En una grabación espontánea ese centro también habría que estimarlo.

El valor de referencia es una combinación de diferencias logarítmicas en el parche central. Para cada canal se calcula 100 × ln[(color + 0,5)/(reposo + 0,5)]. Se resta el valor del rojo a una mezcla de 74 % de verde y 26 % de azul. El reposo corresponde a los primeros 15 cuadros y se usan 38 ventanas de 0,25 s desde los 0,5 hasta los 9,75 s tras la retirada simulada. La referencia es óptica y sus unidades son puntos logarítmicos de contraste. No equivalen a puntos porcentuales de relleno ni a segundos de T90.

## Corrección ensayada

Se ajusta el error de contraste frente al RGB de entrada con una regresión lineal regularizada por nivel de compresión. Se comparan tres escalas gaussianas sobre la misma malla. Las 13 entradas son tres cambios centrales por canal, seis diferencias espaciales, tres diferencias respecto al promedio temporal local y la magnitud de la componente temporal de luminancia. La corrección se anula en una secuencia fija por construcción. La ventana temporal admite muestras posteriores. El ajuste es retrospectivo.

Durante el entrenamiento se penaliza el error por trayectoria y el error de la diferencia entre los dos desenlaces de una misma mano entre 8 y 9,75 s. La segunda pérdida busca evitar que una reducción de ruido borre la diferencia tardía. Los coeficientes se penalizan con un factor fijo de 0,05. El estimador individual solo recibe el parche de su video y los parámetros. Requiere conocer el nivel de compresión de la prueba para elegir los parámetros.

Se reservaron cuatro grupos por semilla. Cada uno contiene diez manos, cinco a cada lado del umbral de 8 s. Cada ajuste aprende de las otras treinta manos. El resultado de cada video procede exclusivamente del ajuste que excluyó a su mano y todas sus variantes. Es un diagnóstico de desarrollo. No se usa para ajustar ni puntuar el examen de 388.

## Resultados por mano excluida del ajuste

Cada casilla muestra el error absoluto medio de la lectura directa → corregida frente al flujo RGB previo al codificador. El error de separación compara la diferencia entre las dos curvas de una mano en cada muestra tardía con la diferencia de las fuentes RGB en esa misma muestra.

| Cantidad evaluada | CRF 17 | CRF 28 |
|---|---:|---:|
| Color en toda la curva | 0,618 → 0,513 | 1,542 → 1,138 |
| Color a los 9 s | 0,509 → 0,517 | 1,461 → 1,197 |
| Color entre 8 y 9,75 s | 0,501 → 0,499 | 1,460 → 1,346 |
| Separación entre 8 y 9,75 s | 0,250 → 0,193 | 0,656 → 0,447 |
| Manos con menor error de separación | 33/40 | 33/40 |
| Pares con dirección tardía correcta | 38 → 39 | 34 → 35 |

En el flujo RGB la dirección de la diferencia tardía media coincidió con el sentido esperado en las 40 manos. En CRF 28 el error de color de la curva completa disminuyó un 26,2 % y el error de separación tardía disminuyó un 31,8 %. La separación media entre los dos desenlaces también se atenuó, de 1,247 a 1,151 frente al valor previo de 1,286. Conviene vigilar que la reducción de ruido no comprima la amplitud útil.

Se remuestrearon 10.000 veces las manos, con los dos videos juntos y conservando los grupos de duración. El intervalo percentil del 95 % para el cambio en el error de separación fue de −0,074 a −0,040 en CRF 17 y de −0,272 a −0,148 en CRF 28. Para el error individual tardío los intervalos fueron de −0,049 a +0,047 y de −0,279 a +0,048 respectivamente. Son descripciones de los pronósticos ya obtenidos, con modelos que comparten manos de entrenamiento. Queda abierta la posibilidad de empeorar el color de una curva tardía individual. Tampoco se ha establecido una mejora del T90, de la cobertura ni de los falsos positivos.

## ¿Qué información se perdió?

En CRF 28 hubo tres pares con todos los fotogramas decodificados idénticos. En dos coincidió también cada byte del archivo MP4. El corrector mantuvo el empate en los tres. CRF 17 conservó diferencias de píxeles en las 40 manos, pero no siempre el sentido del contraste.

| Mano simulada | T90 de recuperación | Límite del control | Cuadros distintos tras la retirada, RGB → CRF 17 → CRF 28 | MP4 idéntico en CRF 28 |
|---|---:|---:|---:|---|
| 29804009 | 7,90 s | 89,5 % | 70 → 69 → 0 | No |
| 29804085 | 8,10 s | 89,9 % | 59 → 58 → 0 | Sí |
| 29804093 | 9,07 s | 89,0 % | 44 → 42 → 0 | Sí |

La mano 29804085 ilustra el límite de contar cuadros distintos. Incluso a CRF 17, el contraste tardío corregido quedó invertido. La acción recomendada para el siguiente estudio es medir la diferencia entre la captura directa y el archivo de la misma toma, y estimar la incertidumbre de la corrección antes de usarla para confirmar un cruce.

## Reproducción

Desde Research/Ciclos384 dentro del repositorio completo, con los entornos de simulación y los metadatos históricos de 378 disponibles, se pueden regenerar los perfiles y repetir el ajuste. Los datos temporales están en build/ciclos384/codec. El script de captura valida el origen de los perfiles guardados antes de reutilizarlos.

```bash
bash captura385.sh
python3 -B evaluar385.py
python3 -B pruebas385.py
```

Para recalcular los resúmenes y comprobar el informe basta la última orden con Python 3.12, NumPy y los archivos de 385. El informe guarda ocho juegos de parámetros, las huellas de los archivos y de los píxeles decodificados, y métricas por mano y condición.

[Resumen y parámetros](Restauracion385.json) · [Captura](captura385.py) · [Corrector](restaurar385.py) · [Evaluación](evaluar385.py) · [Pruebas](pruebas385.py)
