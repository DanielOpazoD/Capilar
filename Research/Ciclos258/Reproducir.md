# Reproducir Capilar 258–262

## Informe y auditoría portátil

Abrir [Panel.html](Panel.html) en un navegador, incluso sin conexión. El paquete contiene las lecturas técnicas por video, los modelos de esta ronda, los cambios de admisión y las pruebas de captura. No incluye las películas, los perfiles originales ni el repositorio histórico completo. En la raíz del paquete, con Python 3.12 y NumPy, ejecutar en este orden

```sh
python3 -B sello262.py
python3 -B comparar263.py
python3 -B auditoria263.py
python3 -B relojes263.py
python3 -B acuerdo263.py
python3 -B gemelo263.py
python3 -B continuidad/revisar.py
python3 -B informe263.py
python3 -B nube/auditar.py
python3 -B captura/auditar262.py
python3 -B captura/pruebas262.py
```

El sello compara el contenido de las funciones y parámetros con el que tenían al cerrar el modelo antes de puntuar los estudios. En el repositorio también comprueba el sello de la ronda anterior. No es una firma digital ni sustituye a la reproducción del entrenamiento. Para revisar el panel con Chrome y Playwright Core, ejecutar `node comprobar.cjs`.

## Investigación en el repositorio completo

Se requiere el entorno de investigación de Capilar con NumPy, SciPy, PyTorch, scikit-learn, OpenCV y FFmpeg. Desde `Research/Ciclos258` cargar la cadena de módulos de las versiones anteriores y ejecutar el lector con un video local autorizado

```sh
. ./entorno.sh
python3 -B pruebas262.py
python3 -B lector262.py "/ruta/a/video.mp4"
python3 -B comparar_video.py "/ruta/a/video.mp4"
```

La reconstrucción por lotes y el entrenamiento requieren los bancos de trabajo locales de los ciclos anteriores. Emplear una copia para reproducir los artefactos y resultados. Conservar los originales y no sobrescribir el sello para verificar pesos nuevos.

1. Preparar perfiles según [el protocolo de entrenamiento](nube/Protocolo.md). Para reproducir la decisión usar los ocho archivos ya entrenados de `nube/pesos`. No se requieren trabajos de pago para este paso.
2. Ejecutar en orden `datos259.py`, `regiones259.py`, `proyeccion260.py`, `cambio260.py`, `reloj260.py`, `riesgo261.py` y `calibrar262.py`. Son los módulos de desarrollo. El argumento `--piloto` de los tres últimos sustituye la red nueva por la de 252 para una prueba local previa. No genera los parámetros finales.
3. Preparar por separado [los bancos de examen y confirmación](banco/README.md). Ejecutar `python3 preparar263.py nuevo`. Se usan Q173, Qderiva y Qestres para el examen y Uestres para la confirmación. El archivo usa las matrices guardadas de 252. Cada video se analiza sin datos de su pareja.
4. En una copia con los pesos originales y sin carpeta `lecturas`, ejecutar `python3 evaluar263.py archivo nuevo`. El programa se niega a sustituir lecturas existentes. Verifica la paridad con las admisiones de 244 y 256 del archivo. Generar el resumen con `python3 comparar263.py`.
5. Para volver a recorrer desde el MP4 todos los casos discordantes y la muestra de control, ejecutar `python3 releer263.py`. Conservar solo los resultados agregados del material de captura real. [Protocolo de captura instrumental](captura/Protocolo.md).

## Cómo interpretar los archivos

En [Tomas.csv](Tomas.csv), el T90 simulado vacío identifica a un control. Una celda sin tiempo en una versión significa abstención. La columna «admisión» da el primer motivo aplicable a 262. Una fila puede incumplir varias condiciones. Los relojes y puntuaciones auxiliares se conservan con fines de auditoría, incluso si no se emitió una cifra. El puntaje de acierto 261 estima el acierto entre recuperaciones omitidas, condicionado a cruce. Es un diagnóstico y no una probabilidad clínica calibrada. [Movimiento.csv](Movimiento.csv) compara cuatro versiones completas por mano en el reto y la confirmación.

No mezclar la cifra que un motor propone internamente en cada fila y la que un lector publica tras los controles de seguridad. Los promedios de precisión y error solo usan cifras válidas. Para evitar que una mejora aparente provenga de rechazar más videos se conservan cobertura, aciertos totales y comparaciones sobre admisiones comunes.
