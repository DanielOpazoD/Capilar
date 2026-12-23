# 404 · Reloj especializado y prueba factorial

El tensor tiene 38 ventanas de 0,50 a 9,75 s y 124 entradas por ventana. De las 96 de 400 se conservan las 13 zonas sin reconstruir. Se agregan 12 señales regionales de 403 y 16 señales de reconstrucción de 402. El lector procesa un único video. El entrenamiento recibe etiquetas por separado, incluida la trayectoria simulada del déficit de color y la relación de parejas. Se excluyen las repeticiones exactas de MP4, los seguimientos inválidos y los casos sin trayectoria de referencia.

| Índices | Reconstrucción 402 | Especialista 404 |
|---|---|---|
| 0–3 | Desactivada | Desactivado |
| 4–7 | Activada | Desactivado |
| 8–11 | Desactivada | Activado |
| 12–15 | Activada | Activado |

Cuatro semillas 40201–40204 se repiten en las cuatro combinaciones. Todos los brazos incorporan dos distribuciones temporales supervisadas por cinética, un clasificador separado de cuatro estados, estimación del déficit por ventana y verificación de cruce por instante. El nuevo experto lee cuatro segmentos consecutivos de un segundo entre 6 y 9,75 s después de las convoluciones temporales. Sus diez salidas distinguen antes de 7 s, siete centros de 7 a 8,5 s, después de 8,5 s y ausencia de cruce. Es una aproximación discreta. La clase centrada en 8 s incluye ejemplos a ambos lados. La decisión de categoría usa además las probabilidades continuas de tiempo y de estado.

En el lote de 160 hay 40 llegadas emparejadas con 40 detenciones y 80 perfiles muestreados al azar. En los brazos especializados se reservan 20 de las 40 parejas a la banda de interés. La pérdida incorpora la diferencia de puntuaciones dentro de esas parejas. La selección de época se basa en la pérdida general común de verificación. Los pesos se ajustan con AdamW y un ciclo de aprendizaje. El límite es de 3.200 pasos y 170 s por red, comprobado cada 100 pasos.

Se destinan 6.944 perfiles de 876 manos a optimización, 660 de 76 manos a verificación y 420 de 70 manos a calibración. Se ajustan temperaturas para clase, densidad de tiempo, estado y especialista, sin elegirlas por resultados en 406. Los 960 videos de 400 no intervienen en esas etapas. El lector histórico 400 sí empleó información de desarrollo anterior. Las comparaciones de generalización se reservan a manos nuevas.

Se usan dos trabajos de Google Cloud Run con dos tareas cada uno, una NVIDIA L4 por tarea. Solo se envían matrices simuladas de entrenamiento y verificación, el modelo y el ejecutor. Cada tarea recorre un índice por combinación. Las tarjetas de pesos y [Nube.json](Nube.json) registran pasos efectivos, consumo estimado y verificación de la reversión de recursos. La estimación se basa en la tarifa de trabajo usada por la serie, sin conciliación con factura. La configuración de la cuenta y las credenciales quedan fuera del paquete.
