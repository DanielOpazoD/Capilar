# Capilar 229 · ¿Qué cambio de color pertenece a la iluminación?

El experimento aísla dos hipótesis en un diseño factorial. Se trabaja con perfiles sintéticos de la misma toma. Los componentes de luz, movimiento y oclusión inducidos en los perfiles son aproximaciones. La identificación del pulpejo en video real y la decisión de emitir una cifra se comprueban fuera de este entrenamiento.

| Familia | Entrada espectral relativa | Corrección espacial por vecinos | Índices |
|---|---|---|---|
| 0 · Control | Desactivada | Desactivada | 0 y 1 |
| 1 · Luz | Activada | Desactivada | 2 y 3 |
| 2 · Tejido | Desactivada | Activada | 4 y 5 |
| 3 · Combinada | Activada | Activada | 6 y 7 |

Las cuatro familias tienen 299.833 parámetros y se inicializan con las mismas dos semillas. El control usa la arquitectura original del brazo 0 de Capilar 223. Se comprobó su equivalencia a pesos iguales en 96 perfiles antes de entrenar. La red local resume las zonas, las dos coronas y el centro. Una GRU bidireccional procesa la secuencia. El modelo es retrospectivo y su salida anticipada no se ha evaluado.

## Representación física

**Luz compartida.** El atlas utiliza cuatro veces el cambio logarítmico de intensidad RGB lineal respecto del reposo, con un suelo aditivo de 0,012. El brazo espectral resta a cada zona el promedio del halo y la falange. Conserva las diferencias entre ambos testigos y entre cada zona y la corona externa. Si se suma un mismo vector RGB a todos los perfiles de una ventana, esos contrastes son invariantes. También se conservan los indicadores de dispersión, la trazabilidad y los gradientes de color.

El resultado formal se limita al desplazamiento aditivo en el espacio transformado. La luz real puede cambiar de forma diferente en cada parche. Además la saturación, los reflejos y el procesado de la cámara invalidan ese supuesto. Si ambos testigos siguen la recuperación, la resta también puede borrar la señal de interés. El entrenamiento incluye deriva no uniforme con gradiente espacial y una desviación de color local sobre uno de los dos testigos.

**Continuidad del tejido.** Un grafo fijo conecta el centro con dos coronas de cuatro y ocho zonas. Se ponderan los vecinos por distancia y calidad. El contraste local y la calidad propia determinan una mezcla convexa que conserva al menos el 5 % de la señal original. Las zonas discordantes y poco trazables reciben más apoyo del vecindario cuando este conserva su calidad. Los gradientes locales se moderan junto a la mezcla. La calidad original de cada parche permanece visible. Una zona de recuperación genuinamente distinta también puede verse atenuada. Este módulo opera después del registro y no prueba por sí mismo la identidad anatómica.

Se simuló pérdida parcial de una región móvil sustituyendo una fracción de su señal por tejido vecino o por la media de los testigos, con reducción concomitante de su calidad. Cada par recuperación–control del lote comparte los parámetros de perturbación, sin presentar al lector su pareja durante la inferencia. Los aumentos de cada familia forman parte de su intervención y su efecto no se identifica por separado del cambio de representación.

## Diseño de entrenamiento

El manifiesto [matrices.json](matrices.json) se cotejó con el de la serie 223. Las 6.285 secuencias de desarrollo y las 1.915 de selección son sintéticas. Cada una aporta 38 ventanas de 92 entradas. Las etiquetas de 44 columnas solo se usan para entrenamiento y evaluación. Las campañas de examen, la reserva 2.1.5 y los videos personales no se subieron a Google Cloud. Se enviaron el contenedor de Python y sus dependencias, dos módulos de entrenamiento y la matriz de desarrollo.

El lector conserva el contrato de 223. Cada una de las cuatro familias promedia sus dos inicializaciones. Se devuelven 38 probabilidades de intervalo y una de ausencia de cruce, dos probabilidades de suficiencia temporal, una de detención y 114 cuantiles del déficit óptico. La selección del punto de entrenamiento minimiza una pérdida de distribución y cruce. El generador de lotes y la inicialización se mantienen entre los cuatro brazos. La aleatoriedad adicional de las perturbaciones usa un generador independiente.

## Qué se verifica

