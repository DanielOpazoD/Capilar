# Cómo reproducir Capilar 366–370

## Abrir y verificar sin videos

El archivo [Capilar370.html](Capilar370.html) contiene los resultados de las dos evaluaciones y permite comparar trayectorias sin conexión. El ZIP incluye los nueve juegos de pesos, las decisiones, las curvas y los programas de esta serie. Para recalcular los informes desde los CSV dentro de una copia de la carpeta, basta Python 3.12 con NumPy.

```bash
python3 -B pruebas370.py
python3 -B panel370.py
```

Para comprobar la página con Chrome y Playwright instalado para Node, ejecutar `node navegador370.cjs`. Las capturas quedan en el directorio temporal o en la ruta definida por `SCREENSHOTS`. Estos pasos comprueban el cálculo y las constancias de relectura guardadas. Para volver a ejecutar las redes desde MP4 se requiere el repositorio completo.

## Material de la prueba

- [Etapas367.csv](Etapas367.csv) recoge una fila por pareja de desarrollo. Se promedia en las ventanas centradas en 9,25, 9,50 y 9,75 s. El signo corresponde a detención menos recuperación. `truth`, `scaled` y `network` se expresan como fracción de déficit. Desde `rgb` hasta `median`, las diferencias en la proyección de densidad óptica se dividen por `amp`, una escala común de señal inicial y ruido con suelo de 1,5. Se usa 100 × (0,74 log G + 0,26 log B − log R) con 0,5 añadido a cada canal antes del logaritmo. Es una estimación. No hay medición externa del flujo.
- [Evaluacion370.csv](Evaluacion370.csv) incluye 840 intentos nuevos y 3.904 abiertos. [Confirmacion370R.csv](Confirmacion370R.csv) incluye otros 520 intentos. `key` identifica el intento, `sha` el archivo, `seed` la mano y `sibling` enlaza una recuperación con la detención correspondiente. Cada mano de la prueba principal tiene dos tiempos con cuatro luces, solo uno emparejado con la detención. La interfaz muestra parejas y las tablas puntúan todos los intentos. Las colisiones se mantienen en evaluación. La exclusión en el entrenamiento es por huella duplicada.
- `tag` identifica la serie. `start` es la retirada programada, `origin` la detectada y `T` el T90 programado. En controles `T` queda vacío. `limit` expresa la fracción final recuperada si hubo detención. `tracking` indica extracción del perfil, sin exigir calidad para la admisión. Las estadísticas de curvas se calculan solo en parejas con dos perfiles disponibles. No se filtran por admisión del lector.
- `base`, `mezcla`, `principal`, `estricta`, `candidato` y `revisada` representan 334R, 352, 364, 364 estricta, 370 y 370R. El sufijo `_side` queda vacío si se abstiene. −1 indica una lectura menor de 8 s, 0 expresa incertidumbre y 1 indica al menos 8 s. `_t` conserva el tiempo interno para auditoría. Puede estar vacío en una categoría aislada. `_at` es la marca de comprobación absoluta. En una lectura heredada puede ser anterior al último fotograma empleado por el análisis retrospectivo. No prueba disponibilidad en directo.
- `valid` cuenta cifras tras el cruce, `joint` añade el corte de error absoluto <0,5 s y el lado correcto. `useful` incluye acierto de categoría en ≥8 s aunque se desconozca el segundo preciso. `fp` suma controles positivos y anticipaciones. `under` y `over` cuentan confusiones de lado. Los campos `new_` de cada tabla se calculan frente a 334R. Los campos `plus_` y `minus_` en `changes` y `common` identifican la referencia explícita. Los errores absolutos medios excluyen respuestas sin cifra.
- `final_` es el promedio de las tres últimas ventanas del déficit. `low8` y `upper` son límites conservadores para la prueba de 8 s y la media de las **dos** ventanas finales, respectivamente. `event`, `strong`, `pmin` y `pmax` se usan para la decisión. No son estimaciones clínicas calibradas. La prueba física separada registra el mejor tiempo, el rango ante tres correcciones y las diferencias de ajuste. `worst` positivo favorece cruce en los tres escenarios.
- [Curvas370.json](Curvas370.json) y [Curvas370R.json](Curvas370R.json) guardan 38 valores por trayectoria desde 0,50 hasta 9,75 s, separados por 0,25 s. `target` se refiere al inicio real del simulador y las demás al estimado. Un perfil inválido no debe interpretarse aunque el lote incluya una salida de relleno. La AUC ordena videos entre todas las combinaciones de los dos grupos. `lowFP` calcula una sensibilidad descriptiva en la misma muestra a ≤1,25 % de falsas alarmas para el déficit medio final. Ese umbral no se usa para emitir lecturas.
- [Resultados370.json](Resultados370.json), [Resultados370R.json](Resultados370R.json), [Alarmas370.csv](Alarmas370.csv) y [Alarmas370R.csv](Alarmas370R.csv) son reproducibles desde los CSV. El remuestreo por manos se estratifica por serie y banda de duración primaria con semilla 370. Los intervalos son percentiles 2,5 y 97,5 de 10.000 diferencias. Con pocas manos y muchas abstenciones son orientativos.

