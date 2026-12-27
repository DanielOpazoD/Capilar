# Capilar 60 · Procesamiento en paralelo

**El Mac resuelve las pruebas cortas en menos de un segundo.** Para trabajar a escala, conviene dar a cada tarea muchas manos completas o un entrenamiento entero. Si una mano se repite con otro T90, mantener todas sus tomas en el mismo grupo evita mezclar entrenamiento y prueba.

[Resultados del piloto de GPU](Comparacion.md) · [Panel sin conexión](Comparacion.html) · [Revisión de los errores](Revision.md) · [Diseño previo](Plan.md) · [Ensayo de 480 MP4](Cruzado.json) · [Prueba local de capas](Mac.json)

## Qué se ha medido

**Banco de video.** En el Mac, 12 procesos generaron y leyeron 480 MP4 distintos en 104 s. Se cambiaron el tiempo y la forma del relleno dentro de cada mano. El inicio, la presión, los reflejos, la cámara y el ruido quedaron fijos dentro de cada serie. Se probó una curva exponencial y otra que combina una fase rápida y una más lenta, con pesos de 65 % y 35 %. El simulador ajusta la curva de cada caso antes de renderizar para que el cambio óptico medio llegue al 90 % en el instante programado.

| Condición | Cruces | Válidas 59 → 60 | Aciertos 59 → 60 | Error medio 59 → 60 |
|---|---:|---:|---:|---:|
| Curva simple | 216 | 46 → 46 | 34 → 34 | 0,355 → 0,321 s |
| Dos velocidades | 216 | 27 → 28 | 16 → 16 | 0,618 → 0,641 s |
| Total | 432 | 73 → 74 | 50 → 50 | 0,452 → 0,442 s |

Los dos lectores tuvieron la misma emisión prematura. En 48 controles sin cruce no hubo emisiones. Ningún video de 9 s recibió una cifra válida. Aquí se contrastaron los lectores directamente, sin reconstruir los prefijos físicos del examen principal. El ensayo se informa por separado.

**Prueba de la red temporal.** Se portaron las operaciones de la red de PyTorch a NumPy. Cada una de las cinco tareas usa el modelo que excluyó de su entrenamiento las manos que puntúa. Son 12.587 visitas simuladas históricas de desarrollo y diez condiciones, en total 125.870 inferencias por ejecución. El grupo de 3.636 lecturas que se puntúa para tiempo es fijo. Esta prueba interna no evalúa cobertura ni falsos del lector completo.

| Prueba de desarrollo | Aciertos internos | Error absoluto medio |
|---|---:|---:|
| Red completa | 2.542 | 0,454 s |
| Malla anterior | 2.541 | 0,454 s |
| Sin rama de contexto | 2.153 | 0,551 s |
| Sin rama temporal | 2.467 | 0,478 s |
| Con los canales ópticos invertidos en el tiempo | 2.564 | 0,451 s |
| Sin tiempos explícitos en la entrada temporal | 2.573 | 0,452 s |

El contexto contiene estimaciones previas que ya resumen la evolución. La prueba invertida conserva los tiempos, ese contexto y el signo de las derivadas almacenadas. El resultado plantea una duda sobre cuánta información secuencial aporta la nueva rama. No demuestra que se pueda prescindir del orden de las imágenes en el video. La red y los criterios siguen congelados.

| Prueba en Apple M5 Max | Mediana de tres rondas |
|---|---:|
| Cinco tareas una tras otra | 1,660 s |
| Cinco procesos simultáneos | 0,379 s |
| Aceleración local | 4,38× |

El cronómetro incluye creación de procesos, lectura de matrices y cálculo. Excluye preparar esas matrices, el análisis de MP4 y el entrenamiento. Las predicciones de referencia y las de malla común coinciden con las de PyTorch dentro de 0,000002 en probabilidad. Igualdad de recuentos verificada entre ejecuciones locales. El piloto posterior compara otra ejecución del Mac con Cloud Shell y Cloud Run. Ver [tiempos, controles y réplicas](Comparacion.md).

## Piloto de infraestructura