* [pruebas229.py](pruebas229.py) comprueba ocho propiedades sin necesidad de credenciales, pesos ni videos, incluida la continuidad del grafo, el desacuerdo entre referencias y la conservación de un cambio uniforme del tejido.
* [comprobar.py](comprobar.py) reproduce la pérdida de selección en CPU para cada red exportada y prueba inversión temporal, orden de lote y sensibilidad a los gradientes.
* [estres.py](estres.py) fija 16 escenarios con la misma trayectoria exógena para cada pareja. Las diez condiciones previas se complementan con cambios espectrales globales, un destello móvil añadido en RGB lineal con reposo virtual y saturación, mezcla angular entre vecinos, combinación de ambos y una oclusión con o sin reducción de la señal de calidad. Alterar agregados es una prueba de sensibilidad y no reproduce la cadena óptica de una cámara completa.
* [comparar223.py](comparar223.py) somete los pesos anteriores al mismo ensayo. Los diez escenarios compartidos se contrastan con el archivo de resultados de 223. [auditar.py](auditar.py) comprueba las métricas y las huellas de los archivos liberados.

Desde esta carpeta, con Python, NumPy y PyTorch, ejecutar `python -B pruebas229.py`. La auditoría local del paquete solo requiere Python y `python -B auditar.py`, con aserciones activas. Para reproducir el procesamiento son necesarios los archivos históricos del proyecto. Los programas comprobar.py, estres.py y comparar223.py aceptan `--banco` seguido de la ruta a la matriz con la huella de matrices.json. El último requiere el repositorio completo. El entrenamiento distribuido utiliza [entrenar229.py](entrenar229.py) y [Dockerfile](Dockerfile) con dos grupos de dos tareas. El material publicado no contiene credenciales ni herramientas de administración de nube.

## Resultados internos en selección

Se reutilizan los 862 cruces y 1.053 controles del conjunto que seleccionó los pesos. El T90 condicional es la media de la distribución temporal dado que existe cruce. Se computa incluso cuando la red considera muy poco probable ese cruce. Los cuatro resultados son el promedio de dos inicializaciones antes de cualquier regla de admisión. Un control con probabilidad superior al 90 % indica riesgo de error. El recuento de falsos positivos del lector se evalúa separadamente en el examen del proyecto.

| Familia | Error medio absoluto en segundos | Error <0,5 s | Aciertos de 6 a <8 s | Brier de cruce | Pares ordenados | Controles con P >90 % |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0,692 | 454 / 862 | 294 / 478 | 0,1166 | 455 / 480 | 16 / 1.053 |
| 1 | 0,736 | 448 / 862 | 299 / 478 | 0,1346 | 458 / 480 | 18 / 1.053 |
| 2 | 0,703 | 474 / 862 | 309 / 478 | 0,1192 | 457 / 480 | 17 / 1.053 |
| 3 | 0,768 | 425 / 862 | 293 / 478 | 0,1330 | 458 / 480 | 6 / 1.053 |

Un par está ordenado cuando la probabilidad de cruce en la recuperación supera la del control emparejado por más de 10⁻⁶. Las celdas de la segunda tabla indican **aciertos con error <0,5 s / controles con probabilidad superior al 90 %**. La última columna repite el ensayo sobre las redes combinadas de 223. Son intervenciones repetidas sobre los mismos perfiles. La sensibilidad ante una perturbación debe considerarse junto a los aciertos basales.

