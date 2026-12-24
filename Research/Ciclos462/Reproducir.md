# Capilar 462–466 · Reproducción

## Lectura de los resultados

El [panel](Capilar466.html), el [visor del centro](Centro466.html) y el [experimento óptico](Identidad463.html) funcionan localmente. El archivo descargable contiene los módulos de la ronda, pesos, agregados, lecturas sintéticas y dos módulos históricos de métricas. Omite las películas completas y el entorno de simulación de las versiones anteriores. Los cuadros del visor son datos sintéticos. La serie extra se informa por separado.

Para regenerar la comparación principal en el ZIP, entrar en Research/Ciclos462 con Python 3.12 y NumPy. Las pruebas del paquete comprueban los hashes de los archivos presentes en él. La verificación encadenada del lector requiere el repositorio completo.

```bash
PYTHONPATH=../Ciclos444:../Ciclos456 python3 -B metricas466.py
PYTHONPATH=../Ciclos444:../Ciclos456 python3 -B resumen466.py
PYTHONPATH=../Ciclos444:../Ciclos456 python3 -B pruebas466.py
python3 -B panel466.py
```

## Reproducción completa local

Se necesitan los modelos históricos y los [entornos de 456–460](../Ciclos456/Reproducir.md) con sus perfiles y el archivo de entrenamiento de 458. Se usan las versiones selladas de los pesos de 464. Ningún comando de esta sección activa servicios de pago. Ejecutar en Research/Ciclos462 sin desactivar aserciones.

```bash
source ./entorno.sh
mkdir -p "$Z11/nube"
CAP_RENDER=7 bash simular466.sh render
CAP_CPU=7 CAP_COLOR=2 bash simular466.sh capture
bash simular466.sh profiles
"$P" -B colisiones466.py
"$P" -B preparar466.py desarrollo examen replica
"$P" -B optica466.py desarrollo examen replica
"$P" -B mapas462.py cache 466 desarrollo examen replica
"$P" -B mapas462.py map 466 desarrollo examen replica
"$P" -B evaluar466.py
"$P" -B diagnostico464.py
"$P" -B paridad466.py
"$P" -B paridad466.py --verificar
bash extra466.sh
"$P" -B contraste466.py
"$P" -B resumen466.py
"$P" -B -m unittest pruebasBanco466 pruebas462 pruebas463 pruebas466
"$P" -B visor466.py
"$P" -B panel466.py
node pruebasVisor466.cjs
node pruebasPanel463.cjs
node pruebasPanel466.cjs
```

Para las pruebas geométricas, de reposo y del visor se requieren los cálculos previos de [Centro462.md](Centro462.md) y [Reposo463.md](Reposo463.md), incluidas las coordenadas de verdad462.sh y los mapas de 460. Para reproducir la selección en desarrollo, con esos mapas y los de 466, ejecutar combinar465.py seguido de desarrollo465.py. Las pruebas de interfaz requieren Playwright y Chromium compatibles. En esta ejecución, la paridad individual se procesó en dos pasos con --inicio y --continuar. Se probaron 31 archivos, incluidas las seis abstenciones técnicas y la ampliación. La discrepancia temporal máxima fue inferior a una millonésima de segundo.

## Entrenamiento

[Conjunto histórico](nube/matrices.json) · [Cómputo](nube/Nube.json) · [Restauración](nube/Restauracion.json)

La entrada de la red conserva 38 observaciones de 124 variables. datos464.py añade al banco histórico 432 tomas de 48 manos de 460, separando las copias de cada mano como grupo indivisible. Las 304 manos incluyen las de los bancos 400, 418, 424, 430 y 454. Se prepararon 3.956 secuencias de entrenamiento y 892 de verificación, con filtros de validez y exclusión de uno de cuatro bancos por red. La calibración y selección de umbrales de 465 usaron 32 manos distintas de esas 48 y de las 48 de examen y réplica 466.

La red aprende tanto el T90 como la distorsión de contraste, el borrado hasta medio segundo después del cruce y la semejanza de la señal final de dos escenarios incompatibles. La última etiqueta compara el déficit central de una llegada y su control detenido de la misma mano y formato. Se usa únicamente al entrenar. El modelo recibe una sola secuencia al inferir. Los cuatro grupos incluyen base, reconstrucción, margen entre llegada y detención, y combinación. Se eligió el punto de entrenamiento de menor pérdida de verificación en cada réplica. Las puntuaciones no son probabilidades clínicas calibradas.

train464.py y nube/entrenar464.py definen los modelos y tareas. Se ejecutaron 16 redes de 1.800 pasos con lotes de 160 en cuatro GPU NVIDIA L4 de Cloud Run en us-east4 y us-central1. Las 4.608.000 presentaciones incluyen repeticiones. En Google Cloud se procesaron matrices sintéticas. El banco, los estudios de geometría y los vídeos se procesaron localmente. El coste de la ronda se estima en USD 0,1495 incluyendo espera. Sumado a la estimación anterior de USD 37,07 da aproximadamente USD 37,22. No se conciliaron facturas o créditos. Al finalizar se eliminaron los dos trabajos, el bucket y la cuenta temporal. No quedaron diferencias de servicios ni roles. Los hashes permiten controlar cambios de contenido, sin acreditar externamente una fecha.

## Estudio externo

Para un MP4 local, ejecutar `"$P" -B lector466.py --video "$VIDEO_LOCAL"`. recepcion466.py mantiene el protocolo de [456–460](../Ciclos456/Reproducir.md) y agrega la predicción 466. Guarda resultados individuales antes de abrir referencias. No mezclar T95, observación visual o material descartado sin referencia con T90. Las grabaciones deben contar con autorización y permanecer fuera de Git y de los datos de entrenamiento. El estudio con material externo sigue pendiente.
