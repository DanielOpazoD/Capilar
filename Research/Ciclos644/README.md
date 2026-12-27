# Capilar 644–652 · Una medición por video

[Explorar el resultado final](Capilar652.html) · [Ver las tres parejas](Casos650.html) · [Balance por familias](Familias652.csv) · [Resultados por cámara y duración](Balance652.csv) · [Primera búsqueda](Capilar650.html)

**648S es el lector experimental elegido para los JSON de Directa 570 del iPhone sin accesorios.** La aplicación instalada se mantiene sin cambios. El lector 588B sigue reservado a dos luces moduladas. Todas las cifras siguientes proceden de simulaciones, sin validación clínica.

## Qué mejoró frente a 641S

En las dos pruebas adicionales se analizaron 8.192 familias nuevas. Cada familia contiene una recuperación con T90 en (0, 8] s, seis controles sin cruce y una recuperación pendiente a los 8 s. Las tres condiciones de cámara muestran las mismas familias. Las cifras de esta tabla cuentan exposiciones correlacionadas, no pacientes distintos. Un acierto exige error absoluto estrictamente inferior a 0,5 s.

| Medida | General 641S | General 648S | Total 641S | Total 648S |
|---|---:|---:|---:|---:|
| Recuperaciones por medir | 9.216 | 9.216 | 24.576 | 24.576 |
| Mediciones emitidas | 4.027 | 4.036 | 6.882 | 7.337 |
| Cobertura | 43,70 % | 43,79 % | 28,00 % | 29,85 % |
| Aciertos | 3.954 | 3.965 | 6.778 | 7.234 |
| Error medio absoluto en mediciones comunes | 0,1059 s | 0,1042 s | 0,1012 s | 0,1003 s |
| Falsos positivos | 716 / 55.296 | 716 / 55.296 | 906 / 147.456 | 906 / 147.456 |
| Anticipaciones | 49 / 9.216 | 49 / 9.216 | 99 / 24.576 | 99 / 24.576 |

- **El avance del grupo general fue pequeño.** Las nueve cifras nuevas fueron acertadas. Cuatro familias antes sin lectura en las tres exposiciones pasaron a tener al menos una. Al corregir tiempos ya emitidos, siete errores pasaron a ser aciertos y cinco aciertos pasaron a ser errores.
- En el conjunto completo, 453 de las 455 nuevas cifras quedaron a menos de medio segundo. Se recuperaron 176 familias antes sin cifra. Las simulaciones de otras fuentes ambientales explican 446 de las 455 altas. Ninguna cifra anterior se retiró.
- No aparecieron falsos positivos ni anticipaciones nuevos al contrastar identidad, causa y exposición. Las alarmas anteriores persisten. [Cambios en selección](Cambios651.csv) y [cambios en confirmación](Cambios652.csv).
- En 6–8 s, el grupo general pasó de 2.252 a 2.255 cifras y de 2.204 a 2.205 aciertos sobre 5.760 exposiciones. Entre 7,5 y 8 s siguió en 657 cifras y pasó de 642 a 643 aciertos sobre 2.304. No hay evidencia de una mejora importante en ese extremo.
- Entre las 501 familias generales medidas en las tres cámaras por ambos lectores, la diferencia media entre la cifra mayor y la menor pasó de 0,1445 a 0,1293 s. Es estabilidad bajo intervenciones del simulador.

### Qué costó la mejora

| Grupo general | Cifras 641S → 648S | Aciertos | Error absoluto medio en tomas comunes | Falsos positivos |
|---|---:|---:|---:|---:|
| Sin ajuste de cámara | 1.674 → 1.678 | 1.658 → 1.661 | 0,0763 → 0,0779 s | 286 → 286 |
| Ajuste local de cámara | 1.796 → 1.799 | 1.749 → 1.753 | 0,1342 → 0,1303 s | 329 → 329 |
| Deriva de color | 557 → 559 | 547 → 551 | 0,1036 → 0,0989 s | 101 → 101 |

El error empeoró ligeramente con la cámara sin ajuste. En el [ensayo Swift de imágenes simuladas](Resultados651.json), se conservaron 129 mediciones de llegadas, 12 falsas alarmas y ninguna anticipación. El error común aumentó de 0,0549 a 0,0578 s. Se probaron 1.176 secuencias de 96 familias y se mantuvieron 50 fallos de entrada en los denominadores. Las observaciones de los otros bancos son señales de color, textura y posición simuladas.

