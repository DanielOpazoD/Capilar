# Capilar 265 · Distinguir desenlaces tras un inicio idéntico

El [protocolo](Protocolo.md) se fijó en 526eb96 antes de recibir los pesos. Son resultados internos sobre perfiles sintéticos de 143. Esta misma cohorte se usa para elegir el paso del reloj. La cifra de controles con predicción alta corresponde a esta etapa, previa a la regla final de admisión de la aplicación.

## 212 parejas de 60 manos

En cada pareja, el positivo alcanza el 90 % y su control se detiene entre el 88 y el 89,99 %. Las primeras 20 ventanas observadas coinciden exactamente. El orden es correcto cuando el positivo recibe mayor probabilidad de cruce. La ventaja es esa diferencia media de probabilidades, con signo. Un Brier más bajo representa menor error cuadrático medio. Se llama alto a un resultado de probabilidad mayor de 0,90. Para identificar explícitamente los dos desenlaces deben ser altas la probabilidad de cruce del positivo y la de detención del control.

### Verificador tardío aislado

| Familia | Orden correcto | Ventaja | Brier | Cruces altos | Controles altos | Ambos explícitos |
|---|---:|---:|---:|---:|---:|---:|
| 0 · General | 202 | 0,398 | 0,161 | 65 | 5 | 9 |
| 1 · Prefijo | 200 | 0,433 | 0,154 | 70 | 8 | 23 |
| 2 · Óptica | 191 | 0,383 | 0,163 | 66 | 5 | 8 |
| 3 · Combinada | 197 | 0,409 | 0,159 | 62 | 7 | 23 |

### Mezcla del reloj y el verificador

| Familia | Orden correcto | Ventaja | Brier | Cruces altos | Controles altos | Ambos explícitos |
|---|---:|---:|---:|---:|---:|---:|
| Reloj basal | 195 | 0,420 | 0,145 | 66 | 3 | 23 |
| 0 · General | 199 | 0,432 | 0,141 | 65 | 1 | 23 |
| 1 · Prefijo | 199 | 0,443 | 0,139 | 66 | 2 | 28 |
| 2 · Óptica | 195 | 0,428 | 0,141 | 64 | 1 | 23 |
| 3 · Combinada | 198 | 0,435 | 0,140 | 63 | 2 | 26 |

### Contrastes sobre el margen y el Brier

Los intervalos percentiles del 95 % respetan la agrupación por mano. Aumentar la ventaja y reducir el Brier son efectos favorables. La diferencia entre la combinada y la general se calcula directamente.

| Factor | Ventaja del verificador | Brier del verificador | Ventaja de la mezcla | Brier de la mezcla |
|---|---:|---:|---:|---:|
| Pares de inicio idéntico | 0,03081 [0,01480 a 0,04689] | -0,00549 [-0,01299 a 0,00217] | 0,00901 [0,00462 a 0,01365] | -0,00140 [-0,00323 a 0,00042] |
| Perturbación óptica | -0,01980 [-0,02810 a -0,01082] | 0,00324 [-0,00064 a 0,00693] | -0,00591 [-0,00809 a -0,00344] | 0,00095 [-0,00011 a 0,00195] |
| Interacción | -0,00906 [-0,01546 a -0,00283] | 0,00241 [-0,00081 a 0,00566] | -0,00401 [-0,00579 a -0,00237] | 0,00094 [0,00023 a 0,00167] |
| Combinada frente a general | 0,01100 [-0,00886 a 0,03118] | -0,00225 [-0,01008 a 0,00572] | 0,00310 [-0,00249 a 0,00931] | -0,00045 [-0,00274 a 0,00176] |

## Coste en aciertos

Estas tablas incluyen los 862 cruces y 1.053 controles de 143. Se cuentan cambios por identidad frente al reloj basal. Un acierto alto combina una probabilidad mayor de 0,90 con error absoluto inferior a 0,5 s.

### Mezcla de las dos señales

