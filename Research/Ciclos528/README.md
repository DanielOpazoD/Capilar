# Capilar 528–532 · ¿Qué se puede confirmar en un clip corto?

[Panel interactivo](Capilar532.html) · [Resultados completos](Resultados532.json) · [Comparación por archivo](Comparacion532.csv) · [Plan previo](Plan532.md)

**Decisión.** Las dos variantes quedan en investigación. Se conserva 526 para la ruta larga, sin cambiar Swift ni el iPhone. Se recupera alguna medición en videos que comienzan durante la presión, pero todavía se pierde casi toda la cobertura y ninguna mano obtuvo cifra en las dos variantes. Estudio técnico con datos simulados, sin validación clínica.

## Examen separado por mano

72 manos nuevas, con tres cursos y tres codificaciones por mano. De las 216 recuperaciones, 150 alcanzan el primer cruce del 90 % desde el inicio de la retirada y 66 quedan truncadas. Los controles son 216 detenciones al 89 o 89,5 % y 216 escenas sin blanqueamiento del objetivo. La referencia procede de la curva programada. Los clips se recortaron al decodificar, con entre 1,13 y 1,87 s antes y 1,7 a 2,2 s después de la retirada. No se han evaluado todos los posibles efectos de codificar directamente un archivo corto.

| Lector | Cifras en 150 | Error <0,5 s | FP en 432 | Anticipos en 66 |
|---|---:|---:|---:|---:|
| 526, por duración mínima | 0 | 0 | 0 | 0 |
| Ajuste exponencial aislado | 39 | 26 | 46 | 4 |
| Promedio de redes | 38 | 30 | 46 | 9 |
| 532 sin reposo | 1 | 1 | 0 | 0 |
| 532 con comprobación de reposo | 3 | 3 | 0 | 0 |

Cobertura puntual entre cruces visibles de 0,67 % y 2 %. Sobre todas las recuperaciones programadas equivale al 0,46 % y 1,39 %. Errores absolutos de 0,324 s sin reposo y 0,349, 0,409 y 0,162 s con reposo. Pocos datos para afirmar una mejora en precisión. Cero FP por mano en 72 manos aún permite una tasa de aproximadamente 4,1 % en el límite superior binomial unilateral del 95 % si las manos son independientes e intercambiables. Las 432 tomas están agrupadas. Las rutas cortas carecen de salida ≥8 s. El estudio tampoco estima falsos positivos de 526 en otros videos.

526 requiere al menos 9,9 s después de la retirada y 381 no devuelve cifras. El comparador de toda la tabla utiliza esa imposibilidad por diseño. Se ejecutaron ambos lectores y el nuevo desde películas FFV1 recortadas para comprobar los cuatro casos con cifra. [Paridad](Paridad532.json). La variante con reposo usa el mismo recorte de presión con 16 fotogramas iniciales de la escena original suministrados aparte. Estos datos solo comprueban la cercanía del color final. Encontrar automáticamente ese reposo dentro de una grabación continua queda pendiente.

## Qué se aprendió

- **528.** Se compensa el cambio global por canal para detectar movimiento. El inicio se situó a menos de 101 ms de la referencia en 630/648. Error absoluto medio de 58 ms. Esto no demuestra localización anatómica correcta.
- **529.** El lector pasa de 48 × 80 a 108 × 192. Ancla 56 puntos candidatos de textura y borde con flujo óptico bidireccional a un fotograma común. Una traslación robusta mueve nueve regiones y cuatro referencias. Esto aproxima el seguimiento. No segmenta explícitamente los pliegues ni certifica que todas las regiones sigan el mismo tejido al deformarse.
- **530.** Factorial de señal local o relativa a la falange, con o sin supervisión auxiliar para reconstruir el contraste de la variante RGB. El entrenamiento usa tres codificaciones de cada escena. En inferencia cada video se procesa por separado.
- **531.** Cuatro inicializaciones pareadas por arquitectura, 16 GRU en cuatro NVIDIA L4. 144 manos de entrenamiento y 24 de selección de pesos. El conjunto de desarrollo incluye las 24 de selección y 24 adicionales. Se entrenó además un bosque de 192 árboles con las manos de ajuste. Las puntuaciones de las redes no están calibradas. [Registro de GPU](nube/Nube.json) y [restauración](nube/Restauracion.json). Estimación de ejecución con espera de USD 0,12, sin conciliación de factura.
- **532.** Se contrastan curva libre, rampa y parada, estabilidad al quitar dos muestras, saturación, referencia vecina y concordancia entre zonas y redes. Se fija la política antes del examen. La cota del ajuste es una aproximación por perfil y no un intervalo de confianza calibrado. La prueba de prefijos de red opera desde matrices ya extraídas. El detector y el seguimiento son retrospectivos.

