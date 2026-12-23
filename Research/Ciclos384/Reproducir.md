# Reproducción

## Paquete de resultados

Descomprimir y abrir Capilar388.html en el navegador. Es un laboratorio sin conexión. La tabla principal permite elegir banco y duración. La sección de información estimada resume los 840 intentos, únicamente cuando hubo perfil. El explorador cambia entre curvas con el mismo tejido y otra luz o entre recuperación y detención de una misma mano. La red siempre trabaja con una sola película. El ZIP contiene los pesos y las curvas de investigación. No incluye videos, bibliotecas ni dependencias históricas.

En una copia del paquete descomprimido, con Python 3.12 y NumPy, se pueden verificar pesos y huellas y regenerar las tablas a partir del CSV. Mantener las aserciones de Python habilitadas. La prueba de la cámara se documenta en [Camara386.md](Camara386.md).

```bash
python3 -B verificar387.py
python3 -B pruebas385.py
python3 -B pruebas386.py
python3 -B pruebas388.py
python3 -B metricas388.py
python3 -B pares388.py
python3 -B probabilidad388.py
python3 -B informacion388.py
python3 -B fallos388.py
python3 -B panel388.py
```

Con Playwright de Node y Chrome instalados se puede probar la interfaz con `node navegador388.cjs`. Las capturas quedan en el directorio temporal o en SCREENSHOTS.

## Desde el repositorio de investigación

Partir de una copia de trabajo del repositorio completo y los entornos de 378. Se requieren los archivos locales previos en build/ciclos378, incluidos previos.json, pred.json, features.npy y los perfiles del banco. Los datos de desarrollo se reconstruyen con [el procedimiento anterior](../Ciclos378/Reproducir.md). Se necesita el conjunto de motores previos para leer directamente desde los píxeles. Los recursos de simulación y del lector se mantienen en sus entornos originales. Ejecutar desde Research/Ciclos384 en una copia con build/ciclos384 inicialmente ausente. El sello original y las huellas de pesos deben conservarse. La regeneración de entradas puede dar resultados distintos en otras plataformas y debe compararse con esos registros.

```bash
source ./entorno.sh
mkdir -p "$Y/nube"
"$P" -B -c 'from lector388 import verify; verify()'
"$P" -Bu datos384.py
"$P" -Bu previo384.py
"$P" -Bu inferir387.py
"$P" -Bu pruebas387.py
"$P" -Bu comparar387.py
bash simular384.sh render
bash simular384.sh capture
bash simular384.sh profiles
"$P" -Bu evaluar388.py
"$P" -Bu pares388.py
"$P" -Bu probabilidad388.py
"$P" -Bu informacion388.py
"$P" -Bu fallos388.py
"$P" -Bu pruebas388.py
"$P" -Bu panel388.py
```

El [entrenamiento](nube/README.md) se verifica con los pesos guardados. Para probar un MOV local autorizado, definir MOV con su ruta y ejecutar `"$P" -Bu lector388.py --video "$MOV"`. El lector retrospectivo de ventana completa requiere hasta 9,90 s tras el inicio estimado. Los videos cortos pueden recibir el diagnóstico de retirada de 381. No se extrapolan cuadros inexistentes.

## Interpretación de las tablas

En Evaluacion388.csv, T es el cruce programado desde la retirada real del simulador. Si está vacío, es un control sin cruce. start es el instante de retirada simulado y origin el encontrado por el lector. valid indica disponibilidad del perfil y no la validez clínica. Las predicciones auxiliares que se almacenan por uniformidad en filas sin perfil no se usan.

Las claves base, principal, revisada, anterior y previa identifican 334R, 364, 370R, 376 y 382. Las variantes normal, doble, pares y ambos contrastan cada grupo de cuatro redes con idéntica regla. final es el candidato fijado antes de puntuar. Los campos terminados en _side indican abstención si están vacíos, −1 para menos de 8 s, 1 para al menos 8 s y 0 para lado indeterminado. _t es la cifra interna y _at la hora de comprobación. Las mediciones heredadas conservan la hora de comprobación antigua para no ocultar anticipaciones. Esas marcas no implican ejecución en tiempo real.

En Resultados388.json, valid son cifras posteriores al cruce, joint son aciertos con categoría correcta y error <0,5 s, useful incluye además categorías prolongadas correctas. Las alertas incluyen falsas alarmas en controles, anticipaciones y confusiones de categoría. El campo new_fp en cada tabla se calcula frente a 334R. El bloque safety desglosa las diferencias por archivo frente a cada referencia. El intervalo de cada diferencia proviene de 10.000 remuestreos de manos completos por serie y estrato. La serie principal agrupa la primera prueba y su réplica. La prueba de estrés usa otras manos.

En Informacion388.json se evalúa la mejor respuesta propuesta por la distribución antes de los filtros. Se usan únicamente perfiles disponibles y se cuenta como éxito el tiempo dentro de la tolerancia y el lado correcto o una categoría prolongada correcta. La calibración puede fallar bajo cambio de población. Los controles siempre cuentan como fallos para esta respuesta forzada. En Pares388.json, higher cuenta el orden de las probabilidades dentro de pares comparables y usefulOnly exige acertar la recuperación y abstenerse en su control. En Curvas388.json, target es el déficit programado, prior la estimación de 382, central la familia de reloj común, multi la combinación nueva y density la masa de tiempo condicionada al cruce.