| Familia | Cruces altos | Aciertos altos | Ganados | Perdidos | Controles altos | Nuevos | Retirados |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reloj basal | 279 | 182 | 0 | 0 | 9 | 0 | 0 |
| 0 · General | 254 | 167 | 7 | 22 | 5 | 0 | 4 |
| 1 · Prefijo | 256 | 168 | 9 | 23 | 7 | 1 | 3 |
| 2 · Óptica | 254 | 168 | 7 | 21 | 5 | 0 | 4 |
| 3 · Combinada | 248 | 167 | 7 | 22 | 7 | 1 | 3 |

### Veto por falta de apoyo del verificador

Se mantiene la fecha basal y se retiran los casos con probabilidad de cruce tardío menor de 0,50.

| Familia | Cruces altos | Aciertos altos | Ganados | Perdidos | Controles altos | Nuevos | Retirados |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reloj basal | 279 | 182 | 0 | 0 | 9 | 0 | 0 |
| 0 · General | 235 | 154 | 0 | 28 | 8 | 0 | 1 |
| 1 · Prefijo | 242 | 158 | 0 | 24 | 9 | 0 | 0 |
| 2 · Óptica | 240 | 155 | 0 | 27 | 7 | 0 | 2 |
| 3 · Combinada | 241 | 156 | 0 | 26 | 9 | 0 | 0 |

### Fecha condicionada al cruce

Se incluye la fecha incluso si la red no confía en que haya cruce. Los 478 eventos de 6 a menos de 8 s se presentan aparte. La última columna indica cuánto varía la fecha media al redistribuir el peso entre las dos semillas.

