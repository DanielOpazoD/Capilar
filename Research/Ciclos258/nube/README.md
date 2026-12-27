# Capilar 258 · Redes ante movimiento y cambio de T90

Estos resultados describen el comportamiento del reloj en la selección sintética 143. El [protocolo y las hipótesis](Protocolo.md) quedaron fijados en ffebdee antes de recibir los pesos. La selección de los pasos usa esta misma cohorte. El ensayo externo debe mantenerse separado.

## Movimiento en 96 manos

Cada mano aporta dos comparaciones pareadas con y sin variación de luz. Las 192 recuperaciones tienen un T90 de 6 a menos de 8 s. Cada una está acompañada por su control correspondiente. El desplazamiento mide el cambio de la fecha al activar el movimiento, con la misma recuperación. El signo positivo indica que el reloj se retrasa. El error absoluto medio compara la fecha con la verdad simulada. Los aciertos requieren menos de 0,5 s de error.

| Familia | Desplazamiento absoluto (s) | Con signo (s) | P95 absoluto (s) | Error medio en movimiento (s) | Aciertos / 192 | Controles altos / 192 | Nuevos al mover | Retirados al mover |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 · Base | 0,407 | -0,192 | 1,150 | 0,487 | 125 | 2 | 2 | 0 |
| 1 · Consistencia | 0,321 | -0,163 | 0,910 | 0,449 | 127 | 4 | 4 | 0 |
| 2 · Regional | 0,389 | -0,154 | 1,111 | 0,467 | 121 | 1 | 1 | 0 |
| 3 · Combinada | 0,367 | -0,134 | 1,009 | 0,456 | 126 | 1 | 1 | 0 |

Un control alto recibe una probabilidad bruta de cruce mayor de 0,90. Las últimas dos columnas comparan la identidad de cada control con y sin movimiento dentro de su familia. La decisión de emitir una cifra pertenece al lector posterior.

### Contrastes factoriales

Se muestran diferencias pareadas e intervalos de remuestreo del 95 % en segundos. Una diferencia negativa indica menor desplazamiento o menor error.

| Factor | Desplazamiento absoluto | Error en movimiento |
|---|---:|---:|
| Consistencia | -0,054 [-0,085 a -0,027] | -0,024 [-0,051 a 0,002] |
| Regional | 0,014 [-0,009 a 0,039] | -0,006 [-0,033 a 0,019] |
| Interacción | 0,064 [0,031 a 0,100] | 0,026 [-0,019 a 0,075] |
| Combinada frente a base | -0,040 [-0,079 a -0,001] | -0,031 [-0,068 a 0,006] |

## Sensibilidad a cambios reales del tiempo simulado

En otras 95 manos, la fecha cambia entre dos recuperaciones, ambas con y sin rebote. Hay 190 contrastes. El cambio objetivo medio es de 4,117 s. La fracción recuperada divide el cambio medio previsto por el cambio medio objetivo. La última columna mide cuánto cambia la predicción al introducir un rebote que deja intacto el T90.

| Familia | Orden correcto / 190 | Fracción recuperada | Error absoluto del cambio (s) | Desplazamiento por rebote (s) |
|---|---:|---:|---:|---:|
| 0 · Base | 186 | 80,1 % | 1,315 | 0,168 |
| 1 · Consistencia | 185 | 71,9 % | 1,464 | 0,147 |
| 2 · Regional | 184 | 77,6 % | 1,315 | 0,140 |
| 3 · Combinada | 187 | 73,5 % | 1,394 | 0,135 |

## Atribución regional

Promedio del valor absoluto de la contribución de cada bloque a la fecha, en segundos. Al tomar valores absolutos se pierden las cancelaciones. Solo las contribuciones con signo suman el cambio total. Los perfiles híbridos sirven para investigar la dependencia del modelo.

| Familia | Núcleo de 5 zonas | Periferia de 8 zonas | Referencias |
|---|---:|---:|---:|
| 0 · Base | 0,157 | 0,252 | 0,306 |
| 1 · Consistencia | 0,113 | 0,189 | 0,236 |
| 2 · Regional | 0,138 | 0,251 | 0,308 |
| 3 · Combinada | 0,119 | 0,240 | 0,292 |

## Selección completa

Hay 862 cruces y 1.053 controles, incluidos 284 que terminan entre 89 y menos de 90 % de recuperación. La puntuación de Brier mide el error cuadrático medio de la probabilidad de cruce sobre las 1.915 tomas.

| Familia | Aciertos / 862 | Error medio (s) | Cruces altos | Aciertos altos | Controles altos | De ellos, 89–90 % | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 · Base | 441 | 0,782 | 304 | 216 | 8 | 4 | 0,146 |
| 1 · Consistencia | 404 | 0,791 | 338 | 214 | 11 | 7 | 0,145 |
| 2 · Regional | 434 | 0,766 | 258 | 168 | 8 | 3 | 0,146 |
| 3 · Combinada | 434 | 0,789 | 254 | 177 | 3 | 1 | 0,142 |

## Lectura de los resultados

