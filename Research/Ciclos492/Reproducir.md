# Reproducir los ciclos 492 a 496

## Desde la descarga

Abrir [Capilar496.html](Capilar496.html) en un navegador. El panel es autónomo. Permite seleccionar la distribución de tiempos, estado del guante, movimiento o compresión y avanzar por las ventanas de corroboración. El archivo [Comparacion496.csv](Comparacion496.csv) conserva una fila por toma. El [archivo de observaciones](Evaluacion496.jsonl) contiene las señales sintéticas y predicciones necesarias para volver a calcular las decisiones.

Con Python 3.12, NumPy y OpenCV, entrar en la carpeta extraída `Research/Ciclos492`. Se puede recalcular todo el informe experimental sin GPU.

```bash
export PYTHONPATH=../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474:../Ciclos480:../Ciclos486
python3 -B evaluar496.py --recalcular
python3 -B verificar496.py
python3 -B retardo496.py
python3 -B casos496.py
python3 -B referencia496.py
python3 -B actualizar496.py
python3 -B panel496.py
python3 -B -m unittest pruebas495 pruebas496
```

La comprobación de integridad compara los fuentes, módulos previos de puntuación, configuración y pesos con [Sello496.json](Sello496.json) y [SelloRevision496.sha256](SelloRevision496.sha256). Son huellas locales, sin certificación de fecha por un tercero. El recálculo reaplica la política desde señales y salidas neuronales congeladas. La descarga no incluye los videos, los bancos de entrenamiento, todos los lectores de otras rondas, credenciales ni datos de cuentas de nube. Para leer videos nuevos se necesita el proyecto completo.

## Desde el repositorio de trabajo

Ejecutar desde `Research/Ciclos492`, con el entorno local de Capilar, sus pesos históricos y cachés. El lector individual recibe una sola ruta. La verificación recorre la cadena de lectores anteriores y el lector 496 antes de inferir.

```bash
source ./entorno.sh
"$P" -B lector496.py --video /ruta/a/una/toma.mp4
"$P" -B -m unittest pruebas492 pruebas493 pruebas494 pruebas495 pruebasPersistencia496 pruebasBanco496 pruebas496
node pruebasPanel496.cjs
```

La prueba de interfaz necesita Playwright y Chromium instalados. Las pruebas neuronales necesitan PyTorch. La ruta del banco de esta ronda es `Capilar/build/ciclos492`. Con las dependencias del repositorio y una caché limpia, `bash reproducir496.sh` genera los videos, calcula referencias individuales, reconstruye las observaciones y compara los lectores. Reutiliza los pesos y calibradores cerrados. No crea recursos de pago. Repetir el estudio con otros códecs puede cambiar las colisiones de píxeles e invalidar comprobaciones exactas. Los scripts esperan una ejecución normal de Python, con las aserciones habilitadas.

## Qué verifica cada etapa

1. [Banco496.md](Banco496.md) detalla segundos, perturbaciones, identidad por SHA-256 y coincidencias de cuadros. Se mantienen activas y controles que resulten indistinguibles. Solo las auditorías de imagen y los objetivos de entrenamiento comparan parejas. Los lectores deciden individualmente.
2. [Ventanas492.md](Ventanas492.md) y [Persistencia496.md](Persistencia496.md) documentan el desarrollo con el banco anterior. El script `puente496.py` redirige las cachés de los módulos previos a esta ronda. `lotes496.sh` ejecuta esos módulos, incluido el registro del tejido y la corrección óptica. No se modifica el banco 490.
3. [datos494.py](datos494.py) coteja las matrices del banco 489. [train494.py](train494.py) contiene la arquitectura, los objetivos y la distribución de muestreo. [nube/entrenar494.py](nube/entrenar494.py) define el entrenamiento de las 16 redes. La reproducción de las decisiones usa los pesos archivados. Volver a entrenar puede cambiar los pesos y requiere un experimento nuevo.
4. [evidencia495.py](evidencia495.py) calcula las señales y permite reconstruir la calibración histórica en un entorno de desarrollo separado. La política no recibe las columnas de identificación y referencia. [incertidumbre495.py](incertidumbre495.py) ajusta la probabilidad de cruce y la probabilidad de prolongación condicionada al cruce en 48 manos. Usa 64 adicionales para ampliar los conjuntos por clase y el intervalo temporal según el peor caso por mano. En presencia de un cambio de distribución, la cobertura efectiva debe medirse.
5. [evaluar496.py](evaluar496.py) verifica las identificaciones y genera la tabla principal. [verificar496.py](verificar496.py) gestiona el contraste secundario de 496R. [paridad496.py](paridad496.py) prueba la extracción desde un MP4 y su coincidencia con la ejecución por lotes sin acceder al desenlace al inferir.
6. [retardo496.py](retardo496.py) fija la pregunta en el segundo ocho y compara la evidencia obtenida hasta 8, 8,5, 9 y 9,5 s. [actualizar496.py](actualizar496.py) es una exploración posterior al primer examen. Ajusta solo con los videos de 490, usando regularización idéntica para los cuatro plazos. Un modelo usa únicamente la predicción más reciente y otro combina la inicial con los cambios sucesivos en logaritmos de probabilidades relativas. Estos análisis no emiten tiempos ni cambian la clasificación de 496. Se guarda un contraste del objetivo programado con el instante que resultaría al considerar el error de estimación de la retirada. La pregunta de probabilidad admite el cruce exacto a 8 s. La clasificación del lector lo registra como prolongado.
7. `bash empaquetar496.sh` crea el ZIP desde el árbol de Git, lo extrae en un directorio temporal, ejecuta las pruebas portátiles y compara los informes recalculados con los originales. El panel y las tablas se leen sin conexión.

Estos son ensayos sintéticos de investigación. No establecen rendimiento en pacientes ni autorizan decisiones clínicas.

## Auditoría de los errores

[casos496.py](casos496.py) desglosa el error por la cifra previa, incluso cuando ese grupo difiere del intervalo del tiempo real. Además de la comparación principal, estudia dos alertas formuladas después de inspeccionar examen y réplica. La última serie queda separada. [Casos496.json](Casos496.json) indica el coste en aciertos si se retirasen esas respuestas. Estas alertas no intervienen en la selección de la política.

[referencia496.py](referencia496.py) compara las cifras con el T90 exacto del simulador incluso cuando correspondía avisar ≥8 s. Guarda en [Referencia496.json](Referencia496.json) la elección experimental de la ronda. Conviene no confundir el porcentaje de cifras a menos de medio segundo con el de respuestas útiles. Una cifra en un caso de T90 ≥8 s es un error de lado aunque numéricamente quede próxima a la referencia.
