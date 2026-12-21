# Capilar 230 · ¿Podemos seguir los mismos puntos de piel?

[Protocolo de transferencia](Protocolo.md) · [Resultados completos](Resultados.json) · [Programa de auditoría](auditar230.py)

**Decisión. Conservar el ensayo de registro fuera del lector de T90.** La posición de un pliegue puede ayudar a seguir la piel cuando el dedo gira, pero la compresión y los reflejos todavía pueden ocultar el detalle necesario para distinguir el movimiento del tejido. Se conoce la posición inicial de las trece anclas. Localizar la maniobra automáticamente es otra prueba.

## Qué se probó

Se usaron dos fuentes complementarias en el equipo local.

* **Pulpejo en fotografías reales.** Se tomó una imagen por persona de la selección de entrenamiento de 11K Hands preparada en Fidelidad64. Treinta personas sirvieron para el piloto y cuarenta diferentes para la transferencia. Los giros, luces, sombras, deformaciones y oclusiones se introducen por cálculo. Estimamos el error sobre 13 puntos cuya posición conocemos tras la transformación.
* **Piel en videos reales.** Dieciocho archivos del inventario público de desarrollo del ciclo 156. Los trece primeros muestran el dedo del operador sobre otro sitio, los cinco restantes un instrumento cerca de la uña. Se indicó manualmente una zona de piel dorsal evitando la uña en la selección inicial. Se probaron transformaciones sobre un cuadro de cada video. También se analizaron pares de cuadros originales con una prueba de consistencia. Las grabaciones podrían compartir sujetos. No documentan por sí mismas la recuperación de un pulpejo tras retirar al operador.

La rama 230 mide la textura del tejido en dos escalas, busca una línea transversal proximal y sigue una retícula de puntos con flujo óptico de ida y vuelta. Ajusta el movimiento local y la deformación con una regresión robusta. Afina las trece posiciones mediante los gradientes de imagen. Se contrasta después el resultado con el registro 224. Si las posiciones medianas discrepan en más de 1,15 px se descarta la propuesta conjunta. Si solo propone el 224 se exige corroboración de textura. La máscara individual excluye muestras cuya estructura o color local perdió continuidad, incluso cuando se pudo reconstruir la posición geométrica.

## Pulpejos de 40 personas · 240 poses por condición

Se expresa el número de poses con error medio de los 13 puntos inferior a 1 píxel. Cada píxel corresponde a 1/64 del diámetro normalizado. Las abstenciones se conservan en el denominador. El 224 es el registro elástico anterior, la segunda columna de resultados retira los puntos del pliegue de la nueva rama. La última añade la máscara a los requisitos de posición del 230 y exige al menos siete puntos utilizables, incluido el centro y ninguno oculto.

| Perturbación | 224 | 230 sin pliegue | 230 | 230 con requisitos de visibilidad |
|---|---:|---:|---:|---:|
| Giro y deformación | 229 | 234 | 234 | 234 |
| Giro, deformación y sombra | 230 | 234 | 234 | 234 |
| Giro y reflejo móvil | 217 | 183 | 181 | 111 |
| Reflejo con dedo quieto | 230 | 197 | 199 | 134 |
| Oclusión parcial | 0 | 89 | 93 | 77 |
| Giro con compresión fuerte | 14 | 14 | 13 | 9 |
| Giro, sombra y compresión fuerte | 2 | 2 | 2 | 2 |

Con giro y sin recodificación adicional, el error medio entre poses admitidas fue de 0,241 px con 224, 0,189 px sin el pliegue y 0,176 px con el registro completo. Entre las 223 poses admitidas por ambos modelos, la reducción media fue de 0,060 px. El intervalo del 95 % por remuestreo de personas para la diferencia de aciertos fue de −4,6 a +7,5 puntos porcentuales. Esto deja incertidumbre sobre la mejora de cobertura. El pliegue contribuyó al error medio y no aumentó aquí el número de aciertos. En oclusión parcial, las 95 poses admitidas incluyeron 93 con buen registro y 77 con soporte de color suficiente según la máscara. Ninguna de las anclas ocultas se marcó como utilizable en esta condición.

## Transferencia sobre piel dorsal de 18 videos

La zona de piel se muestreó desde el fotograma original con diámetro de dedo de 128 píxeles y se redujo a 64 para la lectura. Los números comparan métodos y órdenes de compresión sobre el mismo conjunto de **108 poses por condición**. Las columnas con recodificación usan el mismo perfil H.264 4:2:0 CRF 30. Al cambiar la resolución cambia también el número de bits que puede asignar el códec. El experimento compara la cadena completa y no aísla una ventaja a igual tamaño de archivo.

| Perturbación | 224 base | 230 base | 230 comprimir a 64 px | 230 comprimir a 128 px y luego reducir |
|---|---:|---:|---:|---:|
| Giro | 108 | 108 | 61 | 98 |
| Giro y sombra | 108 | 108 | 13 | 82 |
| Giro y reflejo | 106 | 102 | 2 | 29 |
| Reflejo con dedo quieto | 107 | 105 | 18 | 60 |
| Oclusión parcial | 3 | 91 | 2 | 54 |

Con giro sin compresión adicional el error medio de las mismas 108 poses disminuyó de 0,266 a 0,175 px. Cuando se comprimió a 128 antes de reducir, los aciertos pasaron de 91 con 224 a 98 con 230. La ganancia observada al conservar más resolución antes de codificar fue mucho mayor que la diferencia entre lectores. En esa misma versión, un ancla oculta de la condición de oclusión parcial quedó marcada como visible. En giro con reflejo los 102 aciertos sin recodificación se reducen a 63 si además se exige centro visible y siete anclas utilizables.

