# Reproducir 444–448

El paquete permite abrir [la prueba](Piloto447.html) y [el informe](Capilar448.html) sin red. En una copia del paquete se pueden recalcular las tablas a partir de las decisiones guardadas con Python y NumPy.

```bash
python3 -B metricas448.py
python3 -B incertidumbre448.py
python3 -B panel448.py
```

Para reproducir desde los videos se necesita el repositorio con los entornos históricos, los pesos anteriores, FFmpeg y las matrices locales. Ejecutar desde Research/Ciclos444 con aserciones activas. Los scripts de captura deben terminar antes del cálculo de perfiles. Seguir las instrucciones de [generación 444](Banco444.md) y [comparación del códec](Codec444.md). Los perfiles de 444, 442 y 436R se leen desde las carpetas de trabajo de esos bancos.

```bash
source ./entorno.sh
"$P" -B umbrales445.py
"$P" -B evaluar446.py
"$P" -B preparar448.py 442 examen replica
"$P" -B preparar448.py 436R examen replica
"$P" -B preparar448.py 444 desarrollo
"$P" -B comparar448.py 442examen 442replica 436Rexamen 436Rreplica 444desarrollo
"$P" -B desarrollo448.py
"$P" -B preparar448.py 444 examen replica
"$P" -B evaluar448.py
"$P" -B contraste448.py
"$P" -B incertidumbre448.py
"$P" -B panel448.py
"$P" -B -m unittest discover -p 'pruebas*.py'
node testPanel448.cjs
node testPiloto447.cjs
```

El lector experimental acepta un archivo mediante `"$P" -B lector448.py --video ruta`. La salida visual puede ser aparente y no interviene en T90. La respuesta con side 1 corresponde a la categoría de al menos 8 s. Un valor nulo indica abstención. Las 58 relecturas individuales desde MP4 incluyeron todos los archivos con alguna decisión de 442 o 448 y una muestra sistemática de los demás. Todas coincidieron con la clasificación en lote. Diferencia temporal máxima inferior a 0,000001 s.

La reproducción del entrenamiento utiliza el archivo histórico build/ciclos438/nube/banco438.npz y las curvas históricas con los hashes del proyecto. Crear build/ciclos444/nube, ejecutar datos448.py y verificar el hash de la matriz frente al original antes de lanzar otro entrenamiento. Para entrenar sin infraestructura gestionada, cargar las matrices en la función prepare de nube/entrenar448.py y ejecutar train448.train para los índices 0–15 con 1.400 pasos, lote 160 y límite 170 s por red. Conservar los pesos incluidos para reproducir esta evaluación. El script de GPU espera el directorio de trabajo montado y devuelve los pesos a almacenamiento privado. No es necesario activar recursos de pago para inferencia o para recalcular métricas.

Los tests web requieren Playwright y Chrome de escritorio. Las respuestas artificiales del piloto se utilizan solo para verificar la interfaz. Para analizar una sesión humana nueva seguir la [guía de 447](Guia447.md) y conservar su CSV fuera del repositorio.