## Repetición desde los píxeles

Ejecución en CPU Apple M5 Max. Se usaron los entornos de [360–364](../Ciclos360/Reproducir.md) y sus dependencias. Se necesitan las observaciones anteriores en `build/ciclos354` y `build/ciclos360`, incluyendo los MP4 factoriales y de estrés, además de los modelos de las rondas previas. El ZIP no distribuye películas, librerías externas, datos personales ni el árbol de dependencias histórico.

Trabajar desde `Research/Ciclos366` en una copia limpia con una carpeta de cálculo nueva `build/ciclos366`. Los nombres de las carpetas de aprendizaje y prueba se distinguen también en sistemas que ignoran las mayúsculas. Las comprobaciones contrastan claves, huellas y relojes. Los pasos pueden ejecutarse en serie. En la ejecución original se solaparon procesos independientes.

```bash
set -e
source ./entorno.sh
"$P" -B -c 'from revision370 import verify; verify()'
bash simular.sh examen replica estres
"$P" -Bu capturar366.py 11 examen replica estres
"$P" -Bu detalle366.py
"$P" -Bu perfiles366.py
bash antes366.sh
"$P" -Bu etapas367.py
"$P" -B -c 'from entrenar367 import prepare; print(prepare())'
"$P" -Bu intermedio368.py
"$P" -Bu intermedio368.py examen replica estres
"$P" -Bu explorar368.py
"$P" -Bu explorar368.py examen replica estres
"$P" -Bu auditar370.py
"$P" -Bu paridad370.py
"$P" -Bu metricas370.py
"$P" -Bu pruebas_motor370.py
bash replicar370.sh render
"$P" -Bu replicar370.py capture
"$P" -Bu replicar370.py profiles
"$P" -Bu auditar370r.py
"$P" -Bu pruebas370.py
"$P" -Bu panel370.py
```

Para reentrenar en una segunda copia, usar `"$P" -Bu entrenar367.py 2` y después `"$P" -Bu entrenar367.py 2 --control`. Reescriben los pesos. Comparar con los sellos originales y las matrices. Cambiar de plataforma, versión de codificador o biblioteca puede alterar las predicciones. Se conserva el historial del [plan](Plan.md), la [decisión primaria](Decision.md) y la [revisión posterior](Revision370.md). No reutilizar esta evaluación como confirmación independiente de otro ajuste.

Con el repositorio y el entorno completo, la orden `"$P" -Bu revision370.py --video "$MOV"` permite analizar un video autorizado, asignando su ruta a `MOV`. El análisis es local y retrospectivo. Es investigación sin validación clínica.
