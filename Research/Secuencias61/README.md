# Capilar 61 · Recuperaciones lentas en secuencias de imágenes

17 de diciembre de 2026 · Laboratorio de investigación. **La referencia sigue siendo Capilar 60**. La rama 61 solo muestra hipótesis adicionales al estudiar los rechazos. No se cambió la app de iPhone ni la de macOS. Sin validación clínica.

## Qué encontramos

Los mismos 3.408 MP4 se evaluaron con las dos versiones. En 1.420 cruces de 6 a 9,51 s, el candidato añadió 16 cifras, 12 de ellas con error menor de 0,50 s. La mejora de cobertura fue de 1,13 puntos porcentuales. La diferencia en error medio fue pequeña. Los errores más grandes empeoraron.

| Medida en rellenos lentos | Capilar 60 | Candidato 61 |
|---|---:|---:|
| Cifras válidas | 104 de 1.420 | 120 de 1.420 |
| Cobertura | 7,32 % | 8,45 % |
| Aciertos con error absoluto < 0,50 s | 73 | 85 |
| Aciertos entre cifras válidas | 70,19 % | 70,83 % |
| Aciertos entre todos los cruces lentos | 5,14 % | 5,99 % |
| Error absoluto medio de las cifras válidas | 0,434 s | 0,432 s |
| Percentil 90 del error absoluto | 0,913 s | 1,067 s |

**En el conjunto completo** hubo 2.272 cruces y 1.136 controles. La cobertura pasó de 338 a 355 cifras válidas, un cambio del 14,88 % al 15,63 %. Los aciertos pasaron de 246 a 259. Los dos lectores emitieron las mismas cuatro cifras falsas, todas ante recuperaciones parciales. Cero anticipaciones y cero falsos nuevos, comprobado video por video. No se demostró que el riesgo poblacional sea cero.

| Banco nuevo | Videos | Cruces lentos | Aciertos lentos 60 → 61 | Cifras adicionales de cualquier duración | Aciertos adicionales | Falsos 60 → 61 |
|---|---:|---:|---:|---:|---:|---:|
| Examen | 1.440 | 600 | 37 → 42 | 7 | 6 | 3 → 3 |
| Estrés | 768 | 320 | 0 → 0 | 1 | 0 | 1 → 1 |
| Réplica | 1.200 | 500 | 36 → 43 | 9 | 7 | 0 → 0 |

El incremento de aciertos por cada cien cruces lentos fue de 0,85 puntos, con intervalo del 95 % de 0,42 a 1,41 al remuestrear manos completas 10.000 veces. Es un intervalo descriptivo del simulador. El promedio agrupado no representa la frecuencia de casos de una población clínica. Los videos de una mano comparten escena. La comparación entre cifras válidas también cambia de composición al incluir lecturas nuevas.

## Dónde falla

- **Estrés.** El único rescate estimó 6,30 s para un T90 de 7,45 s. La retirada se detectó 0,033 s tarde. Con la misma escena y sin el brillo programado, la red estimó internamente 7,20 s y se abstuvo. Al retirar el brillo y reducir la compresión, 60 ya resolvía el caso en 7,53 s. Es un experimento dentro de una escena.
- **Cuatro errores nuevos.** Todos subestimaron el T90. Los cuatro cruces ya habían ocurrido al emitir la cifra. Un error temporal y una falsa detección se contabilizan por separado. Las nuevas cifras se emitieron tras observar aproximadamente 9,8 s. Una lectura de 6,30 s no implica que se hubiera podido comunicar a los 6,30 s.
- **Reflejos.** En los 870 lentos con brillo solo hubo 14 cifras y 7 aciertos frente a 12 y 6. En los 550 sin brillo, 106 cifras y 78 aciertos frente a 92 y 67. En los 670 con guante, los aciertos pasaron de 28 a 34. El guante y el brillo son variables que pueden coexistir.
- **Dinámica.** Las 17 lecturas nuevas correspondieron a curvas simples. No se añadieron lecturas de recuperaciones dobles o con pausa. De 7 a menos de 8 s la fracción de aciertos entre cifras bajó de 65,22 % a 62,96 %.
- **Confianza.** Los cuatro modelos temporales pueden equivocarse de forma parecida. En la prueba de estrés su dispersión fue de 0,20 s aunque el error fue 1,15 s. La dispersión sirve como diagnóstico de desacuerdo. No se ofrece como intervalo de confianza individual.

