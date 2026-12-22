# Capilar 280 · ¿Cuánto cambia la lectura del 90 % al comprimir la imagen?

El laboratorio del iPhone acepta ahora el registro de un fotodiodo independiente, una baliza óptica y un disparo eléctrico del mismo registrador. El disparo fija el origen y el fotodiodo mide cuándo se alcanza el 90 % del cambio programado. La cámara y H.264 se comparan contra esa referencia, incluso cuando discrepan entre sí. El reloj del lector de relleno capilar permanece intacto.

**Qué se probó.** Nueve estímulos sintéticos, dos tasas objetivo H.264 y 420 cuadros por combinación. Se codificaron y decodificaron 7.560 pares en un Mac con VideoToolbox. Cada estímulo entregó los mismos 420 cuadros directos a ambos codificadores. Son 3.780 cuadros de entrada distintos por índice. El canal de fotodiodo se simuló a partir del estímulo ideal, sin leer la cámara. No se encontró una captura instrumental real disponible. El iPhone figuraba vinculado y desconectado. No se activó su cámara ni se instaló la app. Estos resultados son del banco óptico sintético. No estiman precisión clínica, sensibilidad o especificidad en personas.

## Resultado del banco

El fotodiodo simulado confirmó cinco cruces y cuatro detenciones. Se considera comparable un tiempo cuando tanto el sensor como la vía evaluada sostienen el cruce. El error temporal medio absoluto se calcula solo sobre esos tiempos. La discrepancia de color usa las 904 observaciones con la referencia entre el 85 % y el 95 %, incluidas las detenciones.

| Vía | Cruces comparables | Error temporal absoluto medio | Cruces espurios en controles detenidos | Error absoluto medio cerca del 90 % | Ventanas debilitadas |
|---|---:|---:|---:|---:|---:|
| Directa | 4/5 | 29 ms | 1/4 | 0,750 puntos porcentuales | 15/423 |
| H.264, objetivo 12 Mb/s | 4/5 | 312 ms | 1/4 | 1,166 puntos porcentuales | 185/423 |
| H.264, objetivo 2 Mb/s | 3/5 | 144 ms | 4/4 | 2,284 puntos porcentuales | 268/423 |

El promedio temporal aparentemente menor a 2 Mb/s excluye la señal débil, que fue el caso con mayor error a 12 Mb/s. El resultado debe leerse con las abstenciones y los cruces espurios. En ambos perfiles se observaron errores compartidos por las dos vías de cámara.

| Estímulo | Fotodiodo simulado | Directa | H.264 a 12 | H.264 a 2 |
|---|---:|---:|---:|---:|
| Rápido | 1,506 s | 1,541 s | 1,574 s | 1,741 s |
| Lento | 7,026 s | 7,057 s | 7,325 s | 7,124 s |
| Débil | 7,038 s | 7,057 s | 6,455 s | Incierto |
| Detención al 89 % | Sin cruce | Sin cruce | Sin cruce | Espurio |
| Detención al 89,5 % | Sin cruce | Sin cruce | Incierto | Espurio |
| Meseta al 91 % | 7,026 s | 7,057 s | 7,325 s | 7,124 s |
| Excursión óptica breve | Sin cruce | Sin cruce | Incierto | Espurio |
| Deriva de cámara | Sin cruce | Espurio | Espurio | Espurio |
| Tardío | 9,738 s | Incierto | Sin cruce | Incierto |

* La deriva de 2,5 códigos de verde fue suficiente para provocar un cruce aparente en ambas vías con el patrón detenido al 89 %. La coincidencia entre directa y H.264 no garantiza que cambió la luz del patrón.
* El patrón débil pasa de 160 a 152 códigos de verde. A 12 Mb/s, la lectura decodificada se adelantó 583 ms. El rango de sensibilidad de su desfase se extendió de −1.686 a +1.962 ms. Los rangos cuantifican perturbaciones concretas y carecen de interpretación probabilística.
* En el caso tardío queda poco más de un cuarto de segundo tras el cruce de referencia. La directa tuvo un cruce nominal, pero faltó sostén en el extremo desfavorable. El análisis se limita a los primeros 10 segundos.
* Los controles espurios de la tabla son cruces observados en la vía de cámara tomada de forma aislada. La app advierte «Sin respaldo externo» y omite el desfase si no hay cruce de referencia. No se generan mediciones de personas ni se reclasifican vídeos del lector.

## Qué se mide

**Reloj.** Se localizan las subidas de la baliza en ambos canales de imagen y en el registro óptico. Las subidas primera y última fijan una transformación afín entre relojes. Las ocho interiores comprueban la sincronización en este banco. El máximo residuo fue 2,67 ms. El disparo eléctrico es el punto medio entre el último nivel bajo y el primero alto del canal digital. Los datos del pulpejo o del parche central no ajustan los relojes. En la contraprueba se retrasó solo la luz del fotodiodo 40, 80 y 120 ms. El desfase calculado cambió exactamente en esas magnitudes y los cruces de cámara permanecieron fijos. Otro ensayo insertó 300 ms en la vía decodificada y comprobó el signo y el intervalo.

