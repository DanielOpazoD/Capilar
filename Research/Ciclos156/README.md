# Capilar 156–160 · Qué pierde la cámara y qué pierde el reloj

[Abrir el laboratorio interactivo](Panel.html) · [Tablas por duración, cámara y guante](Tablas.md) · [Método](Metodo.md) · [Prueba de cámara en iPhone](captura/README.md) · [Reproducción](Reproducir.md)

**El 160 sigue en investigación.** En el conjunto de los tres bancos bajó el error absoluto medio en 13 milisegundos y entregó una cifra válida adicional. En dos recuperaciones lentas, adelantó el tiempo lo suficiente para pasar de un acierto a un error de más de medio segundo. El 160 conserva el falso positivo del 154. No sustituye al 85 como referencia experimental ni modifica el lector habitual del iPhone.

**La mejor señal para el siguiente experimento es la captura.** En 96 recuperaciones lentas, el mismo algoritmo logró 12 aciertos con RGB sin pérdidas y 5 con la copia H.264. La nueva red corrige buena parte del error de color en la copia comprimida, pero aplicada a los datos limpios introduce error. Conviene saber de dónde viene la señal antes de corregirla.

## Prueba independiente 161

Se generaron 1.920 videos de 240 manos sintéticas nuevas, con 864 recuperaciones y 1.056 controles. Los 22 casos sin seguimiento se mantienen en los denominadores. Las manos son distintas de las de desarrollo. El simulador es de la misma familia. No se estima rendimiento clínico ni superioridad sobre observadores humanos.

| Lector | Cobertura | Aciertos entre cifras válidas | Error absoluto medio | Aciertos sobre todas las recuperaciones | Falsos positivos |
|---|---:|---:|---:|---:|---:|
| 85 | 150/864 · 17,4 % | 127/150 · 84,7 % | 0,273 s | 14,7 % | 6 |
| 136 | 172/864 · 19,9 % | 149/172 · 86,6 % | 0,244 s | 17,2 % | 6 |
| 148 | 116/864 · 13,4 % | 102/116 · 87,9 % | 0,218 s | 11,8 % | 1 |
| 154 | 126/864 · 14,6 % | 114/126 · 90,5 % | 0,208 s | 13,2 % | 1 |
| **160** | **127/864 · 14,7 %** | **113/127 · 89,0 %** | **0,195 s** | **13,1 %** | **1** |

Un acierto exige error absoluto menor de 0,50 s. El error medio solo incluye las cifras válidas. El falso del 160 apareció en un control, sin anuncios prematuros. Las 127 mediciones válidas tuvieron errores inferiores a un segundo. El 160 no añadió falsos frente al 154. El 85 sí había rechazado ese control, por lo que se incumple la exigencia de no añadir falsos frente a cada comparador. [Protocolo](Protocolo.md) · [Sello previo](r161/Sello.json) · [Dictamen completo](r161/Dictamen.json).

| Banco | Cifras válidas 154 → 160 | Aciertos 154 → 160 | Error medio 154 → 160 | Falsos del 160 |
|---|---:|---:|---:|---:|
| [Principal](r161/Lecturas.csv) | 86 → 87 de 384 | 78 → 79 | 0,198 → 0,182 s | 1/576 |
| [Deriva de color](r161/LecturasDeriva.csv) | 6 → 6 de 96 | 6 → 6 | 0,175 → 0,175 s | 0/96 |
| [Lentos, de 6 a menos de 8 s](r161/LecturasEstres.csv) | 34 → 34 de 384 | 30 → 28 | 0,238 → 0,232 s | 0/384 |

La mezcla sobrerrepresenta deliberadamente los tiempos lentos. El intervalo descriptivo del 95 % al remuestrear manos para el cambio del error medio del 160 frente al 154 fue de −0,025 a −0,002 s. Para el cambio de precisión fue de −3,88 a +0,13 puntos porcentuales y para cobertura de 0 a +0,35 puntos. En los lentos, el intervalo del cambio de error va de −0,032 a +0,018 s. No hay base para concluir que el reloj nuevo sea superior en ese grupo. [Resultados agrupados](r161/Errores.json) · [Contrastes](r161/Contraste.json).

## Por qué se equivocó

**Inicio o final.** En las 126 lecturas compartidas, el error medio del inicio fue 0,010 s y el del final estimado por el 160 fue 0,197 s. La corrección redujo el error de duración en 74 y lo aumentó en 52. Ninguna pasó de error a acierto. Dos dejaron de ser aciertos. La única lectura adicional fue correcta, con 1,63 s frente a 1,69 s. [Descomposición](r161/Huella.json).

| T90 simulado | 154 | 160 | Error absoluto 154 → 160 |
|---:|---:|---:|---:|
| 6,384 s | 5,925 s | 5,841 s | 0,460 → 0,543 s |
| 7,223 s | 6,757 s | 6,677 s | 0,466 → 0,546 s |

**Un cruce inventado.** La misma recuperación se detuvo por debajo del 88,31 % en tres versiones de una mano. El 160 se abstuvo con la señal original y con brillo. Al añadir una deriva cromática local desde los 4,315 s, declaró un T90 de 4,559 s. Acertó el inicio de la retirada. Falló la interpretación del color final. La decisión ya se producía en el 148 y el 154. Este caso obliga a revisar también lo que ya aceptaban los detectores anteriores. [Tres controles emparejados y dos errores](r161/Incidentes.json).

**Las abstenciones.** En las 737 recuperaciones sin cifra, 277 no mostraron el 90 % necesario en las tres ventanas, 259 no mantuvieron suficiente acuerdo entre fuentes, 190 no superaron el margen de los controles, 10 carecieron de seguimiento y una presentó una contradicción tras retirar la deriva. Son motivos del algoritmo. Ninguno prueba que el relleno simulado estuviera ausente.

