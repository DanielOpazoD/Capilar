# Capilar 534–538 · Identidad del pulpejo en videos cortos

[Panel sin conexión y secuencia del error](Capilar538.html) · [Plan inicial](Plan538.md) · [Examen](Resultados538.json) · [Réplica](Confirmacion538.json) · [Control de identidad](VetoVecinos538.json)

**Decisión.** Conservar la ruta larga 526 y el lector corto experimental 532. No promover 538 ni su variante sensible al iPhone. El nuevo control de identidad 538R se ensaya por separado. No hay validación clínica. Tanto el tiempo como la mano correcta son necesarios. Un acierto numérico en las tablas solo verifica el tiempo.

## Resultados antes de la corrección de identidad

Cada mano aporta un curso completo, uno detenido al 89 o 89,5 % y otro sin blanqueamiento del objetivo, en RGB y H.264 con CRF18 y CRF28. Los cortes son posteriores al inicio de la retirada y se repiten sobre los mismos videos. Las tablas muestran cifras emitidas en cruces observables, aciertos con error absoluto menor de 0,5 s y falsos positivos en controles. La variante estricta no anticipó el cruce en los videos truncados ni tiene función de prolongación.

| Ventana | Examen de 72 manos | Aciertos | FP / 432 | Réplica de 64 manos | Aciertos | FP / 384 |
|---|---:|---:|---:|---:|---:|---:|
| Corta de 1,7–2,2 s | 0/159 | 0 | 0 | 5/126 | 5 | 0 |
| 1 s | 0/30 | 0 | 0 | 0/30 | 0 | 0 |
| 2 s | 0/162 | 0 | 0 | 8/144 | 8 | 1 |
| 3 s | 3/189 | 3 | 0 | 10/168 | 9 | 1 |
| 5 s | 7/195 | 6 | 0 | 16/177 | 15 | 1 |

532 sin reposo obtuvo 2/159 y 1/126 en los recortes cortos, sin FP. 538 estricta consiguió 0/159 y 5/126. La dirección de la comparación cambió. En la réplica el error absoluto medio fue 0,084 s en las cinco cifras emitidas por 538, procedentes de cuatro manos. No es un error estimado sobre toda la población. En el examen, la media a 3 y 5 s fue 0,076 y 0,148 s. La excepción de 5 s fue el archivo 326, con 1,604 s frente a 1,100 s. La retirada se localizó a tiempo. Tanto el ajuste (1,802 s) como el promedio neuronal (1,566 s) llegaron tarde.

La combinación de 532 y el modo sensible de 538 se definió después del examen, antes de la réplica. En esta última consiguió 11 aciertos de 126 y un FP. Se descarta por el criterio de seguridad. No sumar las cinco ventanas como muestras independientes. Las escenas simuladas no sustituyen dispositivos ni personas reales.

## Cinco cambios

1. **534.** La imagen reducida sirve para localizar la maniobra. La lectura cromática usa píxeles a resolución nativa y marcas temporales en una rejilla de 30 Hz. Primer movimiento del operador como origen. Se evalúan cortes de videos ya codificados. No se recodifica un archivo por duración.
2. **535.** Seguimiento de ida y vuelta sobre textura, con traslación común y un desplazamiento local regularizado. Se estudian 25 celdas del pulpejo y ocho de referencia. La malla aproxima el tejido, sin reconstrucción anatómica certificada.
3. **536.** Se miden 25 posiciones por celda y se registran recorte de canales y soporte. La malla recuperó diferencias en 9 de 14 pares antes idénticos. La diferencia de píxeles no demuestra recuperación. Al cambiar el soporte válido puede cambiar la curva aunque el tejido no cambie. El lector rechaza baja calidad.
4. **537.** Cuatro variantes por cuatro inicializaciones, convolución temporal causal y GRU. Se contrastan señal local y relativa, con y sin pérdidas auxiliares de predicción, residuo y comparación de parejas. Un bosque óptico, el ajuste de decaimiento y la concordancia temporal complementan las redes. Los valores de confianza no son probabilidades clínicas.
5. **538.** Evaluación por prefijos. Las 144 manos de ajuste y las 24 de validación se separaron de 96 de desarrollo y de los dos exámenes. Los cortes se fijaron mediante el máximo de errores de desarrollo y un margen, sin garantía poblacional. La primera ventana comienza durante la presión. El reloj del lector no recibe ni el T90 ni la retirada programada. La prueba de malla inmóvil mantiene los indicadores de flujo, y la de 10 Hz mantiene la última muestra de color entre cuadros. Son intervenciones sobre señales. A 5 s hubo seis aciertos con la versión completa, cinco con malla fija y cinco a 10 Hz. Esto no basta para establecer superioridad.

