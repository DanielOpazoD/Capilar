# Reproducir Capilar 510–514

## Informe y evaluación portátil

Abrir [Capilar514.html](Capilar514.html) en un navegador local. Incluye las tres codificaciones de cada caso. Los filtros del resumen conservan los controles de las manos seleccionadas. La tabla de repetibilidad de una toma siempre enseña las tres codificaciones.

Para regenerar el informe desde el ZIP, entrar en `Research/Ciclos510`. El entorno de referencia usa Python 3.12, NumPy, OpenCV y PyTorch sobre CPU. No desactivar las aserciones.

```bash
export PYTHONPATH=../Ciclos504:../Ciclos498:../Ciclos492:../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474:../Ciclos480:../Ciclos486
python3 -B evaluar514.py --recalcular --red
python3 -B auditoriaFinal514.py
python3 -B diagnostico514.py
python3 -B sensibilidad514.py
python3 -B panel514.py
python3 -B -m unittest pruebasInstante510 pruebas511 pruebas512 pruebasRevision513 pruebas514
```

La opción `--red` comprueba la inferencia de 494, 500 y 512 en las matrices archivadas. Compara también las curvas de los cuatro prefijos, los motivos de decisión de 514 y el lado de todos los lectores y variantes. Exige una discrepancia numérica máxima menor que 0,0001 en las cantidades comprobadas. Omitir esa opción reevalúa la política y métricas sobre las salidas archivadas. Los sellos SHA-256 permiten comprobar integridad local y no acreditan una fecha ante terceros.

Las películas, el banco intermedio histórico, los entornos de desarrollo y la configuración de nube se mantienen fuera del paquete. El archivo de evaluación incluye observaciones y predicciones sintéticas, identificadores simulados, hash de cada película y etiquetas. Se incluyen los pesos de las redes. La repetición de estas pruebas no crea recursos de pago.

## Proyecto completo

Desde `Research/Ciclos510`, con los entornos históricos disponibles, esta es la lectura experimental de una película individual.

```bash
source ./entorno.sh
"$P" -B lector514.py --video /ruta/a/toma.mp4
```

Para reconstruir el banco se requiere el proyecto completo con las cachés y los modelos previos. Usar una copia limpia, sin otro proceso escribiendo en el mismo banco. Los nombres de las etapas mantienen la numeración de su ciclo de origen. La recompresión puede variar con la versión de FFmpeg.

```bash
source ./entorno.sh
mkdir -p "$Z19"
bash simular514.sh render
"$P" -B auditar514.py
bash simular514.sh capture
bash simular514.sh profiles > "$Z19/profiles.log"
bash lotes514.sh
"$P" -B preparar514.py base
"$P" -B preparar514.py red
"$P" -B series514.py
"$P" -B evaluar514.py --red
"$P" -B paridad514.py
"$P" -B auditoriaFinal514.py
"$P" -B diagnostico514.py
"$P" -B sensibilidad514.py
"$P" -B panel514.py
"$P" -B -m unittest pruebasBanco514 pruebasInstante510 pruebas511 pruebas512 pruebasRevision513 pruebas514
```

El análisis de desarrollo se reproduce con `series514.py --historia` y `desarrollo514.py` sobre las cachés 486 a 510. Usar una copia aparte para conservar intacto el sello. El entrenamiento se describe en [Red512.md](Red512.md). El diagnóstico calcula también las salidas anteriores de 505 y 508 sobre estas mismas señales. El examen 514 ya se utilizó para esta comparación.

## Lectura de los resultados

* [Resultados514.json](Resultados514.json) incluye grupos, criterios de adopción, remuestreo por mano y comparaciones al desactivar componentes. En `hands`, los campos `useful1`, `useful2` y `useful3` cuentan manos con al menos uno, dos y tres aciertos entre las codificaciones.
* [Revision514.csv](Revision514.csv) enumera las diferencias y los errores conservados. [Comparacion514.csv](Comparacion514.csv) permite revisar todos los archivos.
* [Diagnostico514.json](Diagnostico514.json) cuantifica la pérdida de cobertura en cada paso y contrasta las recuperaciones con su gemelo detenido. En `twins.order` cada valor es la proporción de pares válidos donde el índice de recuperación eventual de la película completa supera al de su gemela, con medio punto por empate. El orden de columnas consta al inicio. Cada intervalo se estima con 10.000 remuestreos de manos por serie. Es una comprobación secundaria que requiere ambas películas y no interviene en el lector.

## Segunda cohorte

El paquete incluye [el plan separado de 514R](Plan514R.md). Las pruebas primarias se conservan exactamente como se evaluaron. La siguiente orden lee las señales archivadas de las 24 manos adicionales y calcula solo la política independiente sin revisión de cifras.

```bash
python3 -B evaluar514r.py
```

Para volver a generar esta segunda cohorte desde el proyecto completo, después de cargar el entorno indicado arriba, ejecutar las siguientes órdenes.

```bash
CAP_RENDER=8 bash simular514r.sh render examen replica extra
"$P" -B extraer514r.py
"$P" -B evaluar514r.py --extraer
```

Para las dos cohortes se comprueba la separación de identificadores y huellas de los videos. El motor procesa cada película de la réplica por separado, desde sus señales previas al cálculo final. Los resúmenes distinguen archivos de manos.

Para analizar una toma en el proyecto completo con la variante que preserva las respuestas de 496, usar `"$P" -B lector514r.py --video /ruta/a/toma.mp4`. La salida distingue el lector de referencia y el experimental.
