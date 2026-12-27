# Cómo se hizo la prueba de Capilar 552–556

[Resultados y decisión](README.md) · [Visor de pares](Capilar556.html) · [Plan original](Plan.md) · [Archivo](EnsayoMemoria.md) · [Réplica](Replica556.md) · [Pronóstico óptico](Contraste556.md)

## Tres preguntas y tres referencias

1. **¿Cuándo empezó la retirada?** La referencia es el primer movimiento de salida del operador programado en el simulador. El lector estima ese instante con las imágenes. El error de retirada queda incluido en la medición. El mecanismo de localización de 544 requiere observar aproximadamente los primeros 2,12 s desde el comienzo del archivo. El análisis de un prefijo es retrospectivo.
2. **¿Qué cambió en el pulpejo?** Se compara el color de zonas de la huella con ocho referencias sobre la falange. El color observado al final de la grabación puede resultar de la perfusión simulada, la luz, la presión, la geometría o la cámara. Se predice su valor medio entre 9 y 10 s en el reloj del lector. La ventana tardía se usa como supervisión o auditoría. Una zona necesita al menos cuatro de seis muestras válidas para tener referencia.
3. **¿Ya se alcanzó el T90?** La referencia es el primer cruce del 90 % de la recuperación global simulada del tejido comprimido, muestreado a 30 Hz. Mantenerse cerca del último color es una comprobación distinta. Una detención antes del cruce continúa siendo un control. La decisión se limita a 8 s desde la retirada estimada. Las curvas que cruzan después del corte cuentan como pendientes. La salida sin cifra no se clasifica como prolongación.

No se supuso un porcentaje universal en el que termine la recuperación visual. Tampoco se evaluó el pronóstico de pacientes ni el momento en que una persona habría parado el cronómetro.

## Cinco cambios

| Ciclo | Funcionamiento | Comprobación |
|---|---|---|
| 552 | Partir de la misma malla de 13 × 13 puntos de 545 y la huella de 546, anclada a los 0,6 s. Seguirla, agruparla en nueve sectores, corregir la deriva cromática y conservar la calidad de cada sector. | La geometría del simulador evalúa la localización después de guardar las predicciones. |
| 553 | Cuatro arquitecturas de salida y objetivos sobre el mismo codificador causal, con cuatro inicializaciones por variante. Predecir evento, cruce, reloj y nivel. Añadir color final por zona, cambio a 0,4 s, estabilidad, residual y comparación entre pares. | Contrastar los relojes con la mediana de entrenamiento y una mediana condicionada al tiempo visto. Ninguna de las dos entra como indicación de verdad. |
| 554 | Ajustar escalas e interceptos locales con un tiempo compartido sobre formas exponenciales estiradas. Combinar dispersión de la red, pendiente, incertidumbre, desacuerdos y errores de predicción ya vencidos. | Comparar dos distribuciones previas del reloj y exigir evidencia de equivalencia para etiquetar una meseta. La meseta estricta es un dato auxiliar. |
| 555 | Dos series ordinarias, otra enriquecida en lentos y 24 manos con pausas, amplitudes y detenciones variables. Cada mano aporta llegada, detención y ausencia de blanqueamiento. | Cambiar la cola sin tocar el inicio y comprobar que las salidas del prefijo no cambian. Someter los canales a cuatro perturbaciones adicionales. |
| 556 | Entrenar una decisión de confianza independiente para cortes cortos y otra para ventanas largas. Una lectura de 544 se conserva en la rama corta. | Fijar la política antes de confrontarla con las cuatro series. Repetir aparte la prueba a 2 s y la sensibilidad a la corrección de la falange. |

### Qué aportó la revisión de Fable 5.2 Max

La revisión propuso tratar el valor terminal como incierto, compartir la dinámica entre regiones sin imponerles el mismo color final, comprobar la sensibilidad a los supuestos rápidos y lentos y medir cuánto aporta el video sobre un simple reloj. También advirtió que una regla de meseta extremadamente estricta puede llegar demasiado tarde. Se incorporaron esos controles. El ajuste temporal de 554 es un modelo de trabajo con dos distribuciones previas. Sus bandas y las puntuaciones neuronales no tienen calibración clínica.

### Separación de los bancos

| Función | Manos | Observaciones |
|---|---:|---|
| Entrenamiento | 264 | 2.376 archivos de desarrollo. 102 manos con ventana completa. |
| Selección entre épocas | 32 | 288 archivos. 14 manos con ventana completa. |
| Confianza y umbrales | 280 | 140 para aprender la confianza y 140 separadas, con umbral conservador sobre ambos bloques. La rama extendida usa 44 y 44 manos, cada una en tres cortes. |
| Examen principal | 152 | 48 + 48 + 32 + 24 manos nuevas, 1.368 archivos y cuatro lecturas por archivo. |
| Archivo adicional | 96 | Usado previamente para examinar 544. Fuera del desarrollo y del examen principal de 556. |
| Réplica de seguridad | 64 | 576 archivos nuevos creados tras detectar un error adicional en el archivo. |

La reserva 2.1.5 no se abrió para calibrar. Los codificadores de una misma mano siempre permanecieron juntos. Las manos sintéticas comparten familias de curvas, anatomía y cámara. Las semillas distintas reducen duplicaciones y no garantizan independencia en la práctica.

### Señal y aprendizaje