Por estas razones, el candidato incumplió la regla de mejora por banco del plan. Se mantienen separados los resultados de investigación y el lector de referencia. La siguiente comparación debería investigar el movimiento y la iluminación de forma conjunta con curvas dobles y pausas. Harían falta manos independientes y videos reales con referencia externa antes de afirmar utilidad clínica.

## Cómo abrir la entrega local

Abre **Informe.html** sin conexión. Los filtros cambian la tabla. Se pueden recorrer todas las cifras adicionales, incluidas las cuatro fuera de tolerancia, y consultar las 3.408 filas de **Decisiones.csv**. Las imágenes son recortes de MP4 simulados. Se incluyen cinco videos de ejemplo seleccionados para estudiar aciertos y fallos.

**Laboratorio-61.command** ejecuta el lector de investigación en el Mac. Elige un video autorizado o pásalo como argumento. No envía imágenes a la nube. La salida experimental se muestra por separado y no sustituye el resultado de Capilar 60. Si una toma no da cifra, no puede inferirse que el T90 exceda los 10 s. Para probar el archivo descargable se necesita extraer el ZIP completo y tener FFmpeg, ffprobe y Python 3.12 con las bibliotecas de requisitos.txt. Desde la carpeta extraída, con uv disponible, se puede preparar y comprobar el lector con estos comandos.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r outputs/Capilar-61/requisitos.txt
zsh outputs/Capilar-61/Laboratorio-61.command outputs/Capilar-61/examen-acierto.mp4
```

Para grabar, deja 1 a 2 s con el pulpejo visible antes de presionar. Realiza la presión del protocolo. Mantén el dedo y la cámara quietos al menos 10 s después de soltar, o 15 s si el color no volvió a los 5 s. Se admiten videos completos de hasta 40 s. El modelo nuevo observa hasta 10 s tras la retirada detectada.

## Qué se midió

Se conserva el T90 del pulpejo desde el primer movimiento de retirada del dedo del operador. En el simulador, el tiempo verdadero corresponde a recuperar el 90 % del cambio óptico integrado de 13 zonas. No es una medición directa del flujo sanguíneo. La decisión base se conserva. Solo sobre ciertos rechazos, una segunda lectura estima el centro de la ventana de un segundo que concentra más masa de cruce. Distingue la clase sin cruce. Es válida si se emite una vez ocurrido el cruce. Un falso positivo es una cifra emitida antes de que ocurra o en ausencia de cruce. Una abstención en un caso con cruce reduce la cobertura.

El lector localiza el blanco a partir de imágenes, alinea los contornos y extrae 64 instantes entre 0,35 y 9,80 s desde la retirada estimada. Usa 16 × 12 píxeles en el pulpejo y 8 × 12 en la falange. Analiza cambios de color y referencias de iluminación con convoluciones espaciales y temporales. El color de reposo comprueba la referencia y no define el 90 %. Quedaron 487 de 3.408 videos sin blanco localizado. Siguen incluidos en los denominadores. Una imagen registrada no demuestra por sí misma que se haya seguido cada punto material del tejido.

Se generaron 8.848 MP4 de 1.004 manos sintéticas distintas por semilla. Para aprender se usaron 3.840 clips de 320 manos, con extracción posible en 3.289. Se ajustó el criterio en 960 clips de otras 80 manos y 640 controles adicionales de 320 manos. Examen, estrés y réplica sumaron otras 284 manos. La reserva 2.1.5 quedó intacta. No se usaron videos de personas ni datos asistenciales. Las manos comparten el código de simulación y la diversidad del mundo real sigue sin medirse.

La elección y el umbral 0,55 figuran en Politica.json. El valor es una puntuación interna, sin interpretación porcentual. La puntuación combina masa temporal, evidencia de cruce y concordancia. El peor control admisible de la familia temporal en desarrollo alcanzó 0,529. Se añadió un margen de al menos 0,015 y se redondeó hacia arriba. El chequeo de referencia incluye una discrepancia logarítmica máxima de 0,06 en la falange. En los 17 casos nuevos, al congelar el pulpejo, desordenar los cuadros o cambiar la referencia por otra mano, el sistema se abstuvo en las 51 intervenciones. No se modificó la regla durante la evaluación.

## Entrenamiento y coste

En cuatro ejecuciones con tres NVIDIA RTX PRO 6000 Blackwell simultáneas en Google Cloud Run se entrenaron 24 modelos. Los 18 de la comparación final incluyeron tres arquitecturas y variaciones de preentrenamiento, aumento y aprendizaje por pares. La regla elegida usa cuatro redes temporales. Se enviaron solo paquetes numéricos de entrenamiento sintéticos, índices auxiliares y código. El ajuste del criterio, la evaluación y el registro de resultados se hicieron en el Mac.

| Trabajo | Secuencias procesadas | Espera del cliente |
|---|---:|---:|
| Simulación tensorial | 2.359.296 | 205,8 s |
| Contraste por pares sobre fondos de videos nulos | 6.291.456 | 216,8 s |
| Ajuste de doce redes de imágenes | 3.993.600 | 139,8 s |
| Ajuste pareado y mixto | 3.050.496 | 190,6 s |

Los 15.694.848 ejemplos procesados incluyen repeticiones, aumentos y películas generadas durante el entrenamiento. Son 1.004.470.272 presentaciones de cuadros de dos recortes pequeños, no mil millones de imágenes independientes ni videos reales.

En los pasos 9 a 40 de la primera arquitectura con lotes de 128, el Mac alcanzó 1.521 secuencias/s y una RTX alcanzó 19.529 secuencias/s. Esa razón de 12,84 se refiere al bucle con calentamiento previo. La máquina local procesaba otras tareas. CUDA usó precisión mixta y el Mac precisión estándar. Se trata de una comparación operativa puntual. Preparar la imagen de nube requirió además unos 442 s. Los trabajos temporales, el contenedor, el almacenamiento y las dos cuentas de servicio se retiraron. Se verificaron los 32 servicios previos y los permisos de las cuentas de servicio.

Estimación orientativa de US$2,04 con las tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing). Incluye tres tareas por el tiempo completo de espera del cliente a US$0,00088522/s cada una y compilación a US$0,006/min. No es una factura. Quedan fuera almacenamiento, red, registros, impuestos, cambio a CLP, descuentos y créditos aplicados.

En 1.217 cruces lentos con anclaje, al forzar una respuesta, el conjunto preentrenado en el simulador tensorial acertó 529 veces frente a 484 desde cero. El aumento fuerte redujo el error medio de 1,116 a 1,037 s pero los aciertos bajaron de 507 a 496. Cada grupo usa distintas inicializaciones. Es un análisis exploratorio de componentes que no determina el rendimiento de la política de abstención.

Fable 5.2 en esfuerzo máximo y Gemini Neon en XHigh aportaron dos revisiones de diseño. Se adoptaron los pares contrafactuales, la masa explícita sin cruce, la separación por mano y la auditoría de las referencias. Se descartó como umbral absoluto una proyección espacial simplificada sugerida durante la revisión. El residuo tardío se correlacionaba con la textura de reposo y se solapaba con los controles. Los revisores no validaron los resultados clínicamente.

## Reproducibilidad

El paquete contiene los pesos de inferencia, el código y los registros agregados. Se omiten las cachés de películas, credenciales, identificadores de nube y scripts privados de administración. El repositorio por sí solo no contiene los pesos locales. Para auditar en el entorno de desarrollo, desde Research/Secuencias61, activa entorno.sh. Los scripts banco61.py y extraer61.py reciben las particiones entrena, ajuste, examen, estres y replica. seguridad61.py genera el banco de controles suplementario. La selección está cerrada con candado.sha256. Con los bancos y predicciones en build/r61, pruebas61.py verifica independencia, tiempos, controles, recorte al instante de decisión, reproducibilidad en CPU y conservación de 60. balance61.py y panel61.py reconstruyen las salidas. El entrenamiento desde cero necesita un entorno preparado para CUDA y almacenamiento privado. Abrir el lector no crea recursos de pago.
