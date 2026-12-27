# Reproducir Capilar 504–508

## Informe y evaluación portátil

Abrir [Capilar508.html](Capilar508.html) en un navegador local. Incluye las tres codificaciones de cada caso. Los filtros del resumen conservan los controles de las manos seleccionadas. La tabla de repetibilidad de una toma siempre enseña las tres codificaciones.

Para regenerar el informe desde el ZIP, entrar en `Research/Ciclos504`. El entorno de referencia usa Python 3.12, NumPy, OpenCV y PyTorch sobre CPU. No desactivar las aserciones.

```bash
export PYTHONPATH=../Ciclos498:../Ciclos492:../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474:../Ciclos480:../Ciclos486
python3 -B evaluar508.py --recalcular --red
python3 -B auditoriaFinal508.py
python3 -B diagnostico508.py
python3 -B panel508.py
python3 -B -m unittest pruebasMemoria504 pruebas505 pruebasFreno506 pruebas508
```

La opción `--red` comprueba la inferencia de 494, 500 y 505 en las matrices archivadas. Compara también las curvas de los cuatro prefijos, los motivos de decisión de 508 y el lado de todos los lectores y variantes. Exige una discrepancia numérica máxima menor que 0,0001 en las cantidades comprobadas. Omitir esa opción reevalúa la política y métricas sobre las salidas archivadas. Los sellos SHA-256 permiten comprobar integridad local y no acreditan una fecha ante terceros.

Las películas, el banco intermedio histórico, los entornos de desarrollo y la configuración de nube se mantienen fuera del paquete. El archivo de evaluación incluye observaciones y predicciones sintéticas, identificadores simulados, hash de cada película y etiquetas. Se incluyen los pesos de las redes. La repetición de estas pruebas no crea recursos de pago.

## Proyecto completo

Desde `Research/Ciclos504`, con los entornos históricos disponibles, esta es la lectura experimental de una película individual.

```bash
source ./entorno.sh
"$P" -B lector508.py --video /ruta/a/toma.mp4
```

Para reconstruir el banco se requiere el proyecto completo con las cachés y los modelos previos. Usar una copia limpia, sin otro proceso escribiendo en el mismo banco. Los nombres de las etapas mantienen la numeración de su ciclo de origen. La recompresión puede variar con la versión de FFmpeg.

```bash
source ./entorno.sh
mkdir -p "$Z18"
bash simular508.sh render
"$P" -B auditar508.py
bash simular508.sh capture
bash simular508.sh profiles > "$Z18/profiles.log"
bash lotes508.sh
"$P" -B preparar508.py base
"$P" -B preparar508.py red
"$P" -B secuencias505.py
"$P" -B evaluar508.py --red
"$P" -B paridad508.py
"$P" -B auditoriaFinal508.py
"$P" -B diagnostico508.py
"$P" -B panel508.py
"$P" -B -m unittest pruebasBanco508 pruebasMemoria504 pruebas505 pruebasFreno506 pruebas508
```

La calibración exploratoria se reconstruye por separado con `secuencias505.py --historia`, `secuencias505.py` y `desarrollo507.py`. Se necesitan las cachés 486, 492 y 498. El lector distribuido carga el umbral fijo, sin recalibrar. El entrenamiento en GPU se describe en [Red505.md](Red505.md). El banco de examen 508 queda consumido para esta comparación.

## Lectura de los resultados

* [Resultados508.json](Resultados508.json) incluye grupos, criterios de adopción, remuestreo por mano y comparaciones al desactivar componentes. En `hands`, los campos `useful1`, `useful2` y `useful3` cuentan manos con al menos uno, dos y tres aciertos entre las codificaciones.
* [Revision508.csv](Revision508.csv) enumera las diferencias y los errores conservados. [Comparacion508.csv](Comparacion508.csv) permite revisar todos los archivos.
* [Diagnostico508.json](Diagnostico508.json) cuantifica la pérdida de cobertura en cada paso y contrasta las recuperaciones con su gemelo detenido. En `twins.order` cada valor es la proporción de pares válidos donde el índice de recuperación eventual de la película completa supera al de su gemela, con medio punto por empate. El orden de columnas consta al inicio. Cada intervalo se estima con 10.000 remuestreos de manos por serie. Es una comprobación secundaria que requiere ambas películas y no interviene en el lector.
