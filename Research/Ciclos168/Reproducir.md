# Reproducir y auditar Capilar 168–172

El [panel](Panel.html) abre sin red. El botón de ejemplo busca la primera recuperación con cifra en RGB y abstención en H.264. Si no hay ninguna, abre la primera pareja. Es una selección ilustrativa. La tabla de resultados siempre usa el conjunto completo.

## Verificación sin vídeos ni GPU

Desde la carpeta del informe, usar Python 3.12 con las aserciones activas. No se requieren credenciales. La auditoría revisa huellas y resultados guardados. Las verificaciones desde píxeles y la repetición del entrenamiento se describen más adelante.

```sh
python3.12 -B sello172.py
python3.12 -B auditoria/pruebas.py
python3.12 -B pruebas173.py
python3.12 -B verificar173.py
python3.12 -B relectura173.py
python3.12 -B releer168.py
python3.12 -B auditar168.py
python3.12 -B nube/auditar.py
```

El mensaje «Cumple False» señala un criterio científico incumplido. Un fallo de integridad interrumpe el programa. El dictamen inicial incluye todas las manos originales. El [informe de etapas](r173/Etapas.json) añade las entradas RGB y las perturbaciones de luz.

En una copia se pueden reconstruir las estadísticas y el panel desde las lecturas incluidas.

```sh
python3.12 -B contraste173.py
python3.12 -B fallos173.py
python3.12 -B tablas173.py
python3.12 -B comparacion173.py
python3.12 -B estabilidad173.py
python3.12 -B pares168.py
python3.12 -B prefijo173.py
python3.12 -B diagnostico173.py
python3.12 -B analisis173.py
python3.12 -B panel173.py
```

El ZIP contiene la revisión local en Revision.txt, las redes entrenadas y las lecturas. Se omiten los videos y las dependencias de investigación de ciclos previos. Las rutas relativas hacia otros ciclos requieren el repositorio. La prueba visual adicional usa Node, playwright-core y Google Chrome mediante comprobar.cjs. CHROME permite especificar el ejecutable.

## Lector para una toma local

En el repositorio completo se requieren las redes y políticas históricas, el entorno del simulador con Python, PyTorch, NumPy, OpenCV y FFmpeg con libx264 y libx264rgb. El ejemplo original usa el entorno instalado de Capilar en macOS. Usar --directo solo para una toma de procedencia conocida anterior a la compresión. Reconvertir un MP4 a RGB no recupera información.

```sh
cd Capilar/Research/Ciclos168
. ./entorno.sh
export P="$PWD/../../build/r63/verificar/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
"$P" -B pruebas172.py
"$P" -B lector172.py /ruta/a/video.mp4
"$P" -B lector172.py --directo /ruta/a/Directo.mov
```

Los [ensayos de captura](captura/README.md) requieren las parejas sintéticas de 162. El código de la app en el teléfono se mantiene sin cambios en esta serie.

## Reconstrucción desde los archivos originales

Trabajar en una copia independiente y conservar el sello. El programa evita sobrescribir lecturas. El guion examen.sh pertenece al primer examen y crea el sello una sola vez. Para repetir el análisis hay que apartar las salidas de evaluación en la copia, manteniendo pesos, políticas y archivos de diseño.

1. Preparar los [bancos](simulador/README.md) y los [retos](reto/README.md) de esta serie. La convención de carpetas es build/ciclos168.
2. Para el desarrollo, dominios168.py necesita las parejas de 150, 156 y 162, y el histórico de historial165.py del ciclo 162. La [guía de GPU](nube/README.md) describe la entrada y los costes. Los pesos instalados bastan para la inferencia. Un entrenamiento nuevo puede generar pesos distintos y requiere otro examen.
3. La extracción de bordes espera los 2.112 registros brutos de las tres pruebas y del ensayo RGB. Lanzar ejecutar173.py con rgb0 en un proceso aparte. La prueba de regresión requiere los archivos históricos del 161 y 167.

```sh
(cd reto && . ./entorno.sh && cd .. && "$P" -B codec168.py)
"$P" -B extra168.py
"$P" -B explorar168.py
"$P" -B ejecutar173.py 173 deriva173 estres173 final
"$P" -B ejecutar173.py rgb0
"$P" -B intervencion168.py
"$P" -B estres172.py
"$P" -B repetir173.py
"$P" -B releer168.py --videos
"$P" -B trazas168.py
```

Ejecutar por último la reconstrucción de estadísticas y las verificaciones de la primera sección. Por la dependencia de unas entradas anteriores, una reconstrucción completa exige también las matrices y las políticas de esas series.
