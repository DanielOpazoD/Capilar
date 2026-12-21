# Cómo comprobar Capilar 180–184

[Panel interactivo](Panel.html) · [Protocolo](Protocolo.md) · [Informe](README.md)

## Paquete descomprimido

El panel funciona sin conexión. Se pueden revisar las cifras con Python 3.12, con las aserciones activas. La comparación de los dos bancos requiere NumPy. Los demás comandos de este bloque solo necesitan la biblioteca estándar.

```sh
python3.12 -B sello184.py
python3.12 -B nube/auditar.py
python3.12 -B diagnostico/auditar.py
python3.12 -B contraste/comprobar_contraste.py
python3.12 -B comparar185.py
python3.12 -B explorar185.py
python3.12 -B panel185.py
```

El sello comprueba la integridad de los pesos y del código local de la ronda. El repositorio contiene además las dependencias y el sello del 178. El contraste de métricas compara también el remuestreo por mano, que puede variar en las últimas cifras decimales según la biblioteca numérica instalada. Para revisar el panel con Node, playwright-core y Chrome se incluye `node comprobar.cjs`.

## Video local en el repositorio completo

El ZIP excluye las grabaciones, el entorno de Python y los ciclos anteriores. El lector necesita los componentes de registro del proyecto, motores históricos, NumPy, PyTorch, OpenCV y FFmpeg. El ejemplo usa el entorno de investigación en macOS. Desde la raíz de Capilar ejecutar en una misma sesión de shell.

```sh
cd Research/Ciclos168
. ./entorno.sh
cd ../Ciclos180
export PYTHONPATH="$PWD:$PWD/../Ciclos174:$PYTHONPATH"
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B pruebas184.py
"$P" -B lectura184.py /ruta/a/toma.mp4
```

El modo `--diagnostico` muestra relojes individuales y pesos. La masa interna de la red es una salida experimental de clasificación sobre simulaciones. No se interpreta como probabilidad de acertar en un paciente. Se conserva el tiempo interno original para la auditoría y la presentación agrupa valores a partir de 8 s.

## Desarrollo y examen

Trabajar en una copia independiente, conservando las lecturas originales. El acceso a la nube no es necesario para aplicar los pesos publicados. La generación completa requiere los insumos históricos, incluidos los descriptores en build/ciclos174.

1. Ejecutar atlas181.py para calcular el banco y los perfiles detallados. Se documenta la ejecución de [GPU](nube/README.md). Para reproducir con los pesos guardados ejecutar inferir183.py y mascara181.py. Volver a entrenar puede cambiar los pesos y requiere una evaluación distinta.
2. Ejecutar ajustar184.py en la copia de desarrollo. Se reutilizan las campañas previas. Las elecciones y su rendimiento de desarrollo se conservan en Desarrollo.json. Si se cambia la política, se debe reservar otro banco. El comando `sello184.py --cerrar` solo se utiliza al fijar un experimento nuevo.
3. Generar el [banco principal y los retos](banco/README.md) y la [prueba pareada](contraste/README.md). Para esta última preparar_pares.py precalcula el registro, la geometría y las entradas de 136 y 154 sin puntuar. Ejecutarlo antes de parejas185.py. Las dos pruebas se mantienen separadas.
4. Verificar el sello. En una copia sin salidas de examen anteriores ejecutar evaluar185.py y después parejas185.py. Si hay una copia intermedia en caché comprobar sus huellas o recomputarla en un directorio de construcción limpio. El comparador conserva las tomas no rastreadas. Las tasas de los cuatro brazos sobre perfiles solo se calculan en las tomas que pudieron procesarse.
5. Ejecutar comparar185.py y panel185.py. Las entradas de lecturas permanecen en JSON, sin MP4 ni rutas personales. La auditoría histórica de 572 rechazos es independiente del nuevo examen.