La primera ejecución de [Cloud Run Jobs](https://docs.cloud.google.com/run/docs/create-jobs) usó cinco tareas en Iowa, una CPU, 1 GiB y hasta 180 s por tarea, sin reintentos. Cada tarea procesa un pliegue y publica solo su resumen en el registro del proyecto. La entrada privada preparada contiene aproximadamente 120 MB de matrices numéricas sintéticas, pesos y dos archivos de ejecución. La cuenta de ejecución de CPU no recibió roles de proyecto. El entrenamiento usó permisos temporales sobre los archivos del piloto. No se exportan videos, datos personales, historiales de Google ni el repositorio completo.

A tarifas de lista en USD y suponiendo que se usan los tiempos completos, cinco tareas de 180 s cuestan aproximadamente 0,018 en [CPU y memoria de Cloud Run](https://cloud.google.com/run/pricing). Diez minutos en [Cloud Build](https://cloud.google.com/build/pricing) a 0,006 por minuto suman 0,060. La estimación excluye arranque fuera del cálculo, red, almacenamiento, registros, impuestos y conversión. No descuenta cuotas gratuitas o promociones. Las [alertas de presupuesto](https://docs.cloud.google.com/billing/docs/how-to/budgets) no garantizan el corte del gasto. El beneficio de Ultra se revisa en [Google Developer Program](https://me.developers.google.com/benefits) y en [Facturación](https://console.cloud.google.com/billing/credits).

El lanzador para proyectos nuevos, piloto.py, usa una configuración de gcloud llamada capilar. Requiere autorización para crear y vincular un proyecto nuevo a una cuenta de facturación. Separa la identidad que construye el contenedor de la que lo ejecuta. Limita las operaciones a los recursos creados para el piloto, con intento de retirada incluso si falla un paso. El plan incluye borrar el trabajo, registro de contenedores, depósito e identidades temporales y desvincular la facturación. El proyecto sin vinculación y sus registros pueden permanecer. Si el proceso se interrumpe, revisar el registro local de recursos antes de iniciar otro. El piloto real usó un proyecto autorizado ya vinculado y recursos con nombres exclusivos. No se ejecutó en él este lanzador de proyectos nuevos. No se desvincula la facturación de un proyecto existente.

## Cómo decidir qué escalar

1. **En el Mac** mantendría los cálculos sobre curvas ya extraídas, los controles unitarios y los primeros experimentos de selección. Con estas matrices el arranque remoto probablemente dominaría el coste en tiempo.
2. **En trabajos por lotes** dividiría el generador por manos y familias de cámara. Cada tarea puede renderizar en almacenamiento temporal, evaluar varias versiones en el mismo archivo y devolver métricas y resúmenes verificables. Eliminar los MP4 temporales después de puntuar. La versión actual del trabajador remoto prueba las capas. El generador completo de video se ensayó en el Mac.
3. **Al entrenar** agruparía por manos, separando semillas, arquitectura y pliegue. Primero medir CPU. Para un modelo espacial mayor compararía una GPU solo si el perfil muestra que el cálculo de tensores domina la codificación de video. Medir el tiempo completo desde el envío hasta recibir todos los resultados, el coste por mil escenarios y la diferencia de aciertos, cobertura y falsos sobre los mismos ejemplos. Mantener una réplica nueva sin usar para elegir.

## Entrenamiento y contraste de los relojes

La [primera prueba](ProtocoloGPU.md) entrenó 960 redes. El [segundo piloto](ReplicaGPU.md) investigó los fallos y modificó la distribución de tiempos. Los experimentos se ejecutaron sin modificar el lector 60. La CPU local generó los MP4 y extrajo las señales. Los dispositivos gráficos entrenaron sobre señales numéricas.

Para ver el informe basta con abrir Comparacion.html. En el Mac de desarrollo se pueden repetir los contrastes abriendo Probar-GPU.command. En el paquete portátil, con Python 3.12, NumPy 2.5.5 y PyTorch 2.15, se pueden verificar los cinco pliegues y recalcular el contraste sobre las visitas grabadas. La reproducción compara las visitas ya analizadas. Para renderizar los videos se necesita el simulador del proyecto completo. Las pruebas no envían archivos ni requieren credenciales.

```sh
python3 -B rendimiento.py
python3 -B verificar_gpu.py -v
python3 -B comprobar_replica.py -v
python3 -B contraste_gpu.py
python3 -B evaluar_replica.py
```

Para medir el entrenamiento en un Mac con Metal, ejecutar primero `python3 -B acelerador.py` y después `python3 -B lote_gpu.py`. Los resultados se escriben en las carpetas metal y lote-metal. Los originales están en carpetas separadas dentro del paquete. Los datos del banco son sintéticos. No cambiar el orden de los pliegues para elegir pesos con el conjunto de prueba.

## Prueba rápida sin conexión

En la entrega portátil Capilar-60-capas.zip, extrae la carpeta Nube60 completa y abre Probar-capas.command en el Mac. El ensayo requiere Python y NumPy. Con otro sistema operativo, ejecutar python3 comparar.py desde esa carpeta. El programa repite tres rondas por modalidad y compara sus resultados con el registro original. El archivo portátil contiene las matrices simuladas para la prueba local. El código de envío a Cloud permanece solo en el proyecto.

## Reproducción desde el proyecto local

La ejecución requiere los bancos simulados históricos del proyecto, los pesos locales y el entorno de Capilar. Las dos primeras órdenes se ejecutan desde Research/Nube60.

```sh
cd ../Trayectorias60
. ./entorno.sh
cd ../Nube60
NCPU=12 "$PYTHON" cruce.py
"$PYTHON" preparar.py
"$PYTHON" comparar.py
"$PYTHON" verificar.py -v
"$PYTHON" piloto.py
```

Sin opciones, piloto.py se limita a verificar las entradas y estimar el consumo. La preparación, pruebas y revisión de los archivos son locales. La ejecución real usa una opción independiente y requiere una decisión sobre facturación. No se usó la reserva 2.1.5. Todos los datos son de simulación y carecen de validación clínica.
