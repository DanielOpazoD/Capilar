# Qué observa el lector 142

[Objetivos fijados](Protocolo.md) · [Consulta a Gemini Neon](r138/Consulta.md) · [Respuesta](r138/Neon.md) · [Implementación del lector](lector142.py)

El objetivo es el tiempo desde la retirada estimada del dedo que comprime hasta el 90 % del cambio de color del pulpejo. El porcentaje se refiere a la amplitud óptica de la simulación. No expresa cantidad de sangre, flujo ni proporción de capilares. La referencia de reposo se estima a partir de imágenes previas a la compresión. Una luz cambiante puede sesgarla. La trayectoria ideal y el T90 de referencia se usan para evaluar. No se proporcionan al lector.

## 138 · Probar el supuesto de extrapolación

Se compararon cuatro maneras de anticipar el color un segundo después de la ventana centrada a 5,75 s. En el reto lento anterior, mantener la última estimación dio un error de 5,77 puntos. La exponencial a reposo dio 3,39, el ajuste de asíntota libre 4,83 y la red 134 dio 2,89. Los errores con signo de la red y la curva con final fijo tuvieron una correlación de 0,89 por video. Mezclar pronósticos correlacionados puede repetir el mismo error. La condición elegida por el simulador de terminar entre 90 y 100 % fue secundaria. Usarla como única prueba favorecería una selección que el lector no puede reproducir. [Resultados de desarrollo](r138/Desarrollo.json).

La extrapolación con final libre usa mínimos cuadrados en las últimas 12 ventanas como máximo y promedia nueve tasas de decaimiento ponderadas por el ajuste. Una curva que aún se aproxima al 89 % puede terminar allí. No le imponemos el reposo como destino en este comparador.

## 139 · Antes de fechar, exigir evidencia

El lector local segmenta la retirada y sigue los parches con el atlas anterior. Produce 38 ventanas de 0,25 s centradas entre 0,5 y 9,75 s. La última termina a los 9,875 s de la retirada estimada. El instante lógico de decisión es 9,9 s. Esto describe el contenido requerido del video. El tiempo de procesamiento se añade después. El registro de imágenes y la retirada son retrospectivos.

El programa separa las siguientes operaciones.

1. Extraer el color de reposo, las referencias del contorno y de la falange y trece zonas del pulpejo. Los 172 canales previos que podrían contener resultados históricos quedan anulados para la decisión.
2. Verificar que el déficit medio de las familias de campo completo sea de 10 % o menos en cada una de las tres ventanas finales. Exigir voto de cruce positivo durante esas ventanas, apoyo de ambos grupos parciales en las dos últimas, apoyo global a la persistencia y corroboración de los detectores ópticos de 128 y 134. Se interrumpe su ejecución después del codificador y se llama sólo al detector. Una recuperación seguida de una caída puede quedar sin cifra.
3. Exigir además superar el umbral histórico de la combinación elegida. Los dos modelos logísticos se ajustan en bancos anteriores al 119. Se prueban ocho combinaciones con votos de detección. Se toma el máximo de los controles históricos que superaron el paso anterior, más 0,08 desviaciones del puntaje en las series recientes. Esto es un margen empírico. No es una probabilidad clínica ni garantiza cero falsos al cambiar la población.
4. Si se confirma, revisar el mismo tejido y fechar retrospectivamente. Si no, devolver una razón de abstención. El experimento por lotes guarda la decisión óptica antes de ejecutar los comparadores. También calcula pronósticos sobre rechazos para la auditoría secundaria. El lector individual se detiene ante un rechazo.

Los bancos 96 a 137 son de desarrollo y se agrupan por mano. El ajuste de umbrales, la elección de la mezcla y la calibración usan resultados históricos. La verificación independiente de esta ronda se limita a las nuevas simulaciones del examen 143.

## 140 · Proyección híbrida

Se entrenaron cuatro familias de tres réplicas con 6.968 perfiles y 480 de verificación en las mismas particiones que el 134. Dos familias observan todo el pulpejo. Las otras usan subconjuntos complementarios de 7 y 6 zonas. Comparten referencias, arquitectura y ejemplos. No se supone que sean mediciones estadísticamente independientes.

La red combina diferencias respecto de las referencias luminosas, variación entre vecinos, velocidad local y convoluciones temporales causales. Se supervisan el déficit actual, estado de cruce, persistencia de tres ventanas, color y velocidad. Se comparan trayectorias hermanas con perturbaciones de iluminación. Una segunda salida estima la variación del déficit a 0,5, 1 y 2 s. Para el déficit actual d y el de un segundo antes p, la exponencial calcula d × exp(−k × plazo), donde k es log(p/d) acotado entre 0 y 4. Con historia insuficiente, reversión o déficit próximo a cero, conserva el nivel. Una capa aprende el peso del pronóstico neuronal en función del estado, la pendiente, la curvatura y ambos pronósticos. La extrapolación a reposo compite también con la de final libre. [Red y función de pérdida](r140/red140.py).

La etiqueta de persistencia indica cruce previo y tres muestras consecutivas ya en el 90 % o más. Es un objetivo supervisado de imagen. No se verifica con una medición directa del flujo.

## 141 · Cálculo retrospectivo

Sólo los pronósticos cuyos plazos ya vencieron aportan al reloj. Su discrepancia con el color estimado al llegar reduce su peso. Se integra la fracción temporal anterior al cruce estimada a partir del color y el voto de cruce. La fecha híbrida se combina con la propuesta del 130 y una corrección regularizada. La corrección total se limita a 0,65 s. Se comparan 12 ajustes, con predicciones fuera del grupo de cada mano en seis particiones. La función de selección pondera aciertos, errores grandes y error medio, con énfasis adicional en 6 a menos de 8 s. No hay un corte discreto por fecha estimada.

Las proyecciones para los dos últimos segundos tienen menos ventanas puntuables. Los horizontes se cuentan entre centros. Una predicción a un segundo corresponde a 0,875 s desde la última imagen de la ventana. La prueba de prefijos verifica la causalidad sobre perfiles ya registrados. No se ha verificado una cámara en directo.

## 142 · Cierre y comprobación

El [sello](r143/Sello.json) incluye programas, política y pesos nuevos. El ensayo se ejecuta una vez y las comparaciones secundarias no eligen una política sustituta. Se remuestrean manos completas, pues cada una aporta varias condiciones. El análisis de intercambio modifica descriptores de imagen y puede romper relaciones físicas. Sirve para estudiar la sensibilidad del modelo.

En la carpeta del paquete se pueden comprobar el dictamen, los resultados de relectura y las tablas con Python 3.12. Un dictamen negativo significa que no se superaron los objetivos científicos.

```sh
python3.12 -B verificar143.py
python3.12 -B pruebas143.py
python3.12 -B auditoria/pruebas.py
python3.12 -B nube/auditar.py
python3.12 -B comprobar_relectura.py
python3.12 -B tablas143.py
python3.12 -B contraste143.py
python3.12 -B informe143.py
```

El ZIP contiene los ejemplos del laboratorio y las redes nuevas. Para ejecutar inferencia local se requieren el repositorio completo, el entorno y los modelos anteriores del Mac. Desde Research/Ciclos138 se usa lo siguiente.

```sh
. ./entorno.sh
../../build/r63/verificar/.venv/bin/python -B lector142.py r143/143-0-0.mp4
```

El estudio no usa la reserva 2.1.5 ni modifica las aplicaciones. Las parejas de videos y las perturbaciones de iluminación provienen del mismo simulador en desarrollo y examen. Las métricas no acreditan eficacia con grabaciones reales.
