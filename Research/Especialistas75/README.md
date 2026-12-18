# Capilar 75 · Cuatro relojes para el mismo pulpejo

**Se entrenaron los relojes especializados. La mejora de cobertura sin nuevos falsos positivos no se confirmó en manos independientes.** En los primeros 720 cruces, 75 consiguió un acierto adicional a menos de medio segundo con las mismas 83 mediciones válidas de 74B. El error medio absoluto aumentó 0,004 s. En la prueba adicional, la variante más conservadora, 75C, mantuvo las 32 cifras y los 21 aciertos de 74B en 320 cruces. Se conserva la referencia y la aplicación no cambia.

El experimento usa exclusivamente manos y cámaras simuladas. No aporta validación clínica ni mide el desempeño en videos de pacientes o frente a un observador humano. Se mantuvo apartada la reserva 2.1.5.

## Qué se mide

El T90 comienza con el primer movimiento de retirada del dedo del operador. Termina al recuperar el 90 % del color del tejido comprimido del pulpejo. La estimación es retrospectiva. El programa puede usar observaciones hasta el cierre de 9,90 s tras la retirada detectada. Una lectura de 3 s no implica que estuviera disponible a los 3 s.

- **Cobertura** es el número de cifras válidas dividido por los cruces simulados. Se incluyen en el denominador todos los rechazos.
- **Acierto** exige error absoluto estrictamente menor de 0,50 s. El error medio se calcula entre las cifras válidas. Una abstención no es un acierto.
- **Falso positivo** significa emitir sin cruce o antes del cruce. Un falso nuevo se identifica por la película y la perturbación exactas. Corregir el tiempo al final no borra un anticipo.
- Un control con luz alterada reutiliza un video. Las tasas de esos ensayos se muestran aparte.

## Prueba principal y réplica

Se usaron 240 manos en la primera prueba y 120 en la réplica. Cada mano aportó un cruce entre 1,25 y 6 s, otro entre 6 y 9,5 s, dos detenciones emparejadas, un nulo y una recuperación todavía activa. En conjunto fueron 2.160 videos ordinarios y 1.872 variantes de iluminación.

| Prueba | Lector | Cifras válidas | Cobertura | Aciertos < 0,50 s | Error medio | Falsos ordinarios |
|---|---|---:|---:|---:|---:|---:|
| Principal | 74B | 56 / 480 | 11,67 % | 40 | 0,409 s | 3 / 960 |
| Principal | 75 | 56 / 480 | 11,67 % | 41 | 0,407 s | 3 / 960 |
| Réplica | 74B | 27 / 240 | 11,25 % | 17 | 0,454 s | 0 / 480 |
| Réplica | 75 | 27 / 240 | 11,25 % | 17 | 0,470 s | 0 / 480 |
| Conjunto | 74B | 83 / 720 | 11,53 % | 57 | 0,424 s | 3 / 1.440 |
| Conjunto | 75 | 83 / 720 | 11,53 % | 58 | 0,428 s | 3 / 1.440 |

Los aciertos entre las cifras válidas aumentaron del 68,67 % al 69,88 %. Los 58 aciertos de 75 representan el 8,06 % de todos los cruces, contando las abstenciones. Al remuestrear 10.000 veces las manos completas, el intervalo percentil del 95 % para el cambio del error medio fue de −0,012 a +0,022 s. La diferencia de aciertos por cruce estuvo entre 0 y +0,42 puntos porcentuales. No hay una mejora clara del error.

| Controles de esas 360 manos | Cantidad | Falsos de 74B | Falsos de 75 | Nuevos |
|---|---:|---:|---:|---:|
| Ordinarios | 1.440 | 3 | 3 | 0 |
| Luz temprana | 720 | 6 | 6 | 0 |
| Luz tardía | 1.152 | 5 | 5 | 0 |

No hubo anticipos en las tomas nuevas. Los falsos existentes siguieron presentes. La ausencia de nuevos falsos en estas pruebas no garantiza riesgo cero en otras cámaras.

