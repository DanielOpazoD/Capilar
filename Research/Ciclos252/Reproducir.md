# Reproducir Capilar 252–256

## Revisión sin GPU

Abrir [Panel.html](Panel.html) en un navegador. No requiere red. El paquete contiene las decisiones, pesos, reglas, comprobaciones, resultados de captura y los archivos de Swift que cambiaron. Para ejecutar el lector sobre otro video hace falta el repositorio Capilar con los módulos previos. La copia reducida sirve para auditar el experimento sin descargar videos.

En esta carpeta, con Python 3.12 y NumPy, ejecutar en orden

```sh
python3 -B sello256.py
python3 -B agregar257.py
python3 -B auditoria257.py
python3 -B informe257.py
python3 -B nube/auditar.py
python3 -B captura/auditar256.py
python3 -B captura/contraste256.py
```

El sello protege el código y los parámetros que fijan la decisión y el análisis principal. En el repositorio comprueba también el sello de 250. La auditoría reconstruye los agregados desde las lecturas, comprueba las identidades de los falsos positivos y une las 864 parejas con sus respectivas decisiones. Las pruebas del panel requieren Chrome y Playwright Core. Ejecutar `node comprobar.cjs`.

## Lector experimental en el repositorio completo

Usar el entorno de investigación con NumPy, SciPy, PyTorch y OpenCV. Los módulos históricos esperan una ruta de importación preparada por los archivos de entorno. Desde `Research/Ciclos252` ejecutar

```sh
. ./entorno.sh
python3 -B pruebas256.py
python3 -B lector256.py /ruta/a/un/video.mp4
```

Se analiza una grabación con reposo previo, compresión, inicio de retirada identificable y 9,9 s observables tras el inicio de retirada estimado. El lector se abstiene si el registro falla. El T90 sigue representando el primer cruce del 90 % que el lector admite retrospectivamente. La meseta se usa para corroborar las admisiones adicionales. Los relojes pueden producir una predicción interna sin que el sistema entregue una cifra.

## Reconstrucción del experimento

Requiere el repositorio completo, las matrices de las campañas indicadas en el [protocolo](Protocolo.md), el entorno de las rondas 180–250, FFmpeg y scikit-learn. Los medios, cachés grandes y credenciales quedan fuera del paquete. El entrenamiento de GPU está en [nube](nube/README.md). Se proporcionan los ocho pesos de esta ejecución. Las instrucciones del [banco](banco/README.md) cubren las variantes de simulación. Reproducir en una copia de trabajo separada para conservar el registro original.

1. Generar los perfiles de desarrollo con `python3 limite255.py`. Ejecutar `python3 espacial255.py` y `python3 trasplante255.py` para las comprobaciones complementarias. La transformación de la señal está en `contrafactual254.py`. La comparación por pares no se usa para elegir umbrales.
2. Ejecutar `python3 reloj255.py` y `python3 calibrar256.py`. Los indicadores por campaña son predicciones fuera del pliegue de ajuste. La selección final utiliza las cuatro campañas de desarrollo. Para estudiar su fragilidad usar `python3 estabilidad256.py`. Retira una campaña de la elección de umbrales dejando fijos los modelos. No constituye una nueva validación independiente.
3. El modo `--piloto` en los dos primeros programas del paso anterior ensaya el procedimiento con las redes de 250. La evaluación publicada usa la red 252. No usar los resultados de archivo ni de examen para escoger otra regla. Si se replica el entrenamiento con pesos distintos se debe identificar la réplica con un sello nuevo antes de valorar resultados. `python3 sello256.py --cerrar` solo permite crear un sello si aún no existe.
4. Crear las entradas con `python3 preparar257.py archivo nuevo Vestres`. El archivo utiliza la caché de la ronda anterior. El examen incluye Y173, Yderiva e Yestres. Vestres es la confirmación separada. En una réplica con directorio de lecturas vacío, ejecutar `python3 evaluar257.py archivo nuevo` y después `python3 agregar257.py`. La evaluación falla si ya existen decisiones de esa réplica.
5. Con los MP4 originales disponibles, ejecutar `python3 releer257.py`. Verificar las diferencias de admisión y los errores temporales relevantes mediante la ruta completa. Ejecutar `python3 auditoria257.py` e `python3 informe257.py` al final. Ver también [prueba de cámara](captura/README.md).

## Interpretación de los datos

En [Tomas.csv](Tomas.csv), una celda vacía en un lector significa abstención. El T90 simulado vacío corresponde a un control. Los valores numéricos internos se conservan para el cálculo de errores, incluso cuando la presentación resume un valor admitido de 8 s o más como «≥8 s». Las probabilidades son salidas de modelos entrenados con datos sintéticos. El margen de cola indica qué hipótesis describe mejor las ventanas finales. La separación se calcula sobre la covarianza estimada en desarrollo. El margen robusto exige que el signo favorable se mantenga al volver a calcular la evidencia de la cola omitiendo cualquiera de los cuatro bloques de un segundo. No se repite la inferencia de la red completa con esos bloques eliminados.

### Nota de compatibilidad del informe

La primera agregación del archivo detectó 512 filas antiguas de estrés sin el dato de contraste. El análisis sellado intentaba evaluar si ese campo era mayor que uno al construir el subconjunto histórico por tiempo. El adaptador `agregar257.py` conserva las filas sin clasificarlas como contraste base o alto y verifica por clave que el subconjunto histórico de 6 a <8 s sea idéntico al filtro directo por duración. Se incorporó después del sello. Se mantienen intactos el sello original, la regla, las decisiones, los denominadores y los criterios.

Los análisis exploratorios posteriores al cierre se comprueban con `python3 movimiento257.py` y `python3 sensibilidad257.py`. Para reconstruir la tabla de movimiento desde las matrices ejecutar `python3 movimiento257.py --generar`. La curva del caso de examen se extrae de la referencia latente con `python3 ejemplo257.py`. La del archivo proviene de `Pareja.json` en Ciclos246. Ambas son curvas programadas. El lector recibe exclusivamente las señales observables.
