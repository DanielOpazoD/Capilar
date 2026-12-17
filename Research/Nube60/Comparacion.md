# Capilar 60 · ¿Cuándo gana la GPU de Google?

**17 de diciembre de 2026** · Piloto técnico con video simulado

[Panel de resultados](Comparacion.html) · [Datos agregados](Comparacion.json) · [Diseño inicial](ProtocoloGPU.md) · [Réplica](ReplicaGPU.md)

Usaría el Mac para probar una idea y la RTX PRO 6000 para agrupar muchas variantes en el mismo trabajo. El lote doble tardó **182,9 s en Google y 287,4 s en el Mac**, incluidas las esperas y la descarga. Esa ventaja exige que los datos y el entorno ya estén disponibles. La preparación completa de un entorno nuevo para una sola prueba favorecería al Mac.

**El lector de Capilar 60 se conserva.** Las dos correcciones redujeron el error absoluto medio en sus respectivas pruebas. Ambas perdieron aciertos con el objetivo principal de error absoluto inferior a 0,50 s. Todavía falta aumentar la cobertura en los rellenos de 6 a 9 s.

## 1. Velocidad

| Trabajo | Apple M5 Max | NVIDIA RTX PRO 6000 Blackwell | Lectura |
|---|---:|---:|---|
| Entrenar 960 redes | 126,1 s | 26,0 s | Google entrenó 4,85 veces más rápido |
| Entregar la primera ronda de 960 | 131,1 s | 353,5 s | La primera importación consumió 193,1 s |
| Entregar 960 reutilizando la imagen | 131,1 s¹ | 147,9 s | La espera aún pesa más que el ahorro |
| Entrenar 1.920 redes agrupadas | 277,5 s | 52,8 s | 5,26 veces más rápido en Google |
| Entregar el lote de 1.920 | 287,4 s | 182,9 s | Google ahorró 104,5 s, un 36,3 % |

¹ Se reutiliza la medición original del Mac. Son observaciones individuales con disponibilidad variable de infraestructura. El punto en que conviene cambiar de equipo puede moverse.

**Qué incluye el tiempo.** Entrenar suma las épocas con sincronización de la GPU. Entregar mide desde la orden inicial hasta los archivos locales. En Google incluye la cola, la activación, el programa, la consulta de los archivos y la descarga. En el lote doble fueron 167,1 s de ejecución y espera del cliente, 4,1 s de comprobaciones y 11,7 s de descarga. El trabajo remoto también calculó y devolvió una regresión adicional. El ajuste equivalente se probó aparte en CPU local. Los MP4 se generaron en el Mac antes de iniciar sus cronómetros de GPU.

**Preparación inicial.** Se transfirieron 120 MB de matrices y pesos a Cloud Storage en 102,3 s. Las tres compilaciones en Google consumieron 700 s en conjunto aproximadamente. Las cifras de la tabla excluyen esa preparación previa de las imágenes de ejecución y la creación de los trabajos. Para devolver el proyecto a su estado inicial se eliminaron las imágenes. Un nuevo piloto tendría que prepararlas de nuevo. El ahorro del lote doble es aplicable cuando se pueden hacer varias rondas seguidas.

**Misma carga.** PyTorch 2.15, precisión simple, 64 épocas y lotes de 512. Se cruzaron ocho representaciones, dos objetivos de entrenamiento, cuatro inicializaciones, tres anchos y cinco rotaciones por mano. Se entrenaron 64 redes simultáneamente. El lote doble usa dos órdenes de ejemplos. Se mantienen las asignaciones de mano, las visitas y las particiones. Las repeticiones son pruebas de cómputo. No multiplican el número de casos independientes. Al repetir la misma orden en Google los pesos tuvieron el mismo SHA-256.

**CPU.** Una ronda con 12.587 trayectorias simuladas de 2.276 manos y diez condiciones supone 125.870 inferencias. Se verificaron recuentos en las diez variantes y tolerancias numéricas de las métricas. El Mac necesitó 1,906 / 1,160 / 0,425 s con 1 / 2 / 5 procesos simultáneos. Cloud Shell necesitó 5,919 / 3,517 / 2,599 s, medianas de tres ensayos por combinación. En Cloud Run las cinco tareas procesaron sus porciones en 0,66–0,98 s por tarea y la orden completa tardó 67,8 s. Esta prueba solo mide la red sobre señales extraídas.

## 2. ¿Mejoró la estimación del tiempo?

El inicio es la primera retirada del operador y el objetivo es el T90 de la recuperación óptica del pulpejo hasta diez segundos. En los dos contrastes se mantiene la decisión de emitir o abstenerse de Capilar 60 y se usa exactamente la misma visita. El candidato puede cambiar los segundos cuando coincide la visita de decisión y el tiempo cabe dentro de la observación. Los falsos permanecen iguales por construcción. Esta prueba no evalúa un detector de nuevos cruces.

