# Capilar 586 · Tres tiempos y una decisión física

[Estimador](ajuste586.py) · [Pruebas y simulación independiente del banco principal](pruebas586.py)

**Qué mide.** Cada toma contiene 101 observaciones a 10 Hz. El origen se fija en el inicio anotado de la retirada. El tiempo programado es el primer cruce del 90 % del cambio. Se usan todos los datos hasta el segundo 10 para decidir retrospectivamente si el cruce ocurrió en los primeros ocho. Este módulo requiere las dos observaciones diferenciales simuladas A y B además del registro pasivo. La aplicación del teléfono carece de esta modalidad experimental.

## Modelo y abstención

Para cada fuente se ajusta por separado el déficit de color a la curva

\[
D(t) = a\,10^{-(t/d)^p}.
\]

El parámetro \(a\) es la amplitud, \(d\) fecha el T90 y \(p\) controla la forma. La referencia del cero procede de la calibración previa. La cola queda disponible como prueba de la hipótesis de detención. El ajuste elimina analíticamente la amplitud en cada paso y optimiza los logaritmos de \(d\) y \(p\). Hay nueve evaluaciones por trayectoria. Las fechas pueden superar ocho segundos para conservar el diagnóstico de los errores de horizonte.

La incertidumbre local toma el mayor valor entre una estimación con errores independientes y otra que agrupa la influencia de los residuos en bloques de medio segundo. La desviación temporal combinada añade la discrepancia de los relojes y conserva la incertidumbre compartida. Una deriva del basal concordante en las tres fuentes puede producir un sesgo mayor que esta estimación. **Sigma es un indicador heurístico.** Carece de una cobertura probabilística garantizada.

La estimación combinada pondera inversamente la incertidumbre, limita el peso de cualquier fuente muy precisa y asigna a la pasiva la mitad del peso de una activa a igualdad del resto. En paralelo, se interpola el último paso del déficit desde arriba hacia abajo del 10 % sobre una media móvil de siete muestras. Este comparador usa las amplitudes y los pesos del ajuste y por ello es parcialmente dependiente de él.

El margen de cola por fuente es la diferencia entre el 10 % y el déficit medio medido en las últimas 15 muestras, dividida por una estimación del error del promedio. Esta última usa tanto el ruido de reposo como los residuos en tres bloques de cinco muestras, con un mínimo de 0,002 de la amplitud. Se conserva el menor margen entre fuentes. El contraste detecta una detención cuando queda suficiente déficit visible. Una perturbación que cambia simultáneamente el color y la respuesta a las dos luces puede engañarlo.

La propuesta de emisión exige calidad, relación señal/ruido y testigos aceptables, coherencia en amplitud y tiempos, margen superior a 2,4 en las tres fuentes, incertidumbre inferior a 0,26 s y distancia al horizonte de 8 s superior a 1,5 veces esa incertidumbre. Se exige además un cruce interpolado a menos de 0,50 s del ajuste. El [código](ajuste586.py) contiene todos los cortes. Cada valor ausente, calidad nula o ruido negativo invalida la toma entera. Solo se interpreta como cifra si `ok` es verdadero. Una abstención deja abierto el estado de la recuperación.

## Comparación de tres lecturas

La batería auxiliar conserva las mismas 768 familias entre los dos escenarios. El escenario sencillo incluye ruido de cámara y escalas por modalidad en el intervalo 0,89–1,11. El adverso añade una deriva oscilante y una mezcla de dos curvas con el mismo T90. Los controles de detención se construyen sobre la primera curva. Cada tipo de control y cada columna de llegadas tienen 768 tomas por escenario. No se infiere una prevalencia de uso.

| Escenario y lectura | Cifras en llegadas | Aciertos <0,5 s | EMA cuando hay cifra | FP en detenciones | FP en mezclas | Anticipaciones | FP en copias exactas |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sencillo, ajuste RGB aislado | 768 | 767 | 0,037 s | 713 | 768 | 4 | 768 |
| Sencillo, cruce combinado | 758 | 742 | 0,103 s | 52 | 699 | 17 | 758 |
| Sencillo, propuesta 586 | 237 | 237 | 0,035 s | 0 | 0 | 0 | 237 |
| Adverso, ajuste RGB aislado | 758 | 754 | 0,098 s | 714 | 758 | 9 | 758 |
| Adverso, cruce combinado | 739 | 686 | 0,170 s | 43 | 609 | 16 | 739 |
| Adverso, propuesta 586 | 192 | 192 | 0,072 s | 0 | 0 | 0 | 192 |

En las mezclas, el color pasivo parece recuperarse mientras las dos fuentes activas se detienen. La batería también incluye una detención visible solo bajo B y una luz puramente aditiva. La propuesta se abstuvo en ambas clases en todas las tomas. En las copias exactas, la modulación óptica ajena al tejido afecta a las tres fuentes y produce entradas idénticas a una llegada. Se reproduce cada decisión y cada tiempo.

## Qué cambió al estudiar el desarrollo de 584

La regla inicial aceptaba una relación mínima de amplitudes de 0,52. Emitió 76 cifras en 400 llegadas, 75 con error inferior a 0,5 s. También emitió seis cifras en sombras que afectaban ambas vías. Las seis sombras tenían tiempos concordantes y una relación de amplitudes entre 0,54 y 0,71. Se probaron cortes más exigentes y combinaciones de menor exigencia temporal. Para la propuesta conservadora se fijó una relación superior a 0,90 y se mantuvieron los demás cortes originales. Quedaron 58 cifras, 57 aciertos, EMA de 0,106 s, cero cifras en 2.400 controles y cero anticipaciones en 400 pendientes. Estos resultados **se usaron para diseñar la regla**. Las cifras de réplica deben consultarse en el informe principal.

La mejora depende de cuánto coinciden las sensibilidades de las luces a variaciones del tejido, y de que una sombra afecte de modo distinto a cada modalidad. En 584 las amplitudes de las dos fuentes se multiplican por factores de 0,96–1,04 para una llegada y de 0,16–0,83 para un control doble. Debe ensayarse también el solapamiento de esas escalas. Las simulaciones no validan la disponibilidad de las mediciones en un teléfono ni su uso en personas.

## Reproducción

Con NumPy, desde esta carpeta, ejecutar `python3 -B -m unittest pruebas586` para las cinco pruebas y `python3 -B pruebas586.py` para el banco auxiliar. El arreglo de entrada de `fit(x)` debe tener forma `(N,101,12)`. Las cuatro ternas son déficit, testigo, desviación de reposo y calidad de RGB, A y B respectivamente. Se devuelve un vector por variable. `t`, `t0`, `t1`, `t2`, `crossing`, `disagreement` y `sigma` están en segundos. `margin` y `margin0`, `margin1`, `margin2` representan el respaldo de la cola, en unidades de error estimado. Las demás variables indican amplitudes, discrepancias relativas y calidad. Los valores internos rechazados se conservan para auditar errores.
