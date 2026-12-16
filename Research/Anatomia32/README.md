# Capilar 32 · ¿Sigue el mismo pulpejo?

La cámara registra luz y movimiento. El objetivo es estimar el tiempo desde que empieza a retirarse el operador hasta que el pulpejo presionado recupera el 90 % del cambio producido por la presión. En el simulador conocemos la curva local de recuperación. En una grabación real solo observamos indicios ópticos. La cámara no mide la fuerza ni permite identificar capilares individuales.

**Conclusión del examen B.** En las 539 cifras emitidas, el centro se mantuvo sobre el pulpejo correcto en todas las muestras revisadas. Solo 434 conservaron al menos el 95 % de cada una de las dos cuadrículas en el pulpejo durante todo el tramo evaluado. Acertar el sitio tampoco demuestra que se acierte la duración. Solo 363 de las 539 cifras tuvieron un error inferior a medio segundo.

Investigación local con datos simulados. No hay validación clínica ni comparación nueva con personas. Las aplicaciones de macOS e iPhone conservan la versión 2.1.16. El número principal sigue siendo el T90. En la app Swift se busca el cruce de una señal de color y se comprueba su estabilidad. En este laboratorio unas redes predicen la duración a partir del video completo. El final estimado puede caer entre dos fotogramas y no constituye evidencia directa del retorno de la sangre.

[Protocolo inicial](Plan.md) · [Prueba B](PruebaB.md) · [Resultados por grupo](datos/Resumen.json) · [Código del lector](analizar32.py)

## De la imagen a la cifra

1. Localizar una ráfaga de movimiento y retroceder hasta el comienzo estimado de la retirada. El momento en que queda descubierto el tejido es posterior. No se inicia el reloj al ver el color blanco.
2. Comparar la toma de presión, unos 0,38 s antes del inicio estimado, con varias tomas posteriores. Una red convolucional de 187.992 parámetros estima el mapa de contacto y clasifica cada píxel visible como fondo, pulpejo, falange del dedo elegido, vecino, operador, uña del operador o guante. La representación solo modela la uña del operador descubierto. No resuelve por sí sola el caso de una uña del paciente hacia la cámara.
3. Elegir la punta en la imagen final y seguirla retrospectivamente. Contrastar el centro de la cuadrícula alineada con la red cada 0,4 s aproximadamente, desde 0,55 s hasta el final del archivo. Vetar una trayectoria si hay huecos, saltos, soporte escaso de contacto o desacuerdo de sitio. El umbral de discrepancia entre red y trayectoria es de 10 píxeles. Una oclusión sigue siendo un periodo sin observación directa.
4. Extraer dos cuadrículas de 25 parches del pulpejo, 36 de referencia y una referencia superior del campo. El programa puede usar también color de la falange, fondo y movimiento. El objetivo es una sola zona, aunque la estimación dependa de varias zonas. El detector de 30 decide si hay señal, exige seguimiento durante al menos 10 s y conserva sus umbrales. Por eso algunas maniobras se rechazan incluso si se sigue bien el dedo.
5. El reloj inicial de la ronda 31 combina redes. La adaptación de 32 parte de sus pesos pareados, aprende a distinguir cambios de duración sin cambiar de dedo y contrasta dos dedos con el mismo tiempo. Estima una distribución de tiempos y cuánto tarda en desaparecer la probabilidad de que la recuperación siga pendiente. Combina la media de la primera y el área de la segunda con pesos 70 % y 30 %. El final en el archivo es inicio estimado más duración estimada. Los intervalos de la versión previa no se transfieren al reloj nuevo porque no están recalibrados.
6. En la prueba B, una segunda red independiente de los cuadros de recuperación estima dónde se hizo la presión. Solo ve la toma previa. Se exige un máximo de 12 píxeles de distancia a la primera posición alineada disponible desde 0,50 s tras el inicio estimado y una masa local de al menos 0,55. La segunda red solo puede vetar. No cambia la duración.

## Comparación final sobre el mismo examen

400 familias aportaron dos recuperaciones por familia, una sola y otra con el vecino recuperándose a una velocidad distinta. Cada una de esas familias y otras 1.600 aportaron un control donde únicamente se recuperaba el vecino. Las cifras de este banco adversario dependen del diseño y no estiman una prevalencia poblacional. [Recuentos completos](datos/Testigo.json).

