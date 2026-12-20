# Capilar 80 · Banco de vídeos emparejados

El experimento pregunta si cambiar el rebote **después del T90** altera el instante que atribuye un lector al cruce. La verdad de referencia y la retirada del operador proceden del simulador. La prueba se limita a sensibilidad al rebote bajo las hipótesis ópticas y temporales del generador.

## Reproducción

En la raíz del repositorio, con el entorno de simulación local instalado, ejecutar en zsh.

```zsh
cd Research/Frontera77
. ./entorno.sh
PY="../../build/r63/verificar/.venv/bin/python"
"$PY" -Bu ../Autonomia80/banco_video80.py
"$PY" -Bu ../Autonomia80/banco_video80.py --auditar
```

La generación usa cuatro trabajadores y se detiene si existe cualquiera de los dos bancos de destino. Si ya están generados, ejecutar solo la última línea tras cargar el entorno y definir `PY`. Las comprobaciones exigen Python sin `-O`.

## Diseño

Se usa `banco74.series` con cámara `examen` para las semillas 3630001–3630050 y `replica` para 3631001–3631050. Hay 50 manos simuladas distintas por cámara. Los intervalos del T90 programado de los dos positivos de cada sexteto son 1,25–6 s y 6–9,5 s. Se mantienen los dos controles detenidos, el nulo y el activo. La ventana llega a 10 s desde la retirada.

Los manifiestos `build/r80/examen.json` y `build/r80/replica.json` conservan los 300 originales por cámara, en sextetos consecutivos. Al final se añaden únicamente las variantes. Un registro con `paired` señala por esa clave a su original. Cada vídeo se guarda en `build/r80/<cámara>/clips/<key>.mp4`. Los archivos intermedios por semilla se escriben dos veces durante la generación. Usar los manifiestos agregados para el análisis.

- Una recuperación con rebote recibe un par con `mode=completa`, amplitud de rebote cero y duración nominal de 1 s.
- Una recuperación completa recibe un par con `mode=rebote` y los intervalos del generador 72. La amplitud se sortea entre 0,015 y 0,125, la duración entre 0,42 y 2,5 s. El generador NumPy se inicializa con `[semilla, posición en el sexteto desde cero, 8042]`.
- Se conservan intactos los positivos con déficit residual y los controles. Para comparar cobertura y falsos positivos, mantener los denominadores originales. Para el análisis del rebote, comparar diferencias dentro de cada par y agrupar la incertidumbre por mano. Las variantes comparten mano con su original y carecen de independencia estadística.

Se comprueba la igualdad exacta de las señales regionales hasta el T90 y que diverjan después. Se decodifica cada par para exigir igualdad píxel a píxel en todos los fotogramas con tiempo menor o igual al T90. Se comprueba la identidad del resto de parámetros y se recalcula el SHA-256 de cada archivo. La auditoría revisa también las claves, las semillas y los hashes registrados en los manifiestos de vídeo por semilla de los bancos locales 74–79 disponibles. Usar los campos de verdad y emparejamiento solo para evaluación.

## Inventario generado

| Cámara | Manos | Originales | Se añadió rebote | Se retiró rebote | Vídeos |
|---|---:|---:|---:|---:|---:|
| Examen | 50 | 300 | 44 | 34 | 378 |
| Réplica | 50 | 300 | 44 | 26 | 370 |
| Total | 100 | 600 | 88 | 60 | 748 |

Los 600 originales incluyen 200 positivos y 400 controles. Entre los positivos hay 148 pares y 52 casos residuales sin variante. El banco permite comparar la invariancia del resultado frente al rebote en esas 148 recuperaciones. La cifra de 748 incluye repeticiones deliberadas de una misma escena.

La ejecución local verificó la igualdad del prefijo en los 148 pares, la unicidad de los 748 archivos y la ausencia de solapamiento con 17 784 hashes de 2 964 semillas previas disponibles. El inventario previo puede variar entre instalaciones. No se usó ningún modelo para elegir casos.