El balance U2 combina aciertos, errores y penalizaciones por alarmas y anticipaciones según el [plan de evaluación](Plan644.md). En el grupo general el cambio fue +0,065 puntos en [selección](Decision651.json), con intervalo descriptivo del 95 % de −0,304 a +0,369, y +0,217 en [confirmación](Decision652.json), de 0,000 a +0,477. La variabilidad entre familias es compatible con una mejora nula. En el total las diferencias fueron +1,758 y +1,961 puntos, con intervalos de +1,440 a +2,083 y de +1,628 a +2,303. Se hicieron 2.000 remuestreos por familia manteniendo juntas sus exposiciones.

## De los pares a una sola toma

La red ve 13 zonas centrales y ocho testigos. Se asumen conocidos el pulpejo y el instante en que empieza a retirarse el dedo del operador. Las 20 observaciones de reposo y las 101 muestras que siguen hasta 10 s sirven para buscar un cruce del 90 % tisular en (0, 8] s. El análisis es retrospectivo. Una abstención puede deberse a señal insuficiente y no prueba que el T90 sea mayor de 8 s.

- **645** aprende a estimar la parte del cambio de color y de la fase que separa a una recuperación completa de una parcial. Primero calcula la respuesta a cada toma. Solo después, para entrenar, se usa la diferencia conocida entre los miembros de la familia. La huella incluye cambios de dirección y de curvatura a 0,1, 0,3 y 0,8 s.
- **646** ensaya una lectura alternativa de las redes existentes. [Método y limitaciones](Alternativa646.md).
- **647** combina señales de 645 con la evolución del gradiente espacial frente a los testigos y la evidencia de los lectores anteriores. Se ajustó en e642 y f642, con 24.828 observaciones utilizables, 8.669 llegadas y 13.932 contrastes frente a recuperaciones parciales, sombras, movimientos y pendientes. El margen obtenido carece de calibración probabilística.
- **648** permite revisar el tiempo en tomas con evidencia suficiente y admitir algunas que carecían de cifra. En 648S la corrección de una cifra previa alcanza como máximo 0,18 s. Se exigen coincidencia temporal y un margen conjunto superior a 8,2 para añadir una lectura. No se vuelve a admitir una cifra vetada entre 636 y 641S.
- **651** estudia si los dos criterios de admisión que más aportaban en 649–650 se complementan y si conviene ponderar la corrección por luz y procesado de cada toma.

En uso, cada entrada es un solo JSON de Directa 570. La segunda trayectoria, la identificación de familia, los tiempos de referencia, la causa y la condición de cámara quedan fuera de la lectura. Una de las pruebas confronta una escena aislada con su duplicado dentro de un lote. Una copia óptica idéntica de la misma entrada necesariamente recibe la misma decisión.

## Qué enseñaron las comparaciones

En la primera búsqueda, [648A](Decision649.json) encabezó la selección. Quedó descartado en [confirmación](Decision650.json) al medir 6,13 s en una recuperación que se detuvo al 85,67 %. La trayectoria completa de la misma familia cruzó el 90 % a los 6,17 s. En ambas escenas, el máximo de la diferencia entre los contrastes de cámara fue de apenas 0,00105 en unidades de 22 Δlog(R/G). Cambiar la tolerancia temporal no resuelve la ausencia de un cruce. [Comparar las dos señales y otros dos casos](Casos650.html).

648D ganó la primera búsqueda. Sumó 410 mediciones de llegadas en total, incluidas dos en el grupo general. Ninguna de las dos recuperó una familia que careciera de lectura en las tres exposiciones. 648S podía interpretar siete exposiciones generales que 648D omitía. Se registró una [segunda prueba](Plan651.md) con 8.192 familias nuevas para comprobar si convenía combinar ambos criterios. Los resultados anteriores solo se usaron para plantear esas alternativas y vetar errores por identidad. Las dos búsquedas se informan por separado.

En la [nueva selección](Decision651.json), 648D y sus combinaciones admitieron 7,05 s cuando el cruce simulado estaba a 8,23 s, ya fuera de la ventana. La regla de admisión temprana también informó 1,38 s en una recuperación parcial. Solo 648S superó todas las condiciones para pasar a la confirmación.

### Cuánto aporta el aprendizaje por pares

Medias de las seis combinaciones de etapa y cámara del primer experimento en el grupo general. Se usó la salida neuronal de llegada, antes de los filtros. El error bruto incluye todas las llegadas, incluso las que el lector final rechazaría. El área bajo la curva ROC (AUC) compara la puntuación de una llegada con la de una mezcla de otra familia.