La pérdida de consistencia estabilizó el reloj ante el movimiento. El efecto sobre el error frente al T90 verdadero fue más pequeño y su intervalo incluye cero. Además, el reloj recuperó menos de la diferencia real entre fechas. Esa compresión de los tiempos explica por qué conviene examinar tanto la estabilidad como la capacidad de distinguir recuperaciones.

En las cuatro familias, la mayor atribución absoluta correspondió a las referencias, seguida por la periferia y el núcleo. Una siguiente prueba útil sería mantener las señales de las trece zonas y estimar por separado cuándo cambia el tejido que sirve de referencia. Habría que comprobarlo en manos independientes y preservar la respuesta ante cambios reales del T90.

### Cambios por identidad frente a la familia 0

Después de revisar los recuentos se efectuó una [comparación exploratoria](Transiciones.json) de qué tomas entran y salen. Se usó el mismo umbral bruto de probabilidad mayor de 0,90. Los aciertos altos también deben tener error inferior a 0,5 s.

| Familia | Controles altos retirados | Controles altos nuevos | Aciertos altos perdidos | Aciertos altos nuevos |
|---|---:|---:|---:|---:|
| 1 · Consistencia | 2 | 5 | 36 | 34 |
| 2 · Regional | 1 | 1 | 60 | 12 |
| 3 · Combinada | 5 | 0 | 50 | 11 |

La rama regional mantiene el recuento pero introduce un control nuevo. La combinada suprime cinco de los ocho controles altos de la base y conserva tres. También pierde más aciertos altos de los que añade. La exploraría como verificación auxiliar de una fecha propuesta por otro reloj. El balance observado impide recomendar su sustitución directa como estrategia para ampliar la cobertura.

## Cómputo y trazabilidad

Se completaron 25600 pasos en ocho redes, con 4 GPU NVIDIA L4 simultáneas durante 105,8 s. Cada paso usa 96 tomas y 24 vistas adicionales. El total fue de 2457600 presentaciones primarias y 614400 vistas desplazadas adicionales. Son reutilizaciones de los 5.709 perfiles, sin incrementar el tamaño de la muestra independiente.

El coste de cómputo y construcción estimado por tiempo registrado fue de USD 0,350524. Contando la espera del cliente fue de USD 0,476951. La estimación acumulada desde 77 es de USD 28,090979 de un límite de USD 100. Las estimaciones usan las tasas registradas y no sustituyen la factura ni verifican cómo se imputan los créditos, el almacenamiento residual, el tráfico o los registros.

[Informe de ejecución](Nube.json) · [Cierre de recursos](Cierre.json) · [Pérdidas por red](Entrenamiento.json) · [Verificación CPU](CPU.json) · [Contrastes](Estres.json)

Se retiraron los dos trabajos, los dos depósitos, el repositorio de imágenes y las dos cuentas de servicio temporales. La verificación posterior encontró los mismos 37 servicios activos y las mismas cuatro asignaciones no condicionales a cuentas de servicio que antes del piloto.

## Interfaz e inspección

El [lector](../inferir258.py) acepta perfiles finitos de forma `[n,38,92]`. La función `detalle(x)` devuelve `[n,4,158]`, una distribución media de las dos semillas por familia. La función `individuos(x)` separa las ocho redes e `infer(x)` conserva las primeras 156 salidas de cada familia.

| Índices desde cero | Salida |
|---|---|
| 0–37 | Probabilidad de cruce en intervalos con centros de 0,375 + 0,25 × índice en segundos |
| 38 | Probabilidad de ausencia de cruce |
| 39 y 40 | Probabilidad conjunta de cruce y error inferior a 0,5 y 1 s |
| 41 | Probabilidad conjunta de ausencia de cruce y detención |
| 42–155 | Cuantiles 0,1, 0,5 y 0,9 del déficit por ventana |
| 156 | Probabilidad conjunta de cruce y meseta al cierre |
| 157 | Sensibilidad prevista a la variación de verde de ±0,12 en cuatro veces el logaritmo de la intensidad relativa |

El primer comando verifica los archivos con la biblioteca estándar de Python y las aserciones activadas. Requiere esta carpeta y los módulos train258.py e inferir258.py en el directorio superior. El segundo ejecuta las pruebas unitarias con NumPy y PyTorch.

```sh
python -I -S -B auditar.py
python -B pruebas258.py
```

Para el recálculo local con los históricos, ejecutar desde esta carpeta. El error máximo entre las pérdidas del paso seleccionado en L4 y su recálculo en CPU fue de 0,00001403.

```sh
BASE=../../../build
python -B preparar258.py --historico "$BASE/ciclos252/nube/banco252.npz" --celdas "$BASE/ciclos186" --destino banco258.npz
python -B manos258.py --build "$BASE"
python -B comprobar.py --banco banco258.npz
python -B estres.py --banco banco258.npz
python -B transiciones258.py --banco banco258.npz
```

El archivo de entrenamiento y los campos históricos quedan fuera del repositorio. La reconstrucción debe coincidir con la huella registrada. La compresión ZIP de otra versión de NumPy puede diferir aunque las matrices coincidan. El [entrenamiento](entrenar258.py) requiere una GPU y un entorno de Cloud Run configurado para los dos grupos de dos tareas. Los archivos de auditoría no otorgan acceso a recursos de nube.
