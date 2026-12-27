# Reproducir Capilar 498–502

## Descarga autónoma

Abrir [Capilar502.html](Capilar502.html). Los filtros seleccionan manos y sus controles gemelos. El explorador contiene las curvas locales y los motivos de cada decisión. No requiere internet.

Para reconstruir la comparación entrar en `Research/Ciclos498` dentro de la descarga. El entorno de referencia usa Python 3.12, NumPy, OpenCV y PyTorch en CPU. No desactivar las aserciones.

```bash
export PYTHONPATH=../Ciclos492:../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474:../Ciclos480:../Ciclos486
python3 -B evaluar502.py --recalcular --red
python3 -B auditoriaFinal502.py
python3 -B errores499.py
python3 -B panel502.py
python3 -B separacion502.py
python3 -B -m unittest pruebasResidual498 pruebasContrastes501 pruebas502
```

La opción `--red` vuelve a ejecutar las redes 494 y 500 sobre las secuencias incluidas. El recálculo solo de decisiones y métricas se obtiene omitiendo esa opción. La comparación de redes usa tolerancia numérica de 0,0001 y comprueba todas las decisiones de lado. Las señales del lector anterior están congeladas en Evaluacion502.jsonl y Entradas502.npz. Las huellas SHA-256 son comprobaciones de integridad local. No certifican ante terceros el momento de la congelación.

La descarga contiene las dependencias para reproducir los informes, los datos de evaluación derivados y los pesos. Para leer un nuevo video o regenerar desde cero los bancos se requiere el proyecto completo y las dependencias históricas. No se incluyen las películas, el banco intermedio de entrenamiento, credenciales ni configuraciones de facturación.

## En el repositorio de investigación completo

Desde `Research/Ciclos498`, con el entorno configurado, se puede analizar un video compatible con la cadena de lectura anterior. Es un prototipo de investigación.

```bash
source ./entorno.sh
"$P" -B lector502.py --video /ruta/a/toma.mp4
```

Para repetir la simulación se recomienda una copia de trabajo limpia con las cachés previas disponibles. Los nombres de las etapas conservan el ciclo en que se crearon. No ejecutar sobre un banco en curso.

```bash
source ./entorno.sh
mkdir -p "$Z17"
bash simular502.sh render
bash simular502.sh capture
bash simular502.sh profiles > "$Z17/profiles.log"
bash lotes502.sh
"$P" -B preparar502.py base
"$P" -B preparar502.py red
"$P" -B evaluar502.py
"$P" -B paridad502.py
"$P" -B auditoriaFinal502.py
"$P" -B panel502.py
"$P" -B -m unittest pruebasResidual498 pruebasBanco502 pruebasContrastes501 pruebas502
```

El generador puede variar según la versión de FFmpeg y los códecs locales. Confirmar los hashes y las colisiones antes de comparar. Para el factorial histórico se usa `bash simular501.sh` y luego `bash simular501.sh --measure`. Las corridas históricas y nuevas permanecen separadas. La reconstrucción de matrices de entrenamiento se describe en [Red500.md](Red500.md) y requiere las cachés 490 y 496. El entrenamiento remoto ya se ejecutó. La reproducción con los pesos archivados no crea recursos ni cargos en la nube.