## ¿Qué aporta captar el color sin pérdidas?

En cada una de 96 manos del reto se comparó una recuperación y una detención, con las mismas imágenes de origen. Las copias no aumentan el tamaño del examen.

| Archivo | Cobertura | Aciertos | Error absoluto medio | Falsos |
|---|---:|---:|---:|---:|
| H.264 CRF 27 | 7/96 | 5/7 | 0,232 s | 0/96 |
| RGB sin pérdidas | 13/96 | 12/13 | 0,219 s | 0/96 |

El cambio de cobertura fue de +6,25 puntos porcentuales, con intervalo pareado del 95 % de +1,04 a +12,50. En las 95 recuperaciones con ambos registros se confirmaron 7 con H.264 y seguimiento propio, 8 al regularizar desplazamientos vecinos y 9 al usar la trayectoria del RGB. La lectura RGB confirmó 13. La distancia entre registros bajó de 0,749 a 0,719 píxeles. Aún no hay una referencia anatómica independiente que garantice que ambas rutas siguen exactamente el mismo tejido. [Resultados de los pares](r158/Resumen.json).

La restauración redujo la diferencia media de color de 0,1245 a 0,1004 unidades del descriptor óptico, un 19,4 %. Mejoró 184 de 190 clips y empeoró seis. Sobre la entrada limpia elevó el error de cero a 0,0247 por construcción de la comparación. La restauración no puede abrir una lectura. Una mejor reproducción del color tampoco garantiza un mejor tiempo.

En las [pruebas de luz](r161/Intervenciones.json) con la decisión auxiliar del 136 fija, las 34 confirmaciones pasaron a entre 10 y 45 al alterar los descriptores. Ninguna variante produjo una confirmación en los controles. La sensibilidad a la iluminación sigue siendo importante.

## Cuándo hay información suficiente

En 28 de 384 parejas, todas las imágenes hasta el T90 eran idénticas al comparar un relleno que cruzaba y otro que se detenía. Al considerar solo las ventanas centrales ya completas, aún no había diferencias en 83 de las 378 parejas comparables. Medio segundo después quedaban 4 y 6 respectivamente. Esperar puede revelar evidencia nueva. Una diferencia de píxeles por sí sola no identifica su origen. [Análisis de las parejas](reto/README.md).

## Grabaciones reales y cámara

El lector experimental no completó la segmentación temporal en los 70 archivos públicos revisados. De ellos, 54 fallaron el formato vertical inicial. En los otros 16 hubo seis observaciones cortas, seis entradas inestables, dos contactos ambiguos, un reposo corto y una retirada ausente. Mantener el encuadre completo no produjo trayectorias nuevas. Recortar al centro produjo dos en P3 y P22 del [material público de pCRT](https://github.com/Photobiomedical-Instrumentation-Group/pCRT_OthersMethods). La inspección de los originales mostró una extensión de piel marcada sin pulpejo identificable. Eran dos errores de localización. No se emitieron T90 sobre este material. [Compatibilidad](r160/Compatibilidad.json).

La [prueba exploratoria de contorno](r160/Contorno.json) descartó esos dos candidatos en los cinco niveles estudiados. En el nivel más permisivo retuvo todos los registros simulados. En el más estricto habría eliminado seis cifras H.264 y diez RGB. Faltan pulpejos reales confirmados para medir cuántas lecturas válidas se perderían. Ningún nivel se integró en el lector.

La aplicación de iPhone incorpora el instrumento opcional **Prueba de cámara · Laboratorio → Patrón 156**. En Mac, lectura directa y MOV aceptaron las 12 secuencias positivas y rechazaron los 12 controles. Frente a los píxeles generados, el error medio fue menor de 0,001 s y 0,126 s respectivamente. Frente a la curva matemática fue 0,081 y 0,045 s. Se probó la compilación iOS sin firma. Falta la medición física con la cámara y el [patrón en otra pantalla](captura/Patron156.html).

## Ejecución y decisión

Se entrenaron 12 redes en seis NVIDIA L4 de Google Cloud, 4.500 pasos por red. Coste estimado de USD 0,64 incluida espera, acumulado estimado de USD 20,49 sobre USD 100 autorizados. La factura efectiva queda por conciliar. Se retiraron los recursos temporales. [Auditoría](nube/README.md).

En desarrollo se compararon cuatro confirmadores y se eligió el que penaliza la incertidumbre. Fue el único sin falsos en las particiones apartadas. Se seleccionó el reloj con indicadores de movimiento y ganancia 0,8. El beneficio histórico no se reprodujo en el recuento de aciertos del examen. [Selección](r159/Desarrollo.json). La [relectura de 314 MP4](r161/Relectura.json) reprodujo todas las decisiones y tuvo una discrepancia máxima de tiempo inferior a una millonésima de segundo.

**Siguiente prueba.** Comparar la captura directa y el MOV sincronizados en el mismo iPhone. Mantener una rama sin restauración. Incluir por separado casos con dedo vecino, guante, pérdida de bordes, iluminación local y superficies de piel que no sean pulpejos. Comprobar la localización antes de medir tiempos. En manos nuevas, comparar el reloj anterior con una corrección que pueda esperar evidencia posterior y fechar el cruce retrospectivamente, sin prolongar el límite de diez segundos. El examen 161 queda como antecedente, fuera del siguiente examen de confirmación.

**Revisión externa.** [La crítica inicial de Gemini Neon](r156/Neon.md) motivó separar la decisión de cruce de la restauración neuronal y estudiar la geometría por separado. La [consulta adicional con los resultados](r156/ConsultaFinal.md) agotó el tiempo de espera en dos intentos. La decisión final y la propuesta siguiente son de Astra.