| Alteración | 229 control | 229 luz | 229 tejido | 229 ambas | 223 ambas |
|---|---:|---:|---:|---:|---:|
| Original | 454 / 16 | 448 / 18 | 474 / 17 | 425 / 6 | 469 / 13 |
| Cuantización | 462 / 20 | 424 / 19 | 466 / 17 | 400 / 7 | 456 / 14 |
| Ventana repetida | 454 / 17 | 448 / 18 | 467 / 16 | 429 / 6 | 472 / 13 |
| Cuantización y ventana | 463 / 21 | 423 / 19 | 463 / 16 | 396 / 8 | 456 / 13 |
| Fuga al halo | 423 / 12 | 441 / 4 | 443 / 20 | 418 / 5 | 445 / 12 |
| Fuga a la falange | 442 / 21 | 440 / 43 | 446 / 19 | 409 / 24 | 449 / 5 |
| Fuga a ambos | 414 / 21 | 404 / 19 | 434 / 23 | 391 / 14 | 444 / 12 |
| Contraste reducido | 433 / 28 | 424 / 13 | 431 / 19 | 400 / 7 | 439 / 20 |
| Ruido | 453 / 18 | 451 / 15 | 470 / 16 | 427 / 5 | 467 / 11 |
| Contraste reducido y ruido | 434 / 29 | 419 / 13 | 429 / 19 | 401 / 9 | 438 / 18 |
| Color global | 264 / 143 | 448 / 18 | 251 / 147 | 425 / 6 | 261 / 141 |
| Destello | 333 / 63 | 381 / 59 | 334 / 45 | 366 / 15 | 339 / 43 |
| Desalineación | 450 / 13 | 443 / 11 | 462 / 14 | 428 / 3 | 467 / 12 |
| Destello y desalineación | 321 / 48 | 383 / 42 | 319 / 41 | 352 / 9 | 336 / 34 |
| Oclusión detectable | 230 / 184 | 190 / 263 | 340 / 70 | 282 / 104 | 237 / 116 |
| Oclusión sin aviso | 231 / 179 | 189 / 255 | 294 / 91 | 234 / 144 | 238 / 112 |

Con el desplazamiento aditivo común, la máxima diferencia absoluta entre las 42 probabilidades de salida por familia fue de 0,9998077 / 0,0000006 / 0,9989574 / 0,0000006 en orden de 0 a 3. El cambio temporal absoluto medio de las cuatro familias ante esa alteración fue de 1,26339 / 0,00000 / 1,40159 / 0,00000 s. Para los destellos, los desplazamientos fueron de 0,796 / 0,532 / 0,777 / 0,553 s.

Frente a la familia 0 en originales, la familia 3 ganó 81 aciertos y perdió 110. En 13 controles dejó de superar la probabilidad del 90 % y en 3 pasó a superarla.

Consulte [Estres.json](Estres.json) para los resultados de cada intervención, [Anterior.json](Anterior.json) para el comparador anterior y [CPU.json](CPU.json) para cada red individual. Estas pruebas internas no establecen rendimiento en personas.

## Ejecución y auditoría

Cuatro tareas de Cloud Run con una NVIDIA L4 cada una entrenaron ocho redes en dos regiones. Hubo un máximo de 4 entrenamientos simultáneos durante 86,6 segundos. Se ejecutaron 25.600 pasos, equivalentes a 2.457.600 presentaciones de perfiles con repetición. La mayor diferencia absoluta al recalcular en CPU la pérdida seleccionada fue de 1.4e-05.

El cálculo indicativo de ejecución y compilación suma USD 0,2004. Al incluir la espera desde la solicitud se obtiene USD 0,3534, con una acumulación estimada de USD 25,8640 desde el 77. Estas estimaciones se basan en las tarifas de trabajo de la serie y no incluyen un cierre de facturación. Se eliminaron ambos trabajos, dos depósitos, dos cuentas temporales y el repositorio de imágenes. Se comprobaron la lista inicial de servicios y las asignaciones IAM sin condición de las cuentas de servicio del proyecto.

## Decisión técnica

La familia 2 obtuvo más aciertos en los perfiles originales y en la oclusión móvil. En los originales añadió 63 aciertos y perdió 43 frente al control. También llevó siete controles nuevos por encima de 90 % de probabilidad de cruce y dejó seis por debajo. Con oclusión marcada por la calidad, el desplazamiento temporal medio bajó de 1,550 a 0,842 s. Al ocultar esa caída de calidad el desplazamiento de la misma red volvió a subir a 1,080 s.

La familia 3 resistió el cambio de color global y redujo los controles con alta probabilidad en la prueba de destello. En cambio, en perfiles originales sacrificó 29 aciertos netos, y con fuga cromática hacia la falange asignó alta probabilidad a 24 controles frente a 21 del modelo base. La familia 1 mantuvo su predicción ante la deriva aditiva uniforme, pero fue especialmente vulnerable al tejido oculto. Los resultados justifican estudiar por separado la calidad anatómica y la coherencia de las referencias antes de decidir qué fuente de evidencia utilizar.

La ausencia de cambio ante un desplazamiento común es una propiedad de la transformación matemática. Las cámaras reales pueden producir reflejos espacialmente variables o cambios saturados difíciles de separar de la recuperación. Los resultados de selección no demuestran un aumento de cobertura ni una reducción de falsos positivos del sistema en uso.
