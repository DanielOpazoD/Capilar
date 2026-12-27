# Auditoría de Capilar 270–274

El [panel](Panel.html) funciona sin conexión. La copia portátil contiene decisiones, métricas, curvas, pesos, código de investigación y los archivos del instrumento del iPhone modificados o necesarios para revisar los cambios. Excluye videos y datos personales. La app completa y el historial de modelos permanecen en el repositorio.

Para comprobar el paquete desde la carpeta extraída usar Python 3.12 con NumPy y aserciones activas. Los programas de auditoría contrastan los datos publicados y reconstruyen varios archivos de presentación.

```sh
python3 -B sello274.py
python3 -B comparar275.py
python3 -B auditoria275.py
python3 -B contraste275.py
python3 -B reconstruir275.py
python3 -B codificacion275.py
python3 -B caso275.py
python3 -B curvas275.py
python3 -B separacion275.py
python3 -B tejido/verificar.py
python3 -B captura/auditar271.py
python3 -B captura/sensibilidad271.py
python3 -B nube/auditar.py
python3 -B informe275.py
```

El sello comprueba la integridad de los archivos del lector incluidos en esta entrega. En el repositorio también recorre los sellos anteriores. Las pruebas de presentación con Chrome sin conexión usan Node y playwright-core mediante `node comprobar.cjs`. En el ZIP, Revision.txt identifica el commit local de origen.

## Repetición completa en un entorno de trabajo independiente

Se necesitan la historia del repositorio, los entornos anteriores de Python, PyTorch, SciPy, scikit-learn, OpenCV, FFmpeg y los bancos y matrices locales que el paquete omite. Trabajar en una copia independiente para conservar el sello original. En Research/Ciclos270 cargar `. ./entorno.sh` y limitar los hilos de BLAS a uno. Los procedimientos del [banco](banco/README.md), del [entrenamiento](nube/README.md) y de la [cámara](captura/README.md) documentan sus propios requisitos. No se requieren GPU para verificar los resultados guardados.

1. Las series de desarrollo usadas por 266 y 268 deben estar presentes. Con las ocho redes de 270, ejecutar `perfil270.py`, `observacion274.py`, `alternativas274.py` y `calibrar274.py limitada 1 2`. Las regresiones de tiempo excluyen la campaña correspondiente durante la selección. Las variaciones de biblioteca o hardware pueden cambiar los últimos decimales. `pruebas274.py` comprueba las invariantes del lector en desarrollo.
2. Con el sello original y los bancos locales disponibles, preparar los cuatro conjuntos mediante `preparar275.py nuevo`. La matriz se escribe de forma atómica. Para repetir las decisiones apartar en la copia las salidas previas de lecturas y usar `evaluar275.py archivo` y `evaluar275.py nuevo`. Los 37 grupos históricos tienen que reproducir los comparadores anteriores. Ejecutar `comparar275.py` y `releer275.py` para contrastar directamente los MP4. Conservar las películas sin seguimiento en los denominadores.
3. Con las decisiones cerradas, ejecutar `curvas275.py --generar` y `reconstruir275.py --generar`. Para repetir las 20 conversiones del diagnóstico 215 ejecutar desde banco en un subproceso `. ./entorno.sh` y `python ../reproyectar215.py`. Volver al entorno principal antes de usar `codificacion275.py --generar`. Repetir con `reproyectar275.py` y `caso275.py --generar` para las 12 conversiones de la pareja 303 y su comparación sin movimiento. Los hashes de los originales deben coincidir. Finalmente realizar la auditoría portátil.
4. Para repetir por separado el seguimiento, usar `tejido/probar.py surface DIR/surface.npy` y `tejido/probar.py strain DIR/strain.npy`. Con los clips locales disponibles dirigir la salida de `tejido/transferir.py` a DIR/transfer.json y ejecutar `tejido/verificar.py DIR`. La prueba local opcional de un único vídeo usa `tejido/transferir.py --local RUTA`.
5. En el repositorio completo, `python lector274.py RUTA` procesa una sola película con el candidato experimental. El resultado no modifica la app.

## Campos de auditoría

En [Tomas.csv](Tomas.csv), T90 simulado vacío denota un control. Una columna numérica de lector vacía denota abstención. El CSV contiene los tiempos internos. Se comunica ≥8 s a partir de ocho segundos. La admisión registra el primer motivo de rechazo en el orden del código. Puede coexistir con otros. Las probabilidades internas y el margen de contraste son descriptores experimentales. El campo de observabilidad combina respaldo neuronal y penalizaciones de riesgo, y no está calibrado como probabilidad. La variable de residuo estresado es el peor déficit de las dos mitades finales tras una perturbación compartida. Las unidades de los déficits son fracciones del cambio total de color. Los efectos en la prueba independiente de cámara se expresan en escala logarítmica y no se convierten a segundos.