| Indicador | Lector 31 | 32 sin testigo | 32 con testigo |
|---|---:|---:|---:|
| Cifras en 800 recuperaciones | 501 · 62,6 % | 544 · 68,0 % | 539 · 67,4 % |
| Error inferior a 0,50 s entre cifras | 236 · 47,1 % | 367 · 67,5 % | 363 · 67,3 % |
| Aciertos sobre las 800 recuperaciones | 29,5 % | 45,9 % | 45,4 % |
| Error absoluto medio | 1,242 s | 0,456 s | 0,450 s |
| Mediana del error absoluto | 0,568 s | 0,282 s | 0,281 s |
| Percentil 95 del error absoluto | 4,395 s | 1,306 s | 1,302 s |
| Centro en el vecino en alguna muestra evaluada | 94 | 1 | 0 |
| Cifras falsas en 2.000 controles | 385 | 1 | 0 |

El testigo descartó cinco cifras, incluidas cuatro correctas, y la falsa alarma del último banco. Elegí conservar esta opción por la prioridad de evitar confusiones de dedo. Con cero falsas alarmas sobre 2.000 familias el límite superior binomial unilateral al 95 % es 0,15 % bajo este diseño. El riesgo real sigue siendo desconocido.

La ganancia de 127 aciertos frente a 31 tuvo un intervalo de 92 a 162 en 10.000 remuestreos de familias completas. El cambio del error medio fue de −0,792 s, con intervalo de −0,935 a −0,657 s. Las poblaciones aceptadas por cada lector cambian. Los resultados del ajuste temporal con la misma selección pueden verse en el examen A.

| Grupo B | Recuperaciones | Cifras | Error < 0,50 s |
|---|---:|---:|---:|
| Operador descubierto | 400 | 257 | 170 |
| Con guante | 400 | 282 | 193 |
| Tres dedos | 200 | 105 | 66 |
| T90 < 6 s | 496 | 325 | 243 |
| T90 ≥ 6 s | 304 | 214 | 120 |
| Con señal solo en el pulpejo | 400 | 271 | 183 |
| Con dos señales simultáneas | 400 | 268 | 180 |

Los grupos se solapan. La mayor ganancia ocurre cuando también se recupera el vecino. En las 539 cifras, 537 inicios quedaron a 0,10 s o menos del real y 364 instantes finales a menos de 0,50 s del final real. Hubo 363 duraciones con error inferior a 0,50 s y 362 cumplieron además el objetivo de inicio. Los errores de inicio y fin pueden compensarse.

## ¿Es la misma zona?

La [auditoría geométrica](datos/Soporte.json) repite el seguimiento con los pesos congelados y reconstruye las muestras sobre la superficie simulada. Para cada cifra evalúa desde 0,50 s después de la retirada real hasta la muestra más cercana al final estimado. La separación máxima entre muestras fue de 0,10 s y la distancia temporal máxima al final fue de 0,05 s.

- El centro estuvo en el pulpejo presionado en 539 de 539 lecturas y a un máximo de 8 píxeles de la marca de presión en 508. La mediana de la distancia entre primera y última posición, compensada la traslación, fue de 0,27 píxeles y el máximo de 1,56. Se usan imágenes de 90 × 160. La tolerancia de 8 píxeles es experimental y no define un radio clínico.
- Se reconstruyeron 400 ubicaciones por cuadrícula y muestra. En 434 lecturas ambas cuadrículas conservaron al menos un 95 % de soporte geométrico en el pulpejo en cada instante revisado. La cuadrícula alineada incluyó más del 1 % de vecino en 17 y más del 1 % de fondo en 180, al menos una vez. La central superó el 1 % de operador al inicio en una lectura anterior al tramo evaluable.
- Estas métricas cubren las posiciones observadas de las cuadrículas principales. No incluyen toda la mezcla óptica por desenfoque y compresión ni certifican la pureza de las referencias externas. La mano se traslada como un conjunto después de renderizarse. No hay deformación de piel, cruce físico de dedos ni giro dinámico independiente en este banco.

## Pruebas que llevaron al lector B

