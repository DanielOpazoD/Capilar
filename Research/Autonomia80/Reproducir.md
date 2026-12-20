# Cómo repetir la revisión

Se puede abrir Panel.html sin conexión. Dejar las dos películas en su carpeta. Para comprobar los conteos desde el CSV, las huellas, las 18 redes y la relectura de las emisiones basta Python 3.11 o posterior.

```sh
python3 verificar80.py
```

## Leer un archivo nuevo

Se requiere el repositorio completo con los lectores previos y sus pesos. El ZIP incluye los archivos propios de la ronda 80. En el entorno de investigación se usó Python 3.12 con NumPy, PyTorch, OpenCV, SciPy y scikit-learn. La generación requiere también FFmpeg. Desde Research/Autonomia80, activar el intérprete del proyecto y ejecutar lo siguiente.

```sh
. ./entorno.sh
python -B comprobar80.py
python -B lector80.py SinRebote.mp4 ConRebote.mp4
```

El resultado está en segundos. La retirada y la emisión son posiciones en el archivo. El T90 es un intervalo a partir de la retirada. Un valor nulo indica abstención. La entrada actual requiere encuadre vertical 9∶16 con el pulpejo visible en reposo y aproximadamente 10 segundos observables tras retirar la presión. La cadena anterior puede usar tiempos de emisión diferentes. No se inyecta una primera decisión externa.

## Repetir la simulación y el análisis

Usar un directorio de trabajo separado para no sobrescribir resultados. Se necesitan los bancos locales previos de 74, 78 y 79. Los archivos de la ronda se producen en build/r80. Las muestras en caché deben regenerarse si cambia el código o el video. Los scripts de generación usan hashes de las entradas. Los controles de integridad requieren ejecutar Python sin la opción de omitir comprobaciones.

1. Ejecutar escuela80.py para el entrenamiento, desarrollo80.py y control80.py para las cohortes ya conocidas y datos80.py --inicial para extraer los contrastes. El banco de entrenamiento se prepara con las películas originales de 74.
2. Para usar pesos archivados basta tener Entrenamiento.json y pesos/. Para volver a entrenar, seguir [el procedimiento de nube](nube/Repetir.md) y después ejecutar inferir80.py con los resultados en build/r80/gpu. Esto último reemplaza los pesos del experimento. Una ejecución de pago no es necesaria para leer películas.
3. Para un estudio nuevo, generar el [banco de videos](banco_video80.md) y las [variantes de cámara](optica80.md), incluidas [las lentas](optica_lenta80.md). Ejecutar previo80.py para extraer los perfiles y el comparador, sin abrir estadísticas. Ejecutar datos80.py y experto80.py para el ajuste sobre los datos antiguos.
4. Si se repite exactamente la evaluación con todos los artefactos congelados, conservar Sello.json y ejecutar examen80.py. Solo en un estudio nuevo sin sello se usa examen80.py --sellar antes de la evaluación. Volver a entrenar con otro hardware puede cambiar los pesos. No trasladar el sello ni presentar los exámenes ya vistos como nuevos.
5. Ejecutar auditoria80.py y verificar80.py. La auditoría compara la predicción de procesamiento por lotes con la del archivo individual en CPU, incluyendo el instante de emisión. La tolerancia máxima es un cuadro a 30 fps. El panel es una instantánea del análisis congelado.

La verificación del paquete comprueba consistencia aritmética y de archivos. No permite verificar el origen físico de los videos ni el rendimiento en pacientes.

Para regenerar el panel con este examen y sus videos locales, ejecutar `python -B panel80.py`. Para comprobar las dos anchuras de ventana, las combinaciones de filtros y la reproducción, ejecutar `node panel/comprobar.cjs` con playwright-core y Google Chrome en macOS.

## Confirmación posterior

Desde este mismo directorio, con el entorno del repositorio, ejecutar en orden los scripts de confirmacion/ mediante Python. Para generar los 600 originales se usa videos80b.py y para leerlos, procesar.py. El segundo puede ejecutarse durante o después del primero. Conservar Umbral.json y Fijado.json para verificar esta ejecución. Para un estudio distinto se preparan con regla.py --calibrar y validar.py --fijar antes de examinar la cohorte. Los scripts restantes son validar.py --reanalizar, validar.py, validar.py --releer, secundario.py, secundario.py --nueva y panel.py. Este último agrega al panel la tabla de la segunda cohorte.

La comprobación aritmética del segundo grupo funciona también con el paquete sin dependencias. Ejecutar `python3 confirmacion/revisar.py`. Los nuevos lectores son experimentales. El lector principal de la ronda no se modificó al estudiar las alternativas.