## Qué aportaron los especialistas

Se entrenaron 33 redes con once representaciones ópticas y tres familias temporales. Cada red combina cuatro relojes, tres de intervalos superpuestos y uno general. El selector aprende cuánto puede equivocarse cada reloj si ocurrió una recuperación. Otra salida decide si hay evidencia de cruce. La revisión de 75 conserva las lecturas previas desde 5,5 s porque la mezcla sola empeoraba el error en el bloque lento de desarrollo.

Se pudo calcular el perfil completo en 485 de 720 recuperaciones. Es posible estudiar qué tiempo habría dado cada lector en esas 485, incluso cuando el programa finalmente se abstuvo.

| En los mismos 485 perfiles | Aciertos < 0,50 s | Error medio |
|---|---:|---:|
| Reloj general | 198 | 0,92 s |
| Solo el de mayor peso | 195 | 0,97 s |
| Mezcla aprendida | 207 | 0,91 s |
| Elegir después de conocer la respuesta correcta | 322 | 0,47 s |

La última fila es un límite retrospectivo entre cuatro opciones. No constituye una estrategia disponible en la práctica. En 260 pares donde se pudo analizar tanto el cruce como su detención, el voto nuevo ordenó correctamente 226 y el de 74 ordenó 225. Para los pares lentos ambos acertaron 113 de 142. Elegir un mejor tiempo y reconocer si hubo recuperación siguen siendo dos problemas diferentes.

**Prueba propuesta por Fable.** Una red causal pronosticó el tiempo desde el cambio inicial. Comparar ese pronóstico con el paso observado produjo coincidencias a menos de medio segundo en 89 de 485 cruces y en 127 de 1.234 controles con perfil, incluidas variantes de iluminación. Exigir además velocidad sostenida dejó 58 y 88 respectivamente. Esa coincidencia sola no permite autorizar una cifra.

**Prueba propuesta por Gemini Neon.** Cambiar el color después del T90 desplazó la mezcla al menos 0,50 s en 3 de 78 pares con señal calculable en ambas versiones. Reducir el contraste al 64 % lo hizo en 11 de 64. La comparación partió de 128 pares por intervención, contando las pérdidas de señal por separado. El pronóstico temprano supera la comprobación de causalidad en sus entradas. La mezcla final todavía depende del color posterior al cruce.

## Dónde se pierde cobertura

| T90 simulado | Cruces | Válidas de 75 | Cobertura | Aciertos | Error medio |
|---|---:|---:|---:|---:|---:|
| Menos de 3 s | 134 | 29 | 21,64 % | 21 | 0,378 s |
| 3 a menos de 6 s | 226 | 35 | 15,49 % | 22 | 0,473 s |
| 6 a menos de 8 s | 211 | 17 | 8,06 % | 14 | 0,386 s |
| 8 a 9,5 s | 149 | 2 | 1,34 % | 1 | 0,719 s |

El error de los tiempos más largos se basa en solo dos observaciones. La cobertura fue de 42/402 con guante y 41/318 sin guante. Estos grupos no son una comparación causal del efecto del guante.

En 637 abstenciones, el primer motivo fue contraste insuficiente en 286, señal no utilizable en 233 y desacuerdo entre relojes en 94. Las otras 24 se repartieron entre evidencia del cruce, residuo, iluminación, seguimiento y color. Es la primera condición fallida y puede haber varias por película. Usar solo el voto habría añadido 31 cifras válidas, 18 acertadas y 33 falsos nuevos contando los retos de luz. Por eso no se adoptó esa vía.

## Segundo intento y comprobación adicional

75B conserva íntegramente los tiempos de 74B. Un detector adicional aprende a separar recuperación y luz con variaciones de los sensores. En la repetición de los datos previos a la nueva cohorte aparecieron seis falsos nuevos, todos bajo cambios de luz. Se descartó esa regla para el servicio. Antes de evaluar las últimas 160 manos se cerró 75C, que vuelve a calcular el tiempo descontando tres rampas cromáticas y tres pulsos verdes. Si el tiempo cambia 0,50 s o más, se abstiene. Se conservan también las condiciones de voto y déficit residual.