**Contraste.** Se observa un parche central fijo de 39 × 39 píxeles. Cada vía tiene dos anclas antes del disparo. Se toman medianas de los niveles final y inicial en −1,85 a −1,35 s y −0,80 a −0,30 s. Así una detención al 89 % conserva su significado aunque el vídeo termine en esa meseta. Se usa el logaritmo de las cuentas del sensor menos la señal de oscuridad y, en cámara, 2,2 veces el logaritmo del verde medio. El exponente es una aproximación a la respuesta tonal de cámara. El avance se calcula restando el nivel inicial y dividiendo por el cambio completo entre anclas. El cociente de amplitudes permite detectar alteraciones de la escala completa que cada normalización individual podría ocultar.

**Cruce de banco.** Se exige un tramo continuo de al menos 200 ms al 90 % o más. El tiempo nominal corresponde al primer cuadro del tramo. Se repite la prueba desplazando la muestra y las anclas al mejor y peor extremo de sus cotas. La cota del fotodiodo incorpora el error declarado y la excursión observada en las anclas. Para la cámara se ensaya la mayor excursión de las anclas con un mínimo de 0,05 códigos. Estas cotas estáticas no modelan todas las derivas posteriores. Una vuelta sostenida por debajo del umbral, un cruce indeterminado o la falta de referencia impiden informar un desfase. El resumen técnico conserva también los candidatos nominales para auditoría.

El intervalo temporal toma el cuadro anterior al primer inicio posible y el primer inicio seguro. Se amplía por la resolución del disparo y el error de tiempo declarado. Para la cámara se añade la resolución de la baliza y la mayor de las separaciones entre cuadros o 33.334 µs, convertida al reloj del instrumento. El intervalo del desfase combina extremos opuestos de ambas vías. Son supuestos conservadores de sensibilidad. Las latencias sistemáticas del instrumento y el barrido de pantalla o de cámara requieren caracterización física.

**Contraste local.** La referencia se interpola en el reloj de la cámara y selecciona las observaciones entre el 85 y el 95 %. Para comparar avances se toman ventanas de 250 ± 25 ms con aumento externo mínimo de 0,5 puntos porcentuales. Se marca pérdida si la vía retiene menos del 75 % del avance externo. La pérdida apareció tras codificar en 178 de 423 ventanas a 12 Mb/s y 257 de 423 a 2 Mb/s. Esas cuentas incluyen solo las ventanas que pasaban en directa. Algunas pasaron en la vía comprimida pese a fallar en la directa. Las ventanas se superponen y los patrones comparten trayectorias. No son ensayos independientes.

## Reproducir

Para verificar el paquete portátil basta Python 3 con la biblioteca estándar. Desde la carpeta que contiene este archivo, ejecuta

```sh
python3 -B auditar280.py
python3 -B pruebas280.py
```

`Banco280.json.gz` contiene solo muestras numéricas sintéticas de verde central, verde de baliza y tiempo relativo. El auditor comprueba el SHA-256 recogido en `Resultados.json`, los cuadros y las marcas. Reconstruye el sensor a partir de la fórmula del estímulo, calcula de nuevo los cruces, sus rangos y las métricas de contraste y verifica los resultados de Swift. El segundo programa prueba el importador de registros y la protección frente a sobrescritura. No necesita imágenes.

La ejecución completa requiere el repositorio en macOS con Xcode. Desde la raíz, ejecuta

```sh
bash Research/Ciclos276/captura/probar.sh
```

Las nuevas ejecuciones quedan en subdirectorios de `build/ciclos276/captura`. Se renderizan patrones BGRA de 1080 × 1920 a 30 Hz durante 14 s sobre fondo variable con ruido determinista. La trayectoria ideal tras disparar sigue `1 − 10^(−t/T)`, limitada según el caso. El modo rápido usa T = 1,5 s, el tardío 9,7 s y los demás 7 s. Se aplican dos perturbaciones solo a cámara, de −4 códigos durante 100 ms en una detención al 89,5 % y una deriva de 0 a −2,5 códigos en otra al 89 %. El fotodiodo se simula a 250 Hz, con factor de reloj 1,003 y origen 171 ms. La cuantización, el reloj diferente y la discretización explican que los cruces medidos no sean exactamente los parámetros de diseño. VideoToolbox puede producir resultados distintos en otro equipo o versión.

En macOS pasaron las pruebas Swift 280, las regresiones 268 y 271, el recorrido CSV a Swift, la prueba de cambio de escala y origen temporal y las contrapruebas de temporización. Siete tablas y siete registros alterados fueron rechazados en la integración. Se compiló la app iOS arm64 en Release sin firma y se compiló el conjunto de pruebas Debug con `build-for-testing`. Las pruebas en un iPhone real quedan pendientes.

[Protocolo de montaje y archivo del fotodiodo](Instrumento.md)
