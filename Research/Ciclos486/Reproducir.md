# Reproducir Capilar 486–490

## Desde el ZIP

Abrir [Capilar490.html](Capilar490.html) en un navegador. Los datos están incluidos en el archivo y se pueden leer sin conexión. La [comparación original](Comparacion490.csv) contiene los 864 videos de evaluación. La [revisión](Revision490.csv) añade el indicador de confirmación de 490R, el control de concentración y las respuestas emparejadas.

Para recalcular las decisiones y sus métricas desde las señales exportadas, usar Python 3.12 con NumPy y OpenCV. Entrar en la carpeta `Research/Ciclos486` del archivo extraído. La distribución incluye los módulos anteriores necesarios para la puntuación.

```bash
export PYTHONPATH=../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474:../Ciclos480
python3 -B evaluar490.py --recalcular
python3 -B especificidad490.py
python3 -B verificar490.py
python3 -B limites490.py
python3 -B pruebas490.py
python3 -B panel490.py
```

Este recorrido aplica de nuevo las políticas a las observaciones archivadas. El archivo conserva el resultado de las redes para cada toma y los pesos de la serie 489. El recálculo no requiere GPU. El ZIP excluye los videos, matrices privadas de entrenamiento, motores completos anteriores, scripts de permisos y datos de cuenta. Para leer nuevos MP4 o ejecutar el simulador se necesita el repositorio completo.

## Desde el proyecto local

Las instrucciones siguientes suponen el entorno científico del proyecto, FFmpeg, PyTorch, las cachés históricas y los pesos originales. La ruta del vídeo se pasa al lector experimental. El sello se comprueba antes de inferir.

```bash
source ./entorno.sh
"$P" -B lector490.py --video /ruta/a/una/toma.mp4
"$P" -B -m unittest pruebas487 pruebas488 pruebas489 pruebasBanco490 pruebas490
node pruebasPanel490.cjs
```

Las pruebas del panel requieren Playwright y Chromium. El lector devuelve la decisión de 490, la referencia 478R, la revisión 484R, las dos correcciones a cobertura fija y los motivos. La versión 490R es un análisis secundario con las señales ya calculadas. No está integrada en la app.

`bash reproducir490.sh` reconstruye la serie en el repositorio completo. Usar una copia limpia de las cachés de esta ronda y conservar las históricas. Requiere aproximadamente 10 GB de espacio para el banco y sus derivados. Se reutilizan los pesos guardados sin solicitar recursos de pago. Las pruebas de identidad de píxeles y archivos presuponen las versiones originales del codificador. El estudio histórico de zonas y referencias se puede repetir con `evaluar487.py` y `auditar488.py` según los informes de cada módulo.

## Identidad de las observaciones

Cada fila de [Evaluacion490.jsonl](Evaluacion490.jsonl) corresponde a una entrada del banco. `seed` identifica la mano. `crf` distingue RGB conservado, compresión 18 y compresión 28. `key` identifica la toma y `sha` verifica el archivo codificado. La misma mano aporta nueve archivos. Los pares idénticos por compresión se mantienen con ambos desenlaces y reciben decisiones idénticas. El campo `T` contiene el tiempo programado o queda vacío en controles. Las curvas y la etiqueta de la escena opuesta se usan solo para estudiar el banco después de inferir.

Una celda de tiempo vacía indica abstención y `>=8` indica la categoría prolongada. `fp` identifica emisiones en controles o antes de un cruce. `wrong` o `lado` identifica una decisión al otro lado de 8 s. `error` contiene segundos solo si hay una cifra evaluable. `useful` o `util` identifica un acierto de cifra con error menor de 0,5 s o una prolongación acertada. Las exportaciones usan punto decimal.

## Integridad y orden de evaluación

1. [Sello486.sha256](Sello486.sha256) fija la corrección original de 484 y el plan previo.
2. [Sello490.json](Sello490.json) fija el banco, la cadena de lectura, el evaluador, el protocolo, el entrenamiento y los pesos antes de puntuar el examen.
3. [SelloControl490.sha256](SelloControl490.sha256) agrega el comparador de concentración en 7,75 s. Es un control de sesgo, sin función en la app.
4. [SelloRevision490.sha256](SelloRevision490.sha256) fija 490R después del examen y antes de puntuar réplica y confirmación. [Revision490.json](Revision490.json) distingue examen de las dos series posteriores.
5. [Limites490.json](Limites490.json) es un diagnóstico posterior que usa la verdad del simulador. Cuenta cuántas equivocaciones serían corregibles cambiando solamente el tiempo.
6. [Paridad490.json](Paridad490.json) confronta la lectura en lote y la de 46 MP4 individuales. El muestreo predefinido cubre las primeras manos de cada serie y los cinco pares idénticos. Este subconjunto no sirve para estimar cobertura.

Los sellos locales permiten detectar alteraciones en los archivos registrados. El historial de Git registra las entregas. Para generar una distribución de la revisión confirmada, ejecutar `bash empaquetar490.sh`. El programa recalcula ambos informes, el control, el análisis de límites, los CSV y el panel desde una extracción temporal, los compara byte a byte y verifica la integridad del ZIP.