Gemini Neon XHigh recomendó comparar malla y cadencia por pares y exigir evidencia física y temporal independiente. Se aplicaron esas pruebas. Quedan abiertas la calibración formal de riesgo por mano y la replicación por cámara.

## Qué se confundió

El control 426 de la réplica, mano 31085016, tenía dos dedos y un guante azul. La retirada se identificó con error inferior a un fotograma. La malla siguió al vecino derecho, aunque el objetivo comprimido era el izquierdo. El simulador programó actividad en el vecino. La misma grabación originó la falsa confirmación de 2, 3 y 5 s. [Auditoría](Errores538.json). La calidad del flujo fue alta porque el algoritmo seguía bien el dedo equivocado.

El prototipo 538R comprueba si el extremo del guante antes de la retirada es compatible con el centro seguido. Si se contradicen, se abstiene. No transfiere una cifra de un dedo a otro. En la réplica vetó los archivos 423 y 426, que compartían ese error. Una de las cifras eliminadas coincidía por tiempo con la referencia. Es una corrección posterior motivada por la propia réplica y no certifica su rendimiento. El veto necesita contraste cromático del guante, y puede quedar inactivo con guantes neutros o sin guante.

## Estrés con 40 manos adicionales y actividad vecina

Se fijó 538R antes de puntuar otras 40 manos, 360 videos con actividad vecina programada. Tanto 538 como 538R acertaron 2/81 en los recortes cortos, 0/18 a 1 s, 1/90 a 2 s, 7/105 a 3 s y 7/111 a 5 s, sin FP observados en 240 controles ni cifras en truncados. El veto no cambió ninguna emisión. Este banco no reprodujo la falsa activación y no demuestra que el veto la prevenga en otras manos. El siguiente objetivo es etiquetar el dedo realmente seguido en todo el banco y comprobarlo antes de medir. Separar los fallos anatómicos de los temporales.

## Reproducción

En la carpeta Research/Ciclos534 del paquete, usar Python 3.12, NumPy, OpenCV y PyTorch. Las pruebas desde matrices se ejecutan en CPU. Se incorporaron los dos módulos ópticos anteriores necesarios para el lector.

```sh
export PYTHONPATH="../Ciclos528"
python3 -B -m unittest pruebas538
python3 -B evaluar538.py
python3 -B confirmar538.py
python3 -B reto538.py
python3 -B panel538.py
python3 -B lector538r.py --video corto.mov
```

La última orden admite clips verticales 9∶16 cercanos a 30 fps, comenzando durante la presión, en el intervalo de duración estudiado. La versión estricta original se ejecuta con lector538.py. El paquete contiene señales sintéticas de evaluación, pesos, código y cuatro fotogramas de simulación. No incluye la grabación personal, credenciales, videos del banco ni el repositorio histórico completo. Los modelos se entrenaron en cuatro GPU NVIDIA L4 con 1.966.080 presentaciones de secuencias. Estimación con espera de USD 0,119, sujeta a conciliación de factura. [Ejecución](nube/Nube.json) y [restauración de recursos](nube/Restauracion.json).

La regeneración de videos, las comparaciones con 532, el entrenamiento y la reproducción desde MP4 requieren el repositorio completo y su entorno. Ejecutar los scripts simular538.sh, replica538.sh y vecinos538.sh con el argumento render. Se conservan el sello inicial, los resultados por toma, las matrices de las dos pruebas y el reto de vecinos. Las decisiones de 532 y la identidad del guante se suministran precalculadas en la réplica y el reto respectivos. Los archivos personales no participaron del entrenamiento.
