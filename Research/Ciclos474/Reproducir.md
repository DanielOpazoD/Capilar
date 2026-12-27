# Reproducción de Capilar 474–478

El [panel](Capilar478.html) y el [visor de contacto](Contacto474.html) funcionan sin red. El paquete contiene las fuentes de esta ronda, los pesos, las lecturas sintéticas y las dependencias de los cálculos agregados. No contiene las películas completas, las credenciales, los modelos históricos ni los entornos de simulación.

## Recálculo desde las observaciones exportadas

En Research/Ciclos474, con Python, NumPy y OpenCV, ejecutar sin desactivar las aserciones.

```bash
export PYTHONPATH=../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468
python3 -B metricas478.py
python3 -B verificar478.py
python3 -B pruebas478.py
python3 -B panel478.py
```

[Evaluacion478.jsonl](Evaluacion478.jsonl) contiene los 432 archivos primarios y [Extra478.jsonl](Extra478.jsonl) los 216 de confirmación. [Comparacion478.csv](Comparacion478.csv) reúne los 648 archivos con sus resultados individuales. Una T vacía es un control. En las columnas de tiempos de cada lector, un blanco indica abstención. La referencia T es el primer cruce simulado en segundos. Prolongado vale uno cuando la clasificación ≥8 s fue correcta. FP y Lado se contabilizan por separado. Las dos versiones del lector tienen [sellos](Sello478.json) [separados](SelloRevision478.sha256).

## Ensayo completo dentro del repositorio

Se requieren las dependencias y cachés históricas de 460, 466 y 472, FFmpeg, los entornos locales de investigación y los pesos. No se requiere activar servicios de pago para repetir la inferencia. La versión exacta del codificador puede cambiar la frecuencia de colisiones. Usar un entorno nuevo si cambia el generador.

```bash
source ./entorno.sh
mkdir -p "$Z13"
bash simular478.sh render
bash simular478.sh capture
bash simular478.sh profiles
"$P" -B auditar478.py
"$P" -B colisiones478.py
"$P" -B mapas474.py cache 478 desarrollo examen replica
"$P" -B mapas474.py map 478 desarrollo examen replica
"$P" -B lote474.py 478 desarrollo examen replica
"$P" -B optica478.py desarrollo examen replica
"$P" -B preparar478.py desarrollo examen replica
for tag in desarrollo examen replica; do "$P" -B combinar477.py "$tag"; done
"$P" -B combinar477.py dev
"$P" -B desarrollo478.py
"$P" -B evaluar478.py
"$P" -B diagnostico476.py
"$P" -B paridad478.py
"$P" -B paridad478.py --verificar
bash extra478.sh
"$P" -B verificar478.py --medir
"$P" -B paridad478r.py
"$P" -B panel478.py
"$P" -B -m unittest pruebasContacto474 pruebas475 pruebas477 pruebasBanco478 pruebas478
node pruebasVisorContacto474.cjs
node pruebasPanel478.cjs
```

En la ejecución original se solaparon fases por partición. paridad478.py se dividió en --inicio y --continuar antes de verificar. Se comprobó la coincidencia con la lectura desde 32 MP4 del ensayo y 10 de confirmación, incluidos los cambios de la revisión. Las pruebas web requieren Chromium y Playwright. El lector individual experimental se ejecuta con `"$P" -B lector478r.py --video ruta.mp4` desde el repositorio completo. La lectura es retrospectiva y no se integra en la app.

## Entrenamiento y recursos

[Datos](nube/matrices.json) · [Ejecución](nube/Nube.json) · [Restauración](nube/Restauracion.json)

Se usaron 1.944 secuencias de 216 manos históricas, separadas por mano en 1.611 secuencias para entrenar y 333 para seleccionar el paso de mejor pérdida. La matriz tiene 19 observaciones de 124 variables. Las etiquetas incluyen el T90, la curva de recuperación y 25 objetivos de daño local. El daño compara las últimas ocho observaciones de cada región con la misma escena RGB mediante diferencia cromática absoluta media dividida por 0,035, acotada a uno. Solo sirve como referencia de entrenamiento y auditoría. Puede reflejar también diferencias de registro. La inferencia no recibe la pareja RGB.

Se entrenaron cuatro variantes con cuatro réplicas cada una. La referencia usa pares de recuperación y control. La segunda añade una penalización por ordenar mal el par y por falsas recuperaciones. La tercera estira el eje temporal hasta un 30 % aplicando la misma transformación a ambos miembros. La cuarta combina ambos mecanismos. La dilatación interpola características históricas. No simula una nueva adquisición óptica. Cada réplica excluye un subconjunto distinto por mano, y los conjuntos se solapan. La salida de daño estima una media regional que no equivale a confianza clínica.

[Preparación](datos476.py) · [Objetivo y modelo](train477.py) · [Tarea GPU](nube/entrenar477.py)

Google Cloud Run ejecutó cuatro tareas NVIDIA L4 con un pico medido de dos tareas de entrenamiento simultáneas. Cada red completó 1.250 pasos en lotes de 160. Las 3.200.000 presentaciones incluyen repeticiones. Solo se subieron matrices sintéticas y código. El costo técnico estimado con espera fue de 0,1621 USD, pendiente de la facturación efectiva de Google. Se retiraron dos trabajos, una cuenta y un bucket temporales. El inventario de 37 servicios y cuatro roles quedó sin diferencias.
