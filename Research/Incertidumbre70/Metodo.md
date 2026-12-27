# Capilar 70 · Qué se midió y cómo repetirlo

Experimento sintético de ingeniería. Reconstruye el cambio de color de un pulpejo simulado. No mide concentración de hemoglobina, flujo sanguíneo ni riesgo clínico. No proporciona tiempos validados en pacientes.

## Un reloj y dos magnitudes ópticas

- El reloj estima el primer cruce global del 90 % desde el inicio del movimiento de retirada. El candidato decide al cerrar 9,90 s desde la retirada **detectada**. Si la detecta con retraso, el plazo físico también se desplaza. Se puntúa como falsa toda emisión antes del cruce verdadero, aunque la cifra parezca razonable.
- El **déficit** es la fracción que queda por recuperar sobre la huella de compresión ponderada del generador. El T90 se define cuando esa fracción alcanza 0,10. Una detención al 89,5 % deja 0,105. Un control nulo tiene déficit cero durante todo el episodio y nunca cruza desde arriba. Por eso una cola de color normal no demuestra recuperación.
- El **verde residual** es la diferencia de verde difuso entre el tejido simulado y su referencia previa, a luz fija, en la escala sintética 0–255. Se promedian trece regiones con el mismo peso. El profesor evalúa el atlas del material de cada región, sin el brillo fijo, con atenuación del tejido y gamma común de 2,2. No es la imagen final de la cámara. El motor no recibe estos valores en inferencia.
- El déficit medio y el verde objetivo finales usan los centros de 9,25, 9,50 y 9,75 s relativos a la retirada detectada. Se redondean al cuadro más próximo del reloj del simulador. Las entradas visuales agregan los cuadros vecinos. El último fotograma nunca se adopta como reposo. El intervalo cronométrico describe el reloj de la red si hubo cruce. El T90 emitido combina el 65 % de ese reloj y el 35 % del de 69. La banda temporal de la red no es un intervalo validado del tiempo combinado.

## Separación de fuentes de error

Se conserva la extracción de 69 sobre el video comprimido. El lector delimita reposo, entrada, oclusión y retirada, sigue trece centros del pulpejo y obtiene ocho regiones de halo, quince de falange y cuatro referencias de escena. En 38 ventanas calcula color relativo al reposo, diferencia de densidad verde/rojo tras linealizar sRGB, contraste respecto de la falange, componente a* aproximada y velocidad local. La hipótesis de respuesta sRGB puede fallar. La corrección de exposición tampoco elimina por sí sola un reflejo aditivo.

El controlador de 68 aporta el color corregido y la dispersión de su estimación de déficit. Una de las redes de 70 prescinde de esa corrección. Las tres ven los testigos ópticos crudos. El codificador espacial comparte pesos entre regiones y separa las cinco centrales de las ocho periféricas. Los bloques temporales usan cinco escalas, con ventanas fijas dentro del segmento. Los tres últimos centros tienen más resolución temporal en el resumen. La curva reconstruida usa todo el segmento y no equivale a una predicción disponible en ese instante.

Cada red aprende orden entre hermanos, presencia de cruce, trayectoria local y global, amplitud, y cuantiles al 10, 50 y 90 % de color, déficit y tiempo. El error temporal solo se optimiza en cruces reales. Se usan 736 manos de entrenamiento y 112 de selección, seis películas por mano. El conjunto de ajuste histórico es distinto de la selección de pesos. Solo el paquete de entrenamiento y selección junto con los dos programas de red y aprendizaje se llevan a las GPU. Los modelos de las rondas anteriores y el seguimiento se ejecutan localmente.

## Bandas y decisión

Se promedian las medianas de las tres redes para color y déficit. En el reloj se toma la mediana de medianas. La escala por lado suma la distancia al cuantil exterior y la desviación entre modelos. Por cada mano de calibración se conserva el máximo del error estandarizado entre las películas legibles. El rango de calibración al 90 % es el entero superior de 0,90 × (n + 1). Se estima por separado la cota unilateral del déficit, necesaria para estudiar si queda menos de 10 %. Se evalúa la banda contra otra de radio fijo sobre el mismo centro. El indicador de acierto por mano exige contener todas sus películas legibles. Se informa por separado la pérdida de seguimiento.

La regla estima además cotas en un estrato con señal inicial clara, dos relojes lentos concordantes y evidencia de cruce. Solo 20 manos de calibración entraron en ese estrato. Es una cantidad pequeña. Las bandas generales y las condicionales pueden ser distintas. La selección del estrato, las revisiones posteriores a fallos y el cambio de óptica impiden interpretar el 90 % nominal como garantía en cada video. La referencia 67 y la variante 69B tienen prioridad. Ninguna lectura previa puede ser cambiada por el programa de esta ronda.

Las fichas [70B](RevisionB.md) y [70C](RevisionC.md) documentan los fallos de desarrollo y las revisiones. Los tres grupos finales de control son los gemelos y demás negativos de los exámenes, los controles difíciles y el barrido de seis topes. Las regresiones de 68 y 69 se informan aparte. Son datos del mismo entorno de simulación y las condiciones de cámara pueden solaparse. Las semillas diferentes no prueban diversidad de personas ni independencia clínica.

## Reproducción local

Desde esta carpeta y con las dependencias de las rondas 61–69 disponibles, usar el entorno de investigación de Capilar. Se necesitan los bancos locales de 68 y 69 para reproducir el entrenamiento conjunto y las regresiones. Los MP4 y las credenciales de nube no se incluyen en Git. Los modelos, huellas, informe y tablas sí se conservan. Los pasos de reconstrucción de datos son costosos y deben realizarse en una copia de trabajo con espacio suficiente.

```sh
. ./entorno.sh
python -Bu banco70.py piloto entrena verifica calibra examen replica borde escalera
python -Bu extraer70.py piloto entrena verifica calibra examen replica borde escalera
python -Bu paquete70.py
python -Bu seguridad70.py
python -Bu seguridad70.py --leer
python -Bu referencia70.py examen replica borde escalera
python -Bu lotes70.py --verdad 69-ajuste verifica calibra examen replica borde escalera
python -Bu lotes70.py 69-ajuste verifica 69-verifica piloto calibra 69-limites
python -Bu lotes70.py --pruebas
python -Bu evaluar70.py
python -Bu margen70.py
python -Bu pruebas70.py
python -Bu auditar70.py
python -Bu informe70.py
```

Los pesos distribuidos evitan iniciar otro trabajo de pago. Para repetir el aprendizaje sin credenciales se puede invocar `entrenar70.prepare("cuda", ruta_del_paquete)` y `train(i, datos, "cuda")` con índices 0, 1 y 2 en un equipo CUDA. La ejecución original se identifica en Entrenamiento.json. El entrenamiento en GPU no garantiza reproducibilidad bit a bit. La política distribuida verifica sus archivos e impide recalibrar encima del cierre. Cada nuevo entrenamiento requiere su propia evaluación independiente.

`Lector70.observar(t, x)` recibe tiempos estrictamente crecientes y cuadros BGR de 48 × 80. El campo `intervals` contiene las bandas generales de las tres magnitudes y `conditional` las usadas para estudiar el grupo de mejor señal. `candidato` es experimental. La vía de servicio `medir` devuelve siempre el resultado anterior. La aplicación Swift permanece sin cambios.