| Redes 645 | Orden correcto frente a la mezcla de la misma familia | AUC frente a mezclas de otras familias | Error bruto |
|---|---:|---:|---:|
| Control 0 | 84,57 % | 0,842 | 0,194 s |
| Red 1 con pares | 84,55 % | 0,842 | 0,204 s |
| Promedio de las redes 1, 2 y 3 | 88,11 % | 0,871 | 0,181 s |

El control y la red 1 compartieron familias, condiciones de cámara, inicialización y objetivos comunes. La red 1 añadió supervisión de las diferencias y ordenación. **El contraste directo no demuestra una ventaja de esa supervisión por sí sola.** Las otras dos redes aportan más familias y otras perturbaciones. Para atribuir la ventaja conjunta haría falta un conjunto equivalente de tres redes sin pares. [Ablación e intervalos por cámara](Ablacion650.csv).

### Ejecución

Cuatro NVIDIA L4 de Google Cloud completaron 15.000 pasos cada una. Hubo 7.680.000 presentaciones repetidas de datos procedentes de 24.576 familias de entrenamiento distintas. Solo se enviaron programas de simulación y entrenamiento. El cómputo costó aproximadamente US$0,55 según el tiempo de ejecución con espera, pendiente de facturación definitiva. Se eliminaron los dos trabajos, el almacenamiento y la cuenta temporales. Los inventarios de servicios y permisos se comprobaron tras el cierre. [Registro de cómputo](nube/Nube.json) · [Cierre](nube/Restauracion.json) · [Pesos y fichas](nube/pesos).

Se pueden abrir los dos visores en local o regenerarlos con los resultados del repositorio. Para repetir las evaluaciones se necesita el entorno de Python del proyecto y el extractor Swift en macOS. Desde esta carpeta se ejecuta lo siguiente.

```bash
bash reproducir650.sh --panel
bash reproducir652.sh --panel
bash reproducir652.sh --pruebas
export CAPILAR_610=mps CAPILAR_616=mps CAPILAR_624=mps CAPILAR_631=mps CAPILAR_638=mps CAPILAR_645=mps
export CAPILAR_PROCESOS=6
bash reproducir652.sh
```

La repetición usa los pesos incluidos y no solicita recursos de nube. En ausencia de las variables de dispositivo se usa CPU. Usar un directorio de trabajo limpio para los bancos. Los resultados y cachés de ejecución van en `build/ciclos644`. La opción de desarrollo requiere [las cachés históricas de 637](Banco644.md). La reserva 2.1.5 y las grabaciones privadas quedaron fuera del entrenamiento y del ajuste.

## Verificación en una exposición

Se repitió la lectura en CPU una a una para 25.688 secuencias en las cuatro etapas. Se incluyó toda señal que algún lector de la etapa midió y una muestra de abstenciones. Las decisiones de admisión y los aciertos de 648S se mantuvieron en todas las comparaciones. Se reprodujeron los vetos y las selecciones. Las diferencias numéricas entre lotes y lecturas individuales superaron 0,2 ms en cinco tomas de 648S. La mayor fue de 1,42 ms, en la fila 7.320 de g652 con ajuste de cámara. Allí la lectura por lote fue 6,47441 s y la individual fue 6,47583 s. [Auditorías de 649](Comprobacion649.json), [650](Comprobacion650.json), [651](Comprobacion651.json) y [652](Comprobacion652.json).

El [selector de investigación](../ModeloActual/actual.py) elige 648S para una exportación JSON y conserva 588B para el NPZ con dos luces moduladas. El ejemplo sintético de Directa 570 entrega 7,55444 s con 648S y 7,55961 s con 641S. Esto permite comprobar la integración sin atribuirle exactitud clínica. El archivo de componentes muestra el contraste estimado por las redes 645. El archivo por zonas conserva la reconstrucción de 609.

```bash
python3 -B ../ModeloActual/actual.py ../Ciclos590/ejemplos/par-identico.json --retirada-us 4000000
```

Pasaron 300 pruebas automatizadas del lector y sus dependencias. Los visores se probaron en Chrome con anchos de 390, 768 y 1.260 píxeles. Los resultados de la prueba de interfaz proceden de una ventana del navegador ajustada al tamaño de la pantalla.

## Qué probar a continuación

La mayor limitación del grupo general sigue siendo distinguir una recuperación parcial bajo una luz cambiante. Conviene repetir el entrenamiento con tres controles de igual capacidad y el mismo número de familias, y contrastar el modelo elegido con grabaciones reales independientes con una referencia temporal trazable. El siguiente criterio útil de cobertura es cuántas familias antes ilegibles recuperan al menos una cifra correcta.