| Últimas 160 manos | Válidas / cruces | Cobertura | Aciertos | Error medio | Falsos ordinarios | Nuevos en todos los bloques |
|---|---:|---:|---:|---:|---:|---:|
| 74B | 32 / 320 | 10,00 % | 21 | 0,442 s | 5 / 640 | Referencia |
| 75B | 33 / 320 | 10,31 % | 22 | 0,437 s | 5 / 640 | 6 |
| 75C | 32 / 320 | 10,00 % | 21 | 0,442 s | 5 / 640 | 0 |

En esas últimas 160 manos ninguna regla añadió falsos. Las tres dieron 2 falsos en 320 controles de luz temprana y 2 en 512 de luz tardía. Los seis falsos de 75B de la última columna procedían de las pruebas anteriores.

**El caso que explica el resultado.** En la mano 3.320.054 el tiempo físico simulado fue 6,04 s y 75B dio 5,76 s. Al descontar un posible pulso verde intermedio, la mezcla pasó a 6,58 s. La diferencia de 0,82 s motivó el rechazo de 75C. La lectura desde el MP4 reprodujo las seis pruebas del análisis por lotes. El visor permite ver este caso y el efecto de cada perturbación.

El control posterior de 75C revisó 34 propuestas de la rama adicional en 39.392 registros de todos los bancos y conservó seis. El resultado incluye 204 repeticiones de los sensores. En los bancos históricos ajenos al desarrollo pasó de 658 a 664 cifras y de 472 a 478 aciertos. En las primeras 360 manos pasó de 83 a 84 cifras con los mismos 57 aciertos de 74B. Son comparaciones exploratorias porque sus fallos motivaron el cambio. No se deben sumar como confirmaciones independientes.

## Decisión y siguiente experimento

Mantener 74B como referencia del laboratorio. Las rutas experimentales quedan desactivadas en la aplicación. La principal oportunidad está en distinguir la pérdida de contraste de una recuperación incompleta, especialmente entre 6 y 9,5 s. Proponemos comparar en el mismo pulpejo una región comprimida y dos referencias no comprimidas con exposición estable y variable, midiendo por separado la retirada, la trayectoria del tejido y el error de color. El primer criterio sería mejorar la separación de recuperaciones y detenciones emparejadas antes de autorizar cifras nuevas.

## Cómputo y trazabilidad

Se ejecutaron 15 entrenamientos en RTX PRO 6000 y 18 en L4. El pico medido fue de nueve GPU simultáneas durante unos 180 s. Se completaron 95.040 pasos y 7.983.360 presentaciones por remuestreo y aumentos a partir de 7.104 secuencias de 1.184 manos. La verificación de época usó 1.248 secuencias de otras 208 manos. Dos redes auxiliares se entrenaron en CPU. Se usaron únicamente tensores sintéticos para la nube.

El cálculo aproximado de cómputo es de USD 1,30 tomando los intervalos de ejecución y USD 2,12 si se incluye toda la espera del cliente. Es una estimación con tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing). No representa una factura ni confirma aplicación de créditos, almacenamiento, tráfico o impuestos. Se verificaron el retiro de los recursos temporales y la restitución de servicios y permisos.

Se realizó una auditoría independiente de las tablas. Al exportar las parejas fue necesario convertir contadores de NumPy a enteros de JSON. Al reunir los candidatos de 75C se distinguieron explícitamente las abstenciones que compartían el texto «juez de color» con las autorizaciones. Las reglas y umbrales sellados se conservaron.

[Reproducir y auditar](Reproducir.md) · [Diseño técnico](Diseno.md) · [Criterios iniciales](Criterios.md) · [Segunda regla](CriteriosB.md) · [Inversión de luz](PlanC.md)
