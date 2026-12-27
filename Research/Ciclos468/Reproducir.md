# Reproducir Capilar 468–472

## Lectura y auditoría del paquete

El [panel](Capilar472.html) y el [visor regional](Relojes469.html) funcionan localmente. El paquete incluye pesos, informes, código de esta ronda y las lecturas individuales simuladas. Para revisar todas las versiones y detectar errores por mano, abrir [Comparacion472.csv](Comparacion472.csv). La columna T corresponde al primer fotograma programado que alcanza el 90 %. Un blanco en T indica un control. Una columna de tiempo por versión vacía indica abstención. Los tiempos están en segundos. La razón de cada decisión aparece al final.

Para recalcular los informes a partir de los JSONL desde Research/Ciclos468 se necesitan Python, NumPy y OpenCV. El ZIP incluye las dependencias históricas de este recálculo. Los hashes de archivos históricos ausentes del ZIP solo se verifican con el repositorio completo.

```bash
export PYTHONPATH=../Ciclos444:../Ciclos456:../Ciclos462
python3 -B metricas472.py
python3 -B verificar472.py
python3 -B pruebas472.py
python3 -B panel472.py
```

## Flujo desde los videos en el repositorio completo

Se necesitan los entornos previos, FFmpeg, PyTorch, los lectores y pesos históricos, los metadatos de los bancos anteriores y los registros 462. Mantener las aserciones activas. No se incluyen en el ZIP los MP4 ni las cachés. Las siguientes órdenes trabajan localmente. Consultar [Banco472.md](Banco472.md) para los supuestos del simulador y [Superficie468.md](Superficie468.md) para repetir la auditoría geométrica independiente.

```bash
source ./entorno.sh
mkdir -p "$Z12"
bash simular472.sh render
bash simular472.sh capture
bash simular472.sh profiles
"$P" -B colisiones472.py
"$P" -B mapas468.py cache 472 desarrollo examen replica
"$P" -B mapas468.py map 472 desarrollo examen replica
"$P" -B mapas468.py map 466 desarrollo extra examen replica
"$P" -B optica472.py desarrollo examen replica
"$P" -B preparar472.py desarrollo examen replica
"$P" -B combinar471.py
"$P" -B desarrollo472.py
"$P" -B evaluar472.py
"$P" -B diagnostico470.py
"$P" -B paridad472.py
"$P" -B paridad472.py --verificar
bash extra472.sh
"$P" -B contraste472.py
bash confirmar472.sh
"$P" -B verificar472.py --medir
"$P" -B -m unittest pruebasBanco472 pruebas468 pruebas469 pruebasRed471 pruebas472
"$P" -B panel472.py
node pruebasVisor469.cjs
node pruebasPanel472.cjs
```

Las pruebas web requieren Playwright y Chromium. La ejecución original de paridad usó --inicio y --continuar para adelantar la lectura de archivos individuales mientras se completaba la preparación del lote. El comando lector472.py --video ruta.mp4 reproduce el candidato sellado original, que falló la prueba de seguridad. La variante de investigación 472R se aplica mediante revision472.revised a las observaciones individuales con el mismo formato que la evaluación. No se utiliza para decisiones clínicas. Las reglas se fijaron por separado en [Decisión original](Decision472.md), [Revisión](DecisionRevision472.md) y [Confirmación](DecisionConfirmacion472.md).

## Cálculo y control de versiones

La matriz histórica de [datos470.py](datos470.py) tiene 19 observaciones de 124 variables. Incluye 25 zonas del pulpejo y cuatro testigos, con cambio logarítmico BGR, máscara, transformación afín, traslación y validez. La red usa el registro afín del centro. La malla deformable de 37 zonas tiene su propio reloj. Ambos comparten los píxeles originales. La identidad del caso, el T90 verdadero, el guante, el formato y el estado de las otras copias quedan fuera de la decisión.

La matriz usa manos de 460 y 466. Se apartaron 16 de 96 manos para elegir el punto de entrenamiento de menor pérdida. Las otras 80 aportaron 720 perfiles antes de filtrar disponibilidad y subgrupos. Hay cuatro inicializaciones por variante. La semilla módulo cinco excluye para cada réplica uno de los grupos 0 a 3. El grupo 4 se conserva siempre. Las réplicas se solapan y no representan una validación cruzada completa. La política usó 32 manos adicionales para desarrollo.

[train471.py](train471.py) implementa proyección espacial, convoluciones temporales dilatadas y salidas para evento, detención, tiempo y frontera. Se comparan referencia, perturbación óptica local con penalización por desacuerdo, pérdida específica para episodios largos y ambas. Los experimentos con iluminación reutilizan la mitad del lote para la segunda vista. Se entrenaron 16 redes de 1.300 pasos con lotes de 160. Las 3.328.000 presentaciones incluyen repeticiones. Los puntajes de red no están calibrados como probabilidades clínicas.

[Entrenamiento](nube/entrenar471.py) · [Huellas de matrices](nube/matrices.json) · [Registro de GPU](nube/Nube.json) · [Restauración](nube/Restauracion.json)

Se ejecutaron cuatro tareas con GPU NVIDIA L4 en dos regiones, con un máximo registrado de tres simultáneas. Solo se subieron matrices sintéticas y código de entrenamiento. Se retiraron dos trabajos, un bucket y una cuenta temporal. Se verificaron los 37 servicios y cuatro roles del inventario comparado sin diferencias. El costo estimado con espera fue de 0,1564 USD. La facturación efectiva depende de Google Cloud. Se omitieron credenciales y recursos privados.
