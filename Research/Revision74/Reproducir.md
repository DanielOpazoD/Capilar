# Cómo reproducir el laboratorio

Los archivos de resultados, los pesos y el código corresponden a una investigación con simulación. El visor HTML de la entrega se abre sin instalar paquetes. Los videos, texturas, cachés de las rondas anteriores y credenciales no forman parte del repositorio. Para repetir la cadena completa se necesitan los recursos locales del laboratorio. Las semillas nuevas no equivalen a nuevos sujetos reales ni a una nueva familia de cámaras.

## Verificar los dos cierres y cargar los modelos

Desde Research/Revision74, en el entorno de Python del laboratorio con NumPy, PyTorch, OpenCV y FFmpeg, se puede comprobar la integridad sin ejecutar servicios en la nube. Las huellas se validan contra los archivos locales. Git conserva la secuencia de los cierres.

```sh
. ./entorno.sh
python - <<'PY'
from politica_b74 import verify
from inferir74 import load
from entrenar74 import assign
verify()
assert sorted(i for a in range(3) for b in range(3) for i in assign(a,b))==list(range(33))
assert len(load())==33
PY
```

LectorB74.analizar procesa un solo MP4. Para una comparación exacta del resultado histórico se proporciona la misma decisión anterior mediante previo. Sin ese parámetro, el lector calcula su ruta desde 69. El servicio mantiene la respuesta de entrada y permanece desactivada la adopción de resultados experimentales. No hay cambios en las apps.

## Bancos sintéticos y equipos

Se usa el renderizador de 69 con deformación y proyección del pulpejo, los campos de recuperación de 72 y las secuencias de banco74.py. El programa de entrenamiento reutiliza las matrices de 73. Para regenerar las añadidas se usan los comandos siguientes. El último requiere el banco original con su huella correcta. Las cachés conservan los resultados ya extraídos, por lo que una reproducción desde cero se hace en un árbol de trabajo propio y limpio.

```sh
. ./entorno.sh
python banco74.py pintar entrena verifica
python datos74.py puntos
python datos74.py etiquetas
```

La entrada en la nube fue banco74.npz con matrices de observación, objetivos y máscaras. Los ejecutores recibieron entrenar74.py, red74.py y red73.py. La función assign establece tres grupos de tres trabajadores con índices de 0 a 2. En una imagen CUDA se usan GRUPO y CLOUD_RUN_TASK_INDEX, y PILOTO_PROYECTO y PILOTO_SALIDA para el almacenamiento privado. El cliente de almacenamiento de Google solo se importa al usar ese lanzador. El entrenamiento usa una sola GPU por tarea y ejecuta cinco redes sucesivas por RTX y tres por L4. Para una reproducción local de la evaluación se usan los pesos ya publicados. Reentrenar no garantiza pesos idénticos y requiere un cierre nuevo.

## Cadena de evaluación

Requiere los artefactos locales de 67 a 73. La carpeta build/r74 guarda datos intermedios. Los pasos de la primera regla y la segunda se indican en orden lógico. Durante la ejecución original se solapó la generación, sin abrir las decisiones de la confirmación antes de cerrar 74B. Evitar editar los scripts sellados o volver a guardar las políticas. En macOS, DEVICE74=cpu permite prescindir de Metal en la lectura por lotes. Se necesita espacio para las películas y su procesamiento.

```sh
set -e
. ./entorno.sh
for BANCO74 in ajuste mixto lento
do
    export BANCO74
    for etapa in pintar observar base lectores luces tablas
    do
        python cohorte74.py "$etapa"
    done
done
unset BANCO74
python negativos74.py
python historico74.py
python base74.py control ajuste inicial segunda examen repite repite2 mixto lento
python lecturas74.py control ajuste inicial segunda examen repite repite2 historico mixto lento
python evaluar74.py --final
python representacion74.py
python rango74.py
python gemelos74.py
python intervencion74.py
python luz_temprana74.py
for etapa in pintar observar base lectores luces tablas preparar inferir
do
    python confirma74.py "$etapa"
done
python controles_b74.py
python evaluar_b74.py --final
python repetir74.py --gemelos
python repetir74.py
python auditar74.py
python filtros74.py
python visor74.py
```

Las pruebas originales que motivaron 74B quedaron identificadas por sus huellas. Repetir la codificación o las inferencias en otra plataforma puede alterar esas huellas. Para preservar el cierre, comparar los resultados regenerados en una copia con la instantánea publicada antes de seguir con la segunda regla.

## Convenciones de los archivos

En Resultados.json y Comparacion.csv, 74 identifica la primera regla. En ResultadosB.json y ComparacionB.csv, 74 identifica la segunda y 74A conserva la primera. ComparacionB.csv usa segundos desde el inicio estimado para las duraciones. Las columnas at y reviewAt son marcas del video. Se conserva la primera emisión al auditar anticipos. El error se calcula frente a la duración simulada y solo en las cifras válidas. Una celda vacía no representa un tiempo cero.

El campo passed del primer informe se limita al protocolo original. La prueba de luz temprana añadida después está en LuzTemprana.json y detectó un falso nuevo, por lo que 74A no se acepta. El segundo informe integra este desafío y su repetición. Contraluz.json contiene las repeticiones de los errores añadidos y las 240 intervenciones de la confirmación. La comprobación de los controles anteriores se conserva por identidad.

Representacion.json mide discriminación y relojes internos forzados. Rango.json compara salidas sin filtros y con la misma malla. Intervencion.json e IntervencionB.json miden los efectos de cambiar la amplitud y el rebote. En esta última prueba se usa la misma ruta local sin la decisión previa de 67 para todos los brazos. Estos datos no se agregan a la cobertura principal.

El formato de los 34 módulos Python y las comprobaciones de sintaxis e importaciones básicas pasaron. El perfil ampliado de Ruff señaló 34 sugerencias de estilo en las fuentes ya fijadas por huella, principalmente el uso de dict en vez de literales. Esos archivos se conservan byte por byte para verificar los pesos y el protocolo originales.