* El video se decodifica a 30 Hz. Se conservan 28 instantes de 0,4 a 2,2 s a 15 Hz y otros 39 de 2,4 a 10 s a 5 Hz. El tiempo se cuenta desde el movimiento, también cuando parte de la piel permanece oculta. La primera referencia cromática está en las muestras 2 y 3, contando desde cero. No es un basal de reposo.
* Cada instante aporta 93 canales antes de las diferencias y promedios. En cada sector se estima el cambio de los logaritmos de B, G y R respecto a la referencia temprana, descontando la deriva de la falange. El contraste de trabajo equivale a 22 veces el cambio de log(R/G) corregido. Se atenúan los puntos sin soporte cromático, recortados o fuera de la huella. No es una medida absoluta de hemoglobina.
* El codificador temporal utiliza dos capas densas, dos convoluciones causales y una GRU de 80 unidades. Los brazos comparten esta estructura. Las diferencias corresponden a la supervisión. El primero aprende directamente, el segundo añade el futuro óptico, el tercero añade el residual y una penalización suave a los retrocesos y el cuarto añade el orden de los pares. Las predicciones a 0,4 s usan el primer instante de muestreo que alcanza ese plazo. Se selecciona la época por la pérdida de las tareas comunes en un banco disjunto.
* En CPU las convoluciones se calculan con ventanas y productos matriciales equivalentes. Se comprueba la concordancia en las 16 redes. Las marcas de tiempo y las diferencias visibles aportan información temporal. El identificador, el códec, la condición oculta y la geometría verdadera no son variables de decisión.
* El modelo físico evalúa 520 combinaciones de tiempo, forma y demora. El diccionario admite tiempos mayores de 8 s para poder representar una recuperación en curso y evitar forzarla dentro del intervalo. No se informan esas cifras. Se verifica la sensibilidad a dos supuestos temporales centrados en 1,3 y 3,8 s. La compatibilidad de un ajuste requiere curvatura, sensibilidad menor del 15 % y anchura relativa no mayor del 20 %.
* La equivalencia local exige un tramo cercano a 0,8 s con pendiente e incertidumbre combinadas inferiores al 4 % de la amplitud por segundo, cuatro sectores o más, amplitud y soporte suficientes, acuerdo espacial y discrepancias menores del 3 % frente al modelo físico y la predicción. Un cruce puede anteceder a esta comprobación. Ni baja pendiente ni equivalencia por sí solas autorizan un T90.
* La lectura final combina los indicadores con 192 árboles extremadamente aleatorizados por régimen. El umbral supera en 0,02 la mayor puntuación peligrosa elegible del desarrollo y tiene mínimo de 0,70. Se considera peligro una cifra anticipada, en un control, en tejido incorrecto o con error de 0,5 s o más. El umbral resultó 0,9301 en corto y 0,9089 en extendido. Se registran por separado los riesgos de seguridad y los errores de tiempo. Las dos ramas se puntúan de forma independiente.

### Alcance de las referencias

La posición central debe permanecer en la región comprimida y al menos el 80 % de los puntos seleccionados en el dedo objetivo durante al menos el 80 % de los instantes válidos. Para 544 se revisa el núcleo de 25 puntos. En las propuestas adicionales se revisa también la huella activa. Las máscaras usan el instante disponible más próximo a 10 Hz. Esto no demuestra que se siga cada célula de piel. En 24 manos lentas antiguas de calibración no había máscaras y solo se controló el error temporal. Todas las manos de examen tienen máscaras.

La envolvente empírica nominal del 90 % usa el máximo error normalizado por mano en el bloque de calibración con soporte. En las cuatro cifras nuevas del examen principal el semiancho mediano fue 0,565 s. Las cuatro quedaron dentro. Son muy pocas y fueron seleccionadas por confianza. No hay garantía individual ni evidencia suficiente para certificar un 90 % de cobertura.

Los ensayos adicionales de deriva de referencia, cambio local de luz, reflejo transitorio y color congelado se aplican a características de las secuencias CRF18, no a fotogramas sintetizados de nuevo. Se limitan a 4 y 8 s. La comprobación del prefijo usa las 72 parejas de las 24 manos de pausa. La diferencia máxima en las salidas hasta 1,2 s al sustituir la cola fue cero. La señal programada compartida duró de 1,23 a 3,60 s. No se extrapola este resultado al comportamiento biológico de un paciente.

## Reproducción

Desde la carpeta de esta ronda, en el repositorio o en el paquete descomprimido, las tablas solo requieren Python 3.12 y NumPy. Se usan rutas relativas de macOS o Linux.

```bash
python3 -B evaluar556.py
python3 -B balance556.py
python3 -B comparar556.py
python3 -B contraste556.py
python3 -B panel556.py
```

Para verificar los pesos, los sellos y el cálculo desde las señales sintéticas de una mano se necesitan también PyTorch, OpenCV y las dependencias de los lectores anteriores. El segundo comando permite analizar una toma vertical de laboratorio a unos 30 fps que comience durante la presión.

```bash
export PYTHONPATH="../Ciclos546:../Huella545:../Ciclos540:../Ciclos528:../Ciclos534"
python3 -B verificacion556.py
python3 -B lectura556.py /ruta/a/toma.mov
```

La salida separa las propuestas de 544, 556 y 556R, la identificación del lugar, los niveles zonales y la estabilidad. Usa una primera lectura a 2 s o el final de un clip más corto a partir de 1,7 s. El contraste de sensibilidad de 556R se verificó a 2 s. Su uso en otras duraciones es exploratorio. El seguimiento posterior llega hasta 8 s y no reemplaza la medición temprana. El comando `lector556.py` reproduce la política original por ventana.

El repositorio completo y los bancos locales son necesarios para reconstruir desde píxeles y volver a entrenar. El ZIP conserva los pesos, los canales de ejemplo, los resultados por archivo y la reproducción de las tablas. No contiene los bancos de videos, credenciales ni material personal. Los comandos con el simulador completo se describen en [Ejecución](Ejecucion556.md).