Gemini Neon XHigh revisó la identificabilidad antes del examen y los resultados después. A partir de su segunda revisión se desglosaron los filtros sin cambiar las reglas. En el orden de [la auditoría](Perdidas532.json), de 150 cruces visibles, 101 superan seguimiento y movimiento, 35 también superan amplitud y concordancia, 34 iluminación, 29 evidencia de cambio, 23 ajuste, 15 estabilidad y 9 los restantes criterios comunes. Las condiciones finales dejan una y tres cifras. Este orden afecta la atribución de las pérdidas. En RGB, CRF18 y CRF28 superan el seguimiento 39, 34 y 28 de 50 respectivamente.

[Gemelos](Gemelos532.json). En 76 de 216 parejas la matriz del lector era idéntica a la del control detenido. Esto incluye 14 de las 150 recuperaciones con cruce en la ventana. En esas 14, se encontraron diferencias de píxeles en 12 pares a resolución original, 12 tras reducir y 7 en un recuadro fijo alrededor del punto estimado. Esas diferencias pueden deberse al códec o al fondo. Los otros 136 casos tienen matrices distintas y eso tampoco garantiza discriminación. En pruebas sobre matrices, parpadeo, contraste atenuado y anulación del color local eliminaron las cifras. Quitar 0,2 s dejó una por ruta. La sensibilidad sigue siendo frágil.

**Prioridad siguiente.** Comparar sobre otras manos el muestreo actual contra 30 Hz a resolución nativa dentro de una máscara deformable, midiendo por separado error de ubicación, saturación y pérdida de contraste. Cruzarlo con 0,5 s de reposo y distintas duraciones tras soltar. Mantener los controles de detención y buscar replicación en videos reales con tiempos independientes.

## Reproducción

El ZIP incluye los pesos, el lector corto y las señales sintéticas. Para repetir el examen sin GPU, desde Research/Ciclos528 con Python 3.12, NumPy, OpenCV y PyTorch en CPU, ejecutar los comandos siguientes. Se probó con NumPy 2.5.5, OpenCV 5.1.0 y PyTorch 2.15.0. El resultado numérico puede depender de la plataforma.

```sh
python3 -B evaluar532.py
python3 -B perdidas532.py
python3 -B validar532.py
python3 -B -m unittest pruebas532
python3 -B panel532.py
python3 -B lector532.py --video corto.mov
```

La opción --reposo acepta un archivo separado de al menos 22 fotogramas, misma mano, posición y exposición. Se usan los 16 iniciales. Se requiere video vertical 9∶16 cercano a 30 fps. El lector experimental acepta recortes breves. Para videos largos y para regenerar los datos se necesita el repositorio completo y su entorno histórico. Los originales personales y las credenciales quedan fuera del paquete.

En el repositorio, cargar entorno.sh y ejecutar bash simular532.sh render, luego extraer530.py con los grupos ajusteA ajusteB validacion desarrollo examen replica extra y ampliar532.py con validacion desarrollo examen replica extra. datos530.py prepara las entradas de entrenamiento en el directorio privado nube dentro de build/ciclos528. perfil532.py requiere scikit-learn para volver a entrenar. La regeneración de las pruebas de paridad y de gemelos usa los MP4 originales del banco. El sello cubre el código de decisión y los pesos. No se reajustaron tras examinar las 72 manos. La reserva 2.1.5 permanece aparte.
