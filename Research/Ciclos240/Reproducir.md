# Reproducción de Capilar 240–244

## Comprobación independiente del paquete

Abrir Panel.html localmente. Los números se incluyen en el documento y se pueden filtrar sin conexión. Las tablas y diagnósticos se recalculan desde las lecturas y referencias exportadas con Python 3.12 y NumPy, en una carpeta con permiso de escritura y aserciones activas. El proceso vuelve a escribir el CSV y el panel.

```sh
python3 -B sello244.py
python3 -B comparar245.py
python3 -B fiabilidad245.py
python3 -B revision245.py
python3 -B optica245.py
python3 -B informe245.py
python3 -B nube/auditar.py
python3 -B tejido/auditar241.py
```

El sello cubre la política, los criterios, los ocho pesos y el código de evaluación. Por sí solo no certifica la fecha. La comprobación del histórico con el código anterior requiere el repositorio completo. El paquete permite recalcular las comparaciones desde las decisiones guardadas y reproducir los análisis secundarios. El código de auditoría se ejecutó también fuera del repositorio. Se comprobaron las doce opciones de grupo y los cuatro lectores en Chrome sin conexión, con Playwright Core y `node comprobar.cjs`.

El CSV contiene una fila por simulación del examen. Una celda vacía de tiempo de referencia corresponde a un control. Una celda vacía de un motor corresponde a una abstención. El tiempo es el valor interno antes del límite de presentación. Las probabilidades y la sensibilidad proceden del modelo, incluso cuando la geometría impide publicar una cifra. Las metas del simulador están en archivos independientes de las entradas del lector.

## Pruebas locales y videos nuevos

Partir de la raíz del repositorio completo con sus dependencias y pesos anteriores. La verificación usó Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1 y PyTorch 2.15.0. Para video hacen falta también OpenCV y las dependencias históricas del registro. La variable VIDEO debe ser una ruta absoluta. El entorno del banco se carga por separado para evitar que otro módulo histórico de igual nombre tenga precedencia.

```sh
P="$PWD/build/r63/verificar/.venv/bin/python"
cd Research/Ciclos240
. ./entorno.sh
"$P" -B pruebas244.py
(cd banco && unset PYTHONPATH && . ./entorno.sh && "$P" -B -m unittest pruebas239 pruebas245)
(cd tejido && "$P" -B pruebas241.py)
(cd nube && "$P" -B pruebas242.py)
"$P" -B lector244.py "$VIDEO"
```

Las cuatro suites anteriores comprueban 13, 8, 8 y 12 casos. El [visor de tejido](tejido/README.md) puede examinar videos con menos seguimiento que el exigido por el lector, siempre que pueda localizar el pulpejo. El destino HTML debe ser nuevo. El archivo resultante enlaza al video y contiene mediciones de la toma. Mantenerlo en una carpeta privada.

```sh
(cd tejido && export PYTHONPATH="$PWD:$PWD/../../Ciclos228/tejido:$PYTHONPATH" && "$P" -B privado241.py "$VIDEO" "$DESTINO_HTML")
```

## Repetición de la investigación

Usar una copia de trabajo separada, con el historial y los medios originales locales. Los videos y los bancos intermedios son deliberadamente externos al paquete. Preservar las lecturas publicadas y usar destinos de resultados nuevos. Los programas rechazan sobreescrituras de las predicciones y del sello. Al usar los pesos y el sello suministrados se omite la fase de entrenamiento y calibración. La inferencia puede ejecutarse en CPU.

1. Preparar el [banco 245](banco/README.md) en su propio entorno y verificar las matrices y la separación. Las referencias de déficit se reconstruyen sobre los instantes del registro. Mantener 2.1.5 fuera de los bancos. Los archivos de desarrollo y comparadores proceden de las series anteriores, incluida la extensión del examen 239.
2. En Research/Ciclos240, tras cargar el entorno, ejecutar con Python `datos240.py archivo`, `preparar245.py archivo` y `preparar245.py E173 Ederiva Eestres`. La preparación valida las admisiones históricas de 232, 238 y acuerdo antes de puntuar el candidato.
3. Para un nuevo entrenamiento, consultar [la descripción de la GPU](nube/README.md). Para recalibrar a partir de los pesos, en otra copia con los bancos de desarrollo ejecutar `datos240.py dev`, `verde240.py`, `meseta243.py` y `calibrar244.py`. La opción de piloto usa salidas aproximadas anteriores y queda excluida de los resultados. En un nuevo ensayo congelar los componentes con `sello244.py --cerrar` antes de usar un banco distinto.
4. Con la política original, verificar el sello y ejecutar `evaluar245.py archivo`, `evaluar245.py nuevo`, `comparar245.py` y `releer245.py`. La relectura incluye una selección sistemática, las admisiones que difieren de cualquiera de los comparadores, los FP del candidato y sus errores de al menos 0,50 s. La tolerancia de tiempo entre el procesamiento de archivos y el de matrices es inferior a 1 ms.
5. Para generar de nuevo los insumos de diagnóstico en una copia sin exportaciones anteriores, ejecutar `fiabilidad245.py --extraer`, `revision245.py --extraer` y `optica245.py --extraer`. La auditoría del verde coteja las salidas originales antes de comparar la normalización con una regla común. Terminar con `informe245.py`. El análisis posterior del examen no interviene en los pesos ni en las admisiones.