- [Auditoría retrospectiva de 31](datos/Auditoria31.json). Entre 1.489 lecturas de recuperación, 1.483 inicios resultaron próximos al real y 725 duraciones acertaron. El banco favorecía al dedo izquierdo y el movimiento del operador tenía una dirección fija. No se reentrenó con esas etiquetas.
- [Examen A](datos/examen.json). En 320 recuperaciones el localizador anterior mantuvo el dedo correcto en 216 y el nuevo en 314, contando también las trayectorias que acabaron sin cifra. Con la guía y el veto fijos, el reloj anterior acertó 114 de 215 cifras y el adaptado 132 de 215. No hubo cifras en 160 controles. Al intercambiar la presión y conservar exactamente la imagen de reposo, la red localizó ambos centros en 160 de 160 pares. Con dos copias del reposo y sin imagen de contacto acertó ambos en cero pares.
- [Prueba de señuelo A](datos/Contraste.json). La revisión de Fable 5.2 motivó el ensayo factorial y el testigo ciego al color posterior. El lector anterior dio 420 cifras en 2.000 controles de vecino y 32 dio cuatro, dos de ellas nuevas. En los cuatro fallos siguió al vecino. El límite superior unilateral de nuevas falsas alarmas fue de 0,315 puntos porcentuales. En 74 de 320 pares leídos, añadir color al vecino alteró el resultado en al menos 0,50 s. La diferencia mediana fue de 0,207 s. El testigo se desarrolló después y se examinó en familias distintas.
- [Cambio de duración](datos/transferencia.json). En 70 de 120 pares donde se leyeron ambos tiempos sobre el mismo dedo, 32 ordenó correctamente los 70 cambios. La diferencia simulada fue de 4,275 s y la diferencia mediana medida de 4,05 s. Selección condicionada a dos lecturas.
- [Saltos de cámara](datos/intruso.json). El inicio original falló en las 80 recuperaciones con un salto. Se emitió una única cifra y no fue correcta. El movimiento global sigue siendo una limitación crítica.
- [Movimiento relativo](datos/Movimiento.json). Otro observador calcula flujo óptico del operador relativo a la falange. Con temblor previo acertó 143 de 160 inicios frente a 40 del detector original. Con cámara estable acertó 148 frente a 158. Ante 160 secuencias de temblor sin retirada, el observador relativo propuso cinco inicios. Son eventos candidatos, no cifras falsas de T90. Este lector se ejecuta en paralelo como diagnóstico y no interviene en la tabla de la prueba B. No se ha demostrado que su uso mejore el T90 extremo a extremo.

## Repetición local

Los pesos y las grabaciones se mantienen en el directorio local de compilación. Los manifiestos de [32](congelado32.sha256) y [B](previa32.sha256) fijan los archivos examinados. La reserva 2.1.5 no se utilizó. Para el entorno de esta ronda se usaron Python 3.12, PyTorch 2.15, OpenCV 5.1, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.10, FFmpeg y rsvg-convert. Se utilizó MPS para entrenar y CPU para inferir.

Desde la raíz del repositorio, con el entorno Python activo y los modelos locales de las rondas anteriores y de 32 disponibles, ejecutar lo siguiente.

```sh
cd Research/Anatomia32
source ./entorno.sh
"$p" analizar32.py /ruta/video.mov /ruta/resultado-nuevo.json
bash verificar.sh
```

La verificación coteja los pesos, ejecuta las pruebas de las rondas 30 a 32, recalcula los contrastes desde los CSV y regenera el gráfico y el visor. Si está disponible playwright-core, comprueba también el visor con Chrome. Para un visor privado separado, ejecutar `"$p" visor32.py "$work" /ruta/de/salida /ruta/video.mov` únicamente con una toma legible que tenga detección de inicio. Ese archivo HTML lleva fotogramas embebidos y debe conservarse localmente.

[Reproducir](reproducir.sh) vuelve a generar el experimento en un clon con los recursos anteriores y sin resultados de 32. La red espacial usa 4.800 pares de 1.200 familias. El reloj se ajusta sobre 1.647 señales de 694 familias que pasan el seguimiento, a partir de 2.160 clips de 720 familias. La [selección en desarrollo](datos/politica32.json) se realizó sobre 100 lecturas, con pesos de mezcla predefinidos. El testigo usa 2.400 imágenes de contacto del entrenamiento espacial. El entrenamiento en GPU puede dar pesos distintos. Se deben conservar los resultados de cada réplica por separado.

La siguiente prueba útil es estimar la huella completa de presión con movimiento local de piel y excluir las referencias que atraviesan los bordes. Hacen falta videos reales anotados por observadores independientes para contrastar el inicio, el sitio y el final, sin asumir que un buen resultado sintético se trasladará a un iPhone.

Para comprobar que la referencia se mantuvo intacta se recuperaron los dos archivos históricos que recibieron parámetros opcionales y se recalcularon las 2.800 decisiones de B. Las 886 cifras históricas coincidieron exactamente, sin cambios entre abstención y lectura. Se puede repetir desde esta misma carpeta tras cargar el entorno.

```sh
mkdir -p "$work/referencia"
git -C "$root" show 1c3e74f:Research/Curva22/extraer.py > "$work/referencia/extraer.py"
git -C "$root" show 1c3e74f:Research/Ritmo30/observar30.py > "$work/referencia/observar30.py"
PYTHONPATH="$work/referencia:$PYTHONPATH" "$p" comparar_base32.py "$root/../outputs/Capilar-32"
```