| Familia | Aciertos / 862 | Error medio (s) | Aciertos / 478 | Error en 6–8 s | Brier de cruce | Brier de detención | Cambio absoluto (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reloj basal | 436 | 0,798 | 299 | 0,478 | 0,145 | 0,170 | 0,0000 |
| 0 · General | 433 | 0,797 | 296 | 0,477 | 0,141 | 0,167 | 0,0066 |
| 1 · Prefijo | 437 | 0,798 | 300 | 0,478 | 0,142 | 0,169 | 0,0061 |
| 2 · Óptica | 434 | 0,797 | 297 | 0,478 | 0,141 | 0,167 | 0,0063 |
| 3 · Combinada | 436 | 0,798 | 299 | 0,478 | 0,142 | 0,169 | 0,0055 |

## Sensibilidad óptica

Estas pruebas repiten las mismas 212 parejas. Cada celda muestra cuántas ordena bien el verificador por sí solo. Las cuatro perturbaciones se introducen después del prefijo. El control nulo sustituye el desenlace por una imagen mantenida. Se exige que todos sus pares empaten.

| Condición | General | Prefijo | Óptica | Combinada |
|---|---:|---:|---:|---:|
| Original | 202 | 200 | 191 | 197 |
| Verde aumentado | 202 | 200 | 194 | 196 |
| Verde reducido | 196 | 198 | 192 | 195 |
| Testigos opuestos | 202 | 201 | 194 | 196 |
| Destello periférico | 201 | 200 | 193 | 197 |
| Final idéntico | 0 | 0 | 0 | 0 |

## Interpretación

Entrenar el verificador con parejas de prefijo idéntico amplió la diferencia media de probabilidad entre quienes alcanzaron el T90 y sus controles. El orden correcto de las parejas y los errores de alta confianza no mejoraron de forma consistente. La ventaja media se puede ampliar aunque algunas detenciones difíciles sigan recibiendo una puntuación alta. Las perturbaciones ópticas redujeron el margen medio en las condiciones originales.

La mezcla general y la óptica retiraron cuatro controles altos de los nueve del reloj basal, sin incorporar otros. El coste neto fue de 15 y 14 aciertos altos, respectivamente. Las dos mezclas con muestreo de prefijos introdujeron un control alto nuevo cada una. La regla de veto por debajo de 0,50 sacrificó entre 24 y 28 aciertos altos para retirar entre cero y dos controles. Los resultados favorecen evaluar el verificador como una señal adicional de incertidumbre ante desacuerdos concretos. No justifican convertir el veto en una condición universal.

El control de final idéntico produjo 212 empates por familia. Cuando desaparece toda diferencia observable entre el evento y la detención, los dos perfiles reciben la misma predicción. Esto no prueba que el algoritmo haya identificado por sí solo una señal fisiológica en las demás comparaciones.

## Cómputo y trazabilidad

Se completaron 25600 pasos en ocho redes, con 4 GPU NVIDIA L4 simultáneas durante 180,6 s. El reloj usa 96 tomas y 24 vistas adicionales por paso. El verificador usa las mismas 96 tomas y 12 pares adicionales por paso. El total fue de 2457600 presentaciones primarias y 614400 vistas desplazadas adicionales. Son reutilizaciones de los 5.709 perfiles, sin incrementar el tamaño de la muestra independiente.

El coste de cómputo y construcción estimado por tiempo registrado fue de USD 0,387734. Contando la espera del cliente fue de USD 0,525465. La estimación acumulada desde 77 es de USD 28,616444 de un límite de USD 100. Las estimaciones usan las tasas registradas y no sustituyen la factura ni verifican cómo se imputan los créditos, el almacenamiento residual, el tráfico o los registros.

[Informe de ejecución](Nube.json) · [Cierre de recursos](Cierre.json) · [Pérdidas por red](Entrenamiento.json) · [Verificación CPU](CPU.json) · [Contrastes](Estres.json)

Se retiraron los dos trabajos, los dos depósitos, el repositorio de imágenes y las dos cuentas de servicio temporales. La verificación posterior encontró los mismos 37 servicios activos y las mismas cuatro asignaciones no condicionales a cuentas de servicio que antes del piloto.

## Interfaz y verificación local

[El lector](../inferir265.py) recibe perfiles finitos de forma `[n,38,92]` y conserva el orden general, prefijo, óptica y combinada. Cada familia promedia dos redes.

| Función | Salida |
|---|---|
| `detalle(x)` | Distribución corregida de forma `[n,4,158]` |
| `tardio(x)` | Tres probabilidades por separado de forma `[n,4,3]`, cruce, detención y otro control |
| `juntos(x)` | Tupla con las dos salidas anteriores en un solo pase por red |
| `base(x)` | Reloj sin mezcla de forma `[n,4,158]`. La sensibilidad al verde se entrenó para la versión corregida |
| `individuos(x)` | Ocho predicciones sin promediar las dos semillas, forma `[n,8,158]` |
| `infer(x)` | Primeras 156 columnas de la distribución corregida |

En el formato de 158 valores, los índices 0 a 37 contienen masas de probabilidad de cruce por intervalo, con centros de 0,375 + 0,25 × índice en segundos. El índice 38 es ausencia de cruce. Los índices 39 y 40 miden la probabilidad conjunta de cruce y error inferior a 0,5 y 1 s, respectivamente. El 41 es detención. Los índices 42 a 155 contienen tres cuantiles del déficit por ventana. El índice 156 estima cruce y meseta recuperada al cierre. El 157 estima sensibilidad ante una deriva de verde.

La auditoría por archivo requiere Python con aserciones activas, esta carpeta y los dos módulos en su directorio superior. Verifica las huellas de los pesos, los registros de ejecución, la igualdad del reloj por semilla y la contabilidad por identidad. Las pruebas unitarias requieren NumPy y PyTorch.

```sh
python -I -S -B auditar.py
python -B pruebas265.py
```

Para recalcular con el archivo histórico y las matrices originales, ejecutar desde esta carpeta. Se comprobó una diferencia máxima de 0,00000348 entre la pérdida del reloj seleccionado en L4 y su reproducción en CPU.

```sh
BASE=../../../build
BANCO="$BASE/ciclos264/nube/banco265.npz"
python -B pares265.py --banco "$BANCO" --celdas "$BASE/ciclos186"
python -B comprobar.py --banco "$BANCO"
python -B estres.py --banco "$BANCO"
```

Los archivos de datos no se publican. La [definición de las redes](../train265.py), el [programa de entrenamiento](entrenar265.py) y la [imagen](Dockerfile) identifican la ejecución. El programa de entrenamiento requiere un entorno configurado con GPU, permisos temporales y acceso al archivo de desarrollo verificado.
