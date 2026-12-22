# Cómo reproducir la ronda 246–250

## Comprobación portátil

El paquete contiene los pesos nuevos, código, datos numéricos derivados, tres archivos Swift modificados y los informes. Para reproducir las tablas en una carpeta independiente hacen falta Python 3.12 y NumPy con aserciones activadas. La prueba local usó NumPy 2.5.5. El panel y el CSV se reescriben. Abrir Panel.html en un navegador para examinar resultados sin conexión.

```sh
python3 -B sello250.py
python3 -B comparar251.py
python3 -B confirmar251.py
python3 -B validarColor.py
python3 -B auditarReloj.py
python3 -B informe251.py
python3 -B nube/auditar.py
python3 -B tejido/auditar248.py
```

El sello comprueba el contenido del protocolo, el código de decisión y evaluación, las reglas y los pesos. No certifica por sí mismo la fecha. La comprobación de la cadena previa requiere el repositorio completo. Los resultados incluyen una fila por video y por variante de compresión. Los controles carecen de T90 real y las abstenciones quedan sin cifra. La tabla conserva las estimaciones internas incluyendo las de ocho segundos o más. Los campos de probabilidad describen el cruce, la recuperación terminal, la detención y el acierto condicional del reloj de partida. El margen de verde y rojo se expresa en unidades de dispersión. Un cero puede indicar falta de soporte. Las probabilidades se guardan incluso cuando el registro tiene calidad geométrica insuficiente para informar una cifra.

Chrome y Playwright Core permiten comprobar el panel en 375, 768 y 1100 px con `node comprobar.cjs`. Se comprueban 14 grupos, cuatro lectores, el control de tiempo de la pareja y el resumen de motivos de rechazo.

## Repositorio completo

Para videos nuevos hacen falta también SciPy, OpenCV, PyTorch, los módulos históricos y sus pesos. Entrenar el bosque requiere scikit-learn. Se verificó con Python 3.12.16, SciPy 1.18.1 y PyTorch 2.15.0. Desde la raíz de Capilar, con VIDEO apuntando a un video local autorizado, se puede ejecutar lo siguiente.

```sh
P="$PWD/build/r63/verificar/.venv/bin/python"
cd Research/Ciclos246
. ./entorno.sh
"$P" -B pruebas250.py
(cd banco && unset PYTHONPATH && . ./entorno.sh && "$P" -B -m unittest pruebas239 pruebas245 pruebas251)
(cd tejido && export PYTHONPATH="$PWD:$PWD/../../Ciclos240/tejido:$PWD/../../Ciclos228/tejido:$PWD/../../Fidelidad64:$PYTHONPATH" && "$P" -B pruebas248.py)
(cd nube && "$P" -B pruebas250.py)
"$P" -B lectorConservador.py "$VIDEO"
```

Estas suites incluyen 14, 13, 9 y 15 pruebas, respectivamente. El lector conservador exige la admisión del 244. El comando `lector250.py` reproduce en cambio el candidato que incumplió el control histórico. Para usar el lector de referencia anterior sin cambiar el tiempo, utilizar `../Ciclos240/lector244.py`. La comprobación del falso positivo se incluye en [la auditoría de tiempos](auditarReloj.py).

La comprobación de cámara usa un destino temporal y el proyecto Xcode completo. No instala una aplicación ni firma el binario.

```sh
cd ../..
TMP="$(mktemp -d)"
swiftc iPhone/App/PreviewLight.swift iPhone/Tests/PreviewLightTest.swift -o "$TMP/preview"
"$TMP/preview"
xcodebuild -project Capilar.xcodeproj -scheme Capilar -derivedDataPath "$TMP/Derived" -configuration Debug -destination 'generic/platform=iOS' -quiet CODE_SIGNING_ALLOWED=NO build
```

Se comprobaron 32 propiedades de la vista previa. La toma pareada en el iPhone, la activación física de la reducción de exposición y su repercusión sobre el T90 no se han verificado en dispositivo.

## Regeneración desde los bancos locales de investigación

Se requieren los bancos y las salidas intermedias de 234 y 240, incluyendo las retículas y entradas por video. Los MP4 de trabajo y las tomas personales no forman parte de la exportación. Conservar el directorio de resultados original. Trabajar en una copia separada con destinos de salida nuevos. Las lecturas, el sello y algunas referencias rechazan sobrescrituras deliberadamente.

1. Preparar [el examen 251](banco/README.md) y [la confirmación](banco/Confirmacion.md). Para regenerar el seguimiento nativo consultar [tejido](tejido/README.md). Los dos bancos permanecen separados y el lector ignora semillas, condiciones y tiempos de referencia al predecir.
2. Desde Research/Ciclos246 con el entorno cargado, ejecutar con Python `contraste248.py`, `preparar251.py archivo`, `preparar251.py nuevo` y `preparar251.py Zestres`. Se usan los perfiles anteriores, con cotejo de las decisiones del archivo por clave. El reposo y 38 ventanas de 150 puntos se contrastan con el atlas de entrada.
3. Al reproducir la evaluación con pesos entregados se conserva el sello original. Para un nuevo entrenamiento independiente, revisar [las redes](nube/README.md) y repetir `color247.py`, `coherencia249.py` y `calibrar250.py`. Estos pasos requieren los perfiles y las referencias de color de desarrollo. La opción de piloto usa las redes antiguas y queda excluida del resultado. Los calibradores se evalúan por exclusión de campaña dentro del desarrollo, con características compartidas de modelos previos. La prueba independiente es el banco nuevo. Antes de una nueva evaluación, cerrar una política con `sello250.py --cerrar` en la copia y reservar otro examen.
4. Para repetir el candidato original ejecutar `evaluar251.py archivo` y `evaluar251.py nuevo` con el sello entregado y destinos limpios. Luego ejecutar `comparar251.py`, `releer251.py`, `confirmar251.py --extraer`, `validarColor.py --extraer`, `auditarReloj.py --extraer` e `informe251.py`. Se releyeron 40 MP4 del examen, incluidos los cambios de admisión y los errores de medio segundo, y se comprobaron además los dos MP4 del par histórico. La diferencia máxima de tiempo en la muestra de 40 fue inferior a 0,001 s y todas las decisiones coincidieron.