| Resultado | Primera prueba | Réplica con la nueva corrección |
|---|---:|---:|
| MP4 nuevos y manos | 1.600 / 80 | 1.920 / 96 |
| Recuperaciones con cruce programado | 1.440 | 1.728 |
| Medidas válidas de ambos lectores | 352 (24,4 %) | 421 (24,4 %) |
| Aciertos del lector 60 → candidato | 237 → 233 | 277 → 272 |
| Aciertos entre las medidas válidas | 67,3 % → 66,2 % | 65,8 % → 64,6 % |
| Error medio absoluto | 0,512 → 0,507 s | 0,507 → 0,490 s |
| Errores de al menos un segundo | 54 → 49 | 60 → 53 |
| Falsos positivos en controles | 3/160 → 3/160 | 3/192 → 3/192 |
| Emisiones anteriores al cruce | 0 → 0 | 0 → 0 |

**Cómo interpretar la caída de aciertos.** En la réplica se corrigieron siete mediciones que antes fallaban y se perdieron doce que antes cumplían el objetivo. En los seis falsos de ambas series se simuló un guante. Solo en uno se simuló un reflejo. La mediana del error pasó de 0,332 a 0,334 s mientras el percentil 95 bajó de 1,655 a 1,567 s. Reducir algunos errores grandes bastó para mejorar el promedio. Sobre todas las recuperaciones programadas, la proporción de cifras útiles fue 277/1.728 = 16,0 % con Capilar 60 y 272/1.728 = 15,7 % con la corrección.

**Incertidumbre.** Se remuestrearon manos completas 10.000 veces. En la réplica, el intervalo del 95 % para el cambio de aciertos entre mediciones válidas va de −3,38 a +1,01 puntos porcentuales. Para el cambio de error medio va de −0,025 a −0,007 s. En la primera prueba esos intervalos fueron −4,51 a +1,91 puntos y −0,020 a +0,010 s. Los intervalos describen la variabilidad entre manos de este simulador. En la réplica aportaron tiempos válidos 53 de las 96 manos.

## 3. Dónde se rompe la medición

| Subgrupo de la réplica | Medidas válidas | Aciertos 60 → corrección | Error medio 60 → corrección |
|---|---:|---:|---:|
| Tiempos enteros | 223/864 | 139 → 137 | 0,543 → 0,531 s |
| Tiempos intermedios y otro retardo espacial | 198/864 | 138 → 135 | 0,466 → 0,445 s |
| Una velocidad | 241/864 | 183 → 179 | 0,370 → 0,363 s |
| Dos velocidades | 180/864 | 94 → 93 | 0,691 → 0,661 s |
| T90 nominal de 6 a 9 s | 72/768 | 33 → 31 | Cobertura del 9,4 % |
| T90 nominal de 8 o 9 s | 4/384 | 0 → 0 | Muy pocas lecturas |

Los grupos se superponen. La condición de tiempo intermedio modifica también la propagación espacial. No permite atribuir el resultado exclusivamente al uso de tiempos fraccionarios. En ambas series, todos los falsos correspondieron a simulaciones con guante y recuperación detenida al 89 %. Son pocos casos para atribuir un efecto al guante. Un contraste útil es repetir la misma mano, cámara, presión y retirada alternando exclusivamente guante y mano descubierta. Conviene emparejar además un 89 % sostenido y un 90 % real.

**Separación de datos.** El primer candidato se eligió por mano en el banco histórico de desarrollo. El primer reloj histórico situó 2.574 de 3.636 tiempos dentro del umbral. La selección interna consiguió 2.585 con el orden original y 2.570 al cambiar el orden de los ejemplos en Google. Ese reloj histórico es un comparador interno. En los videos nuevos la referencia comparativa fue el lector completo de Capilar 60. Tras la primera prueba, sus 348 visitas válidas con trayectoria compatible se reutilizaron para desarrollar una segunda corrección por regresión de núcleos. Se evaluaron 5.880 combinaciones mediante validación cruzada por mano y se promediaron tres vistas seleccionadas. La segunda corrección se juzgó en otras 96 manos. La reserva 2.1.5 quedó intacta.

## 4. Créditos, privacidad y alcance

Se utilizó la cuenta ya vinculada al proyecto autorizado. Tras descargar los resultados se retiraron los trabajos, los dos depósitos creados, el registro de imágenes y las dos identidades del piloto. Se verificó que coincidieran los 32 servicios que ya estaban habilitados y los permisos de proyecto de las cuentas de servicio. Se mantuvo la vinculación original. No se publicaron servicios. Los archivos enviados contienen código de cálculo, matrices sintéticas y pesos. Se mantuvieron los videos y el resto del proyecto en el Mac. Los trabajos usaron cinco tareas de CPU de hasta 180 s, dos ejecuciones de una GPU de hasta 600 s y una de hasta 420 s, todas sin reintentos.

La estimación de lista para cómputo y compilaciones fue **USD 0,65**. Para hacerla prudente se contó toda la espera del cliente a la tarifa de recursos activos, redondeando las compilaciones al minuto superior. Se excluyen las cuotas gratuitas, créditos, conversiones, almacenamiento, red, registros e impuestos. Esta estimación no equivale a un cobro. Ver [precios de Cloud Run](https://cloud.google.com/run/pricing), [Cloud Build](https://cloud.google.com/build/pricing) y [demora de los informes](https://docs.cloud.google.com/billing/docs/how-to/reports).

El entrenamiento, los puntos de control y la comparación son exclusivamente de investigación. El rendimiento en video real y la validez clínica siguen sin establecerse.
