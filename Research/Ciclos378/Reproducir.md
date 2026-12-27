# Reproducción y límites

## Desde el paquete

Abrir Capilar382.html para comparar los lectores, las curvas de recuperación y la distribución de tiempo condicionada a que hubiera un cruce. La página funciona sin conexión. La evaluación incluye cada intento aunque no se haya emitido resultado. El ZIP incluye los 16 juegos de pesos y las tablas de esta serie. Las grabaciones, las bibliotecas externas y las dependencias históricas de Capilar se mantienen fuera del paquete.

Para comprobar las huellas locales y recalcular los resultados desde el CSV se necesita Python 3.12 con NumPy. Ejecutar en una copia descomprimida sin desactivar las aserciones.

```bash
python3 -B verificar379.py
python3 -B pruebas382.py
python3 -B metricas382.py
python3 -B probabilidad382.py
python3 -B pares382.py
python3 -B panel382.py
```

Opcionalmente, con Chrome y Playwright para Node, ejecutar `node navegador382.cjs`. Las capturas quedan en el directorio temporal o el definido en SCREENSHOTS.

## Desde el repositorio completo

Partir de los entornos de Ciclos372 y dependencias de simulación previas, además de las matrices y películas históricas de build/ciclos366 y build/ciclos372. Para reconstruir los resultados desde los píxeles se requieren los modelos anteriores. Usar una segunda copia con un directorio build/ciclos378 nuevo. Se recomienda verificar primero los pesos archivados. La recodificación de video, las bibliotecas y la aritmética de distintas plataformas pueden alterar resultados.

```bash
cd Research/Ciclos378
set -e
source ./entorno.sh
mkdir -p "$Y/nube"
"$P" -B -c 'from lector382 import verify; verify()'
"$P" -Bu prueba_luz378.py
"$P" -Bu datos378.py build
"$P" -Bu datos378.py
"$P" -Bu inferir379.py
"$P" -Bu pruebas_red379.py
"$P" -Bu comparar380.py
bash simular378.sh render
bash simular378.sh capture
bash simular378.sh profiles
"$P" -Bu evaluar382.py
"$P" -Bu probabilidad382.py
"$P" -Bu pares382.py
"$P" -Bu pruebas382.py
"$P" -Bu panel382.py
```

El protocolo de [entrenamiento](nube/README.md) se documenta por separado. Para repetir la calibración o reconstruir las matrices en una máquina distinta se debe conservar el sello original para detectar discrepancias. Si las huellas cambian, revisar los valores intermedios en lugar de sobrescribir las pruebas de origen.

Con un video autorizado, la orden local es `"$P" -Bu lector382.py --video "$MOV"` donde MOV contiene su ruta. El lector de ventana completa es retrospectivo y exige observación hasta 9,90 s tras la retirada detectada. El control de calidad heredado para abrir nuevas cifras requiere de 96 a 384 píxeles por eje y al menos 10 fotogramas por segundo. Para evaluar un recorte de forma independiente, consultar [Cortos381.md](Cortos381.md). El detector corto informa sobre la adquisición sin asignar un T90 a un movimiento aislado.

## Definiciones

El registro de cada intento contiene la mano simulada (seed), su clave (key), la huella del archivo (sha), el inicio simulado (start), el detectado (origin) y el tiempo de referencia (T). Los controles dejan T vacío. El indicador valid en el CSV indica que se obtuvo un perfil. Las salidas numéricas auxiliares de filas sin seguimiento se ignoran. Los modelos en inferencia no reciben las etiquetas ni identificadores.

Cada lector informa lado (_side), tiempo interno (_t) y marca de comprobación (_at). Los lados −1, 0 y 1 indican menos de 8 s, lado incierto y al menos 8 s. Un campo de lado vacío corresponde a abstención. Se mantiene la hora de comprobación anterior si se corrige un tiempo heredado, para no convertir una anticipación en acierto. No indica el instante en que se podría emitir una predicción en tiempo real.

En Resultados382.json, valid cuenta cifras emitidas tras cruce, joint cuenta aciertos puntuales y useful acepta también las categorías prolongadas correctas. Un acierto exige error estrictamente menor que 0,5 s y categoría correcta. Los denominadores mantienen las abstenciones. En las tablas de cada lector new_fp se refiere a 334R. El bloque safety conserva las diferencias por archivo frente a cada referencia. Los intervalos de las diferencias usan percentiles de 10.000 remuestreos de manos por serie y estrato. Se conservan juntas las 16 condiciones de cada mano. No interpretar los intentos como sujetos independientes.

Probabilidad382.json incluye la puntuación de Brier de cruce en los perfiles disponibles (menor es mejor), el área ROC entre recuperaciones lentas y detenciones (mayor es mejor) y la cobertura de un intervalo central nominal del 90 % entre recuperaciones lentas. En Curvas382.json las curvas de color se expresan como déficit respecto al reposo. La serie density es masa de probabilidad por intervalo condicional al evento. No usar como medición una predicción de tiempo de un video que el lector rechaza.

## Diagnósticos posteriores a la apertura

Pares382.json compara las cuatro películas de un mismo tejido con la curva programada, interpolando cada red al segundo 9 desde la retirada simulada. Solo entran grupos con cuatro perfiles y soporte temporal común. El resumen de decisiones conserva todos los intentos. En estrés, higher cuenta los pares en los que el modelo asignó mayor probabilidad a la recuperación que a la detención. Es una prueba de ordenación. En uso individual el lector desconoce cómo se vería el otro desenlace.

Para repetir la recodificación del par de estrés con archivos idénticos desde el repositorio completo, ejecutar `bash compresion382.sh render` tras generar el banco. La prueba verifica las huellas de los flujos que recibe el codificador y las de los dos MP4 de CRF 28 frente a los originales. Los demás niveles usan exactamente los mismos flujos. Los archivos temporales se eliminan al finalizar. Se contabilizan los fotogramas decodificados con alguna diferencia y los píxeles que difieren en algún canal, acumulados en el tiempo. La propagación de errores de compresión puede aumentar esa cantidad incluso si la fidelidad disminuye.