### Movimiento real frente a movimiento conocido

En cada clip se compararon seis cuadros posteriores con el original y se volvió a leer cada uno tras aplicar un desplazamiento conocido. De 108 comparaciones, 224 admitió ambas versiones en 105 y 230 en 107. Todas las comparaciones admitidas quedaron bajo un píxel de discrepancia tras descontar la traslación añadida. El desacuerdo medio fue de 0,038 y 0,035 px respectivamente. La consistencia de las estimaciones no garantiza que se haya localizado el tejido correcto.

### Cuándo el lector confunde dos tomas

En los 1.440 controles geométricos de las 40 fotos de transferencia no hubo falsas localizaciones en ningún modelo. El conjunto de videos fue más exigente. Al interrumpir una toma y presentar una zona de piel de otro archivo, 230 mantuvo el seguimiento en 43 de 108 poses sin recodificación adicional frente a 38 de 108 del 224. Las 43 procedían de intercambios internos de la misma serie de 12 archivos del operador. Al recodificar a 64 o 128 px, el 230 admitió 13 y 18 de esos 108 controles, respectivamente. Ni el ruido independiente ni el opacamiento total provocaron aceptaciones en esos videos. Un cambio de archivo es un control de continuidad, aunque el operador o incluso el dedo pudiera ser el mismo.

Para aislar la causa se añadió una [exploración posterior de 324 combinaciones](Cortes.json). Se tomó el primer cuadro del recorte de cada grabación y el último de la secuencia corta de cada archivo, sin aplicar ninguna transformación.

| Procedencia del segundo cuadro | Pares | Admitidos 224 | Admitidos 230 | Con centro y siete anclas en 230 |
|---|---:|---:|---:|---:|
| Mismo video | 18 | 17 | 18 | 18 |
| Otros videos de la serie de 12 tomas del operador | 132 | 109 | 125 | 119 |
| Otros videos de la serie instrumental | 20 | 0 | 0 | 0 |
| Series distintas | 154 | 0 | 0 | 0 |

El método puede volver a encontrar pliegues parecidos entre grabaciones. El riesgo de interpretar como una sola maniobra dos momentos separados requiere una verificación temporal específica, por ejemplo con la continuidad de los puntos entre cuadros sucesivos y la verificación de los tiempos de captura. No se corrigió el problema usando estos pares. Estas aceptaciones se refieren al seguimiento de la geometría. El programa no produce resultados de perfusión.

### Continuidad y decisión

Con giro y sin recodificación adicional hubo seis aciertos consecutivos en 39 de las 40 fotos palmares con 230 y en 33 con 224. Bajo reflejo con giro esa continuidad cayó a 9 y 24, respectivamente. En la serie de video con giro y recodificación a 128 px se consiguieron seis aciertos en 12 de 18 clips con 230. Si se redujo antes de comprimir, únicamente en 3 de 18. Ninguno de los dos lectores completó con éxito una secuencia de giro con reflejo tras recodificar.

La prueba de consistencia de video superó el criterio fijado. Fallaron las exigencias de continuidad ante cortes de grabación, exclusión de todas las anclas ocultas, ganancia de aciertos en todos los grupos y cobertura precisa del 80 % en los escenarios exigidos. **Conservar la mayor resolución disponible antes de comprimir es una hipótesis útil para captura directa**. Falta comprobarla sobre pulpejo real con presión digital, reposo disponible y movimiento natural.

## Reproducción

En la carpeta de entrega con Python 3.12 y NumPy, sin desactivar las aserciones, ejecutar `python3 -B auditar230.py`. Verifica el sello y regenera las tablas principales en memoria desde los resultados por pose. En los archivos por pose cada resultado geométrico guardado contiene error medio, error del centro, número de anclas visibles, visibilidad del centro, filtraciones de anclas ocultas y error medio en las visibles. Una abstención se guarda como valor nulo. Para los controles se registra únicamente si hubo aceptación. La exploración posterior de cortes se guarda aparte.

Para repetir las diez pruebas unitarias en el repositorio completo se requieren el registro 224, OpenCV y FFmpeg. Para repetir la evaluación también se necesitan los recortes locales de desarrollo de Fidelidad64 y los archivos públicos del inventario de 156 en su orden anterior. Los materiales de imagen se mantienen fuera del repositorio y no se suben a la nube.

```sh
cd Research/Ciclos228
. ./entorno.sh
cd tejido
P="$PWD/../../../build/r63/verificar/.venv/bin/python"
"$P" -B pruebas230.py
"$P" -B auditar230.py
"$P" -B cortes230.py
```

En una copia separada sin las salidas por pose pueden ejecutarse los modos `piloto`, `palmar` y `video` de `evaluar230.py`, seguidos de `auditar230.py --exportar`. Se guardaron el [sello original](SelloInicial.json) y el [de ejecución](Sello.json). Durante la primera generación de videos aparecieron advertencias al elevar intensidades oscuras a una potencia fraccionaria. Se limitó antes de la potencia el canal negativo a cero en dos rutas del generador. Se repitieron ambas transferencias con las advertencias numéricas convertidas en errores. Los archivos por pose de ambas transferencias fueron idénticos byte a byte a los de la primera ejecución. No cambiaron los lectores, las condiciones de admisión ni los criterios del experimento.
