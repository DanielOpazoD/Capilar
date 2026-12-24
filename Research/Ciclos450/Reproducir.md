# Reproducción de Capilar 450–454

## Qué se puede abrir sin instalar herramientas

[Capilar454.html](Capilar454.html) contiene las curvas de la sonda de cuatro rampas y los recuentos del ensayo. El visor en la tercera sección recibe una exportación de la serie 450 y dibuja la señal relativa de cada zona. Funciona sin red en el navegador. El archivo local de captura es sensible y no forma parte del paquete. [Captura450.md](Captura450.md) documenta las comprobaciones Swift, la exportación y el análisis independiente en Python estándar.

Para recalcular las tablas en una extracción del paquete, entrar en Research/Ciclos450, con Python 3.12 y NumPy. Se incluye el módulo de métricas de 448. El archivo JSONL contiene observaciones y decisiones de cada toma, y el CSV una selección de campos. El marcador 0 en crf significa RGB conservado, no el formato de un teléfono físico.

```bash
PYTHONPATH=../Ciclos444 python3 -B metricas454.py
python3 -B panel454.py
python3 -B pruebas450.py
```

## Reproducción completa en el repositorio

Usar el checkout con los módulos, pesos y entornos históricos. El ZIP de la ronda no incluye todos los experimentos anteriores, los videos ni un instalador de iOS. Se necesitan los perfiles de 436R, 442 y 444, y el entorno documentado en [444](../Ciclos444/Reproducir.md). Ejecutar previamente las instrucciones de [Banco454.md](Banco454.md) y [Optica451.md](Optica451.md). Los comandos de comparación siguientes usan el modelo congelado y no activan servicios de pago.

```bash
source ./entorno.sh
"$P" -B datos452.py
"$P" -B preparar454.py desarrollo examen replica
"$P" -B verificar451.py --evaluar
"$P" -B evaluar454.py
"$P" -B paridad454.py
"$P" -B paridad454.py --verificar
"$P" -B -m unittest pruebas450 pruebas451 pruebasBanco454 pruebas454
"$P" -B panel454.py
node pruebasPanel454.cjs
```

La prueba del panel necesita Playwright, Chromium y la serie sintética de 1200 cuadros generada con la prueba Swift en el directorio de trabajo Z9. Rampas450.json conserva cuatro grupos de dos vectores, cambio del verde acumulado en 729 píxeles centrales respecto al primer cuadro de la rampa, antes y después del H.264. Cada grupo abarca 300 cuadros a 30 Hz. Para inferencia aislada sobre un video se puede usar `"$P" -B lector454.py --video archivo.mp4`. La salida visual heredada de 446 está separada de la decisión. Una abstención deja T90 vacío. El tiempo de la cifra es relativo a la retirada estimada. El instante at indica cuándo se autoriza la decisión, medido desde el comienzo del archivo.

## Entrenamiento y selección

Entradas de 38 ventanas por 124 variables. datos452.py comprueba la matriz histórica de 448 y 1440 pares de escenas. Los bancos 400, 418, 424 y 430 aportan 192 manos, con 3200 secuencias de entrenamiento y 640 de verificación antes de filtrar. Cada red omite un banco y las secuencias sin seguimiento válido. Para el aprendizaje entre códecs se excluye el banco 400 donde cambia también el movimiento. Se verifican tiempos, mano, trayectoria, iluminación, familia y emparejamiento. La pérdida incorpora ocho niveles temporales entre 60 y 95 %, incluidos 88,5 y 90 %. El corte de decisión sigue en 90 %.

Las cuatro familias son una red global, dos expertos ponderados por degradación estimada, transferencia de predicciones entre vistas de la misma escena y la adición de una pérdida que separa recuperaciones y detenciones. La distribución de tiempos tiene 38 centros separados 250 ms. Su concentración, la ventana de un segundo con mayor masa y los relojes individuales son insumos de la corrección. Estas puntuaciones no están calibradas clínicamente.

Se pueden usar las matrices de `build/ciclos450/nube` con prepare de nube/entrenar452.py y train de train452.py. Ejecutar los índices 0 a 15 con 1700 pasos, lote de 160 y límite de 170 s por red. La ejecución original utilizó cuatro trabajadores simultáneos. Se conserva la instantánea de menor pérdida de verificación de cada red. El hardware y el entorno numérico pueden cambiar los pesos. Para repetir la evaluación original se deben conservar las instantáneas guardadas.

Para reproducir el ajuste de la corrección en una copia de trabajo, ejecutar combinar453.py y después calibrar453.py. Los archivos de desarrollo se guardan separados. El sello vincula la política, el lector, los pesos a través de sus fichas y el sello de 448. Un cambio de los archivos sellados invalida la comparación. No sobrescribir el sello para aceptar un cambio. Un nuevo candidato requeriría otra evaluación independiente.

## Recursos y privacidad

[Nube.json](nube/Nube.json) recoge la ejecución y [Restauracion.json](nube/Restauracion.json) el cierre. Se usaron perfiles de simulación históricos. Los archivos personales y las series de cámara se mantuvieron fuera de Google Cloud y de Git. El costo estimado de esta ejecución, incluida la espera, fue USD 0,1493. El campo acumulativo del registro corresponde al proceso de este ciclo. Sumando USD 36,72 estimados previamente se llega a unos USD 36,87. Son estimaciones del piloto y no una conciliación de la factura o del saldo de créditos.
