# Capilar 76 · ¿Volvió el color del pulpejo?

**El error medio bajó en las tres pruebas. La ganancia de cobertura no se reprodujo en manos nuevas.** La primera comparación mejoró los aciertos a menos de medio segundo de 44 a 47. En la última comprobación se perdió un acierto. En 44.320 registros no se agregó ningún falso positivo por identidad. Se conservaron los 135 falsos previos, incluidas dos emisiones anticipadas.

**Decisión de investigación** · Mantener el lector de la aplicación sin cambios. Se estudiaron películas simuladas del pulpejo. Esta prueba no mide rendimiento clínico, superioridad frente a un observador humano ni desempeño en el iPhone.

## Cómo leer las cifras

El reloj arranca con el primer movimiento de retirada del operador. La referencia es el instante en que el tejido comprimido alcanza el 90 % de la recuperación simulada. El cálculo es retrospectivo y utiliza señal hasta el cierre a 9,90 s. Una cifra de 3 s no significa que estuviera disponible en ese momento.

- **Cobertura** divide las cifras válidas por todos los cruces, incluidos los que el lector rechazó.
- **Acierto** exige un error absoluto estrictamente menor de 0,50 s. El porcentaje de aciertos usa como denominador las cifras válidas. El error medio absoluto se expresa en segundos sobre esas mismas cifras.
- **Falso positivo** incluye emitir sin cruce o antes del cruce. Se conserva la primera hora de emisión incluso cuando se revisa el tiempo. Se comprueba cada película y variante, de modo que un falso eliminado nunca compensa uno nuevo.
- Una abstención no es un acierto. Las cifras de los relojes internos en controles son propuestas condicionales y no se muestran como mediciones.

## Dos exámenes iniciales y una comprobación independiente

Se fijó 76 antes de abrir las primeras 320 manos. Cada mano aportó dos cruces y cuatro controles ordinarios. Se añadieron variantes ópticas de controles. Después de estudiar los primeros resultados se fijó 76B y se abrieron otras 120 manos. La primera referencia 74B y la última regla anterior 75C dieron los mismos resultados en estas tres pruebas.

| Prueba | Lector | Cifras válidas | Cobertura | Aciertos | Aciertos entre cifras | Error medio |
|---|---|---:|---:|---:|---:|---:|
| Principal | 75C | 42 / 400 | 10,50 % | 30 | 71,43 % | 0,437 s |
| Principal | 76 | 42 / 400 | 10,50 % | 32 | 76,19 % | 0,405 s |
| Réplica | 75C | 26 / 240 | 10,83 % | 14 | 53,85 % | 0,466 s |
| Réplica | 76 | 26 / 240 | 10,83 % | 15 | 57,69 % | 0,445 s |
| Primeras 320 manos | 75C | 68 / 640 | 10,63 % | 44 | 64,71 % | 0,448 s |
| Primeras 320 manos | 76 | 68 / 640 | 10,63 % | 47 | 69,12 % | 0,420 s |
| Primeras 320 manos | 76B exploratorio | 70 / 640 | 10,94 % | 49 | 70,00 % | 0,411 s |
| Últimas 120 manos | 75C | 25 / 240 | 10,42 % | 18 | 72,00 % | 0,553 s |
| Últimas 120 manos | 76 y 76B | 25 / 240 | 10,42 % | 17 | 68,00 % | 0,529 s |

En los dos exámenes iniciales, 76 convirtió cuatro errores en aciertos y perdió un acierto anterior. En 10.000 remuestreos por mano, el intervalo percentil del 95 % del cambio de error medio fue de −0,060 a +0,004 s. El del cambio de aciertos entre cifras fue de −1,61 a +10,98 puntos porcentuales. Ambos admiten ausencia de mejora. Los criterios previos exigían simultáneamente más cifras y más aciertos, sin deteriorar el error ni la fracción de aciertos y sin falsos nuevos. Ninguna de las dos hipótesis cumplió todos los criterios.

### Controles y anticipos

| Películas con las que se puso a prueba la seguridad | Controles | Falsos de 75C | Falsos de 76 | Falsos de 76B | Nuevos |
|---|---:|---:|---:|---:|---:|
| Ordinarios de las primeras 320 manos | 1.280 | 4 | 4 | 4 | 0 |
| Luz temprana en esas manos | 640 | 10 | 10 | 10 | 0 |
| Luz tardía en esas manos | 1.024 | 6 | 6 | 6 | 0 |
| Ordinarios de las últimas 120 manos | 480 | 0 | 0 | 0 | 0 |
| Luz temprana en esas manos | 240 | 4 | 4 | 4 | 0 |
| Luz tardía en esas manos | 384 | 4 | 4 | 4 | 0 |

En las tres pruebas, hubo 4 falsos entre 1.760 controles ordinarios y 24 entre 2.288 variantes ópticas. No hubo anticipos en estas manos. Las variantes reutilizan las mismas películas y no son observaciones independientes. Cero falsos nuevos observados no garantiza riesgo cero fuera del banco.

## El problema con los rellenos lentos

Distribución descriptiva de las 440 manos nuevas. Las primeras 320 se usaron para desarrollar 76B. Se analiza 76, fijada antes de las tres pruebas, para identificar dónde se pierde una medición.

| T90 verdadero | Cruces | Perfil utilizable | Algún reloj acertaba | Selector calibrado acertaba | Cifras emitidas por 76 | Aciertos emitidos |
|---|---:|---:|---:|---:|---:|---:|
| Menos de 3 s | 158 | 101 | 73 | 67 | 35 | 26 |
| 3 a menos de 6 s | 282 | 212 | 130 | 82 | 45 | 28 |
| 6 a menos de 8 s | 252 | 170 | 135 | 79 | 13 | 10 |
| 8 a 9,5 s | 188 | 114 | 41 | 27 | 0 | 0 |
| Total | 880 | 597 | 379 | 255 | 93 | 64 |

La columna «Algún reloj acertaba» necesita conocer la respuesta. El selector calibrado se evalúa antes de decidir si hubo cruce. Las cifras emitidas pueden conservar o revisar una medición previa. Las columnas no representan etapas sucesivas de una única selección.

**En los 188 cruces de 8 s o más**, 74 no llegaron al análisis completo. En los 114 restantes el selector se adelantó en promedio 1,05 s y su error absoluto medio fue 1,08 s. Aunque 27 propuestas acertaban, las 114 incumplían el límite de incertidumbre o acuerdo temporal y 113 fallaban además otro requisito. Quitar un solo filtro no resuelve el problema.

En el total de 880 cruces, 283 carecieron de perfil completo. Entre los 504 rechazos con perfil, 502 fallaron más de un control. La primera causa registrada fue contraste débil en 454, pero coexisten limitaciones. Al admitir únicamente por voto neuronal en las 320 manos iniciales se habrían agregado 60 cifras válidas, 39 acertadas y 100 falsas. El diagnóstico por requisitos simultáneos está en Limites.json y Sensibilidad.json.

Con guantes, 76 acertó 37 de 55 cifras en 444 cruces, frente a 34 de 55 de 75C. Sin guantes acertó 27 de 38 en 436 cruces, frente a 28 de 38. La distribución no permite atribuir la diferencia al guante por sí solo.

## Qué aportaron las tres mejoras

### 1. Separar la luz de las regiones vecinas y del pulpejo

Las 33 redes estiman una referencia desde el anillo exterior y la falange, sin mirar el pulpejo en esa rama. La segunda rama reconstruye el color del tejido por zona. En 1.229 señales utilizables de verificación, restar la falange produjo un error medio de 10,56 unidades de imagen en el canal verde frente al color ideal. La estimación con dos referencias lo redujo a 7,41 y la corrección local a 3,32. El estimador regional final obtuvo 2,13. Son aproximaciones sucesivas dentro de la arquitectura. Estas cifras no comparan dos aplicaciones ni representan segundos.

Una perturbación local cambió el canal observado en 1,01 unidades y la señal corregida en 0,46. La referencia de vecinos se mantuvo invariable por construcción. Una perturbación compartida cambió el sensor en 1,21 y la señal corregida en 0,30. La intervención demuestra atenuación parcial de esas perturbaciones. Otras sombras pueden producir el mismo cambio aparente que el tejido.

### 2. Comparar dónde persiste el cambio de color

El clasificador usa el centro, el borde, la dispersión y los cambios durante 0,75 s. Una red auxiliar utiliza gradientes de color sin recibir el tiempo candidato. En verificación, sobre 409 pares observables, el clasificador espacial ordenó bien 359. La red auxiliar ordenó bien 332, que bajaron a 309 al promediar todas las zonas. Esta última intervención también altera la distribución de las entradas.

En las 320 manos del examen solo 243 de 640 pares tenían ambos perfiles. El voto anterior ordenó correctamente 210, el nuevo 211, la rama espacial 209 y la auxiliar 189. En 130 pares lentos el voto anterior y el nuevo empataron en 109. Distinguir los dos miembros de un par es más fácil que decidir, viendo solo una película, si puede emitirse una cifra.

### 3. Aprender de los desacuerdos

Se entrenaron tres relojes de intervalos superpuestos y uno general por red. El aprendizaje da peso adicional a situaciones en las que solo uno queda a menos de 0,50 s. Con los pesos neuronales fijos, se calibró un segundo selector en control y ajuste con cinco particiones por mano.

Entre los 439 perfiles de recuperación de los primeros dos exámenes hubo 107 casos con un único reloj acertado. Tomar el de mayor peso inicial eligió correctamente 42. El segundo selector eligió 51, pero su mezcla corregida solo acertó en 22 de esos 107. En los 439 perfiles completos la mezcla corregida acertó en 192 frente a 183 de la selección directa. El rendimiento global puede esconder errores precisamente en los desacuerdos.

En una prueba diagnóstica anterior, modificar el rebote manteniendo fijo el T90 desplazó el selector al menos 0,50 s en 2 de 78 pares con perfil en ambas películas. Reducir el contraste al 64 % lo hizo en 12 de 64. Solo un par por intervención conservó una cifra emitida en ambos miembros. Esa muestra no permite establecer estabilidad de las lecturas publicables.

## Por qué se probó 76B

La primera regla rechazó una recuperación de 5,92 s cuyo tiempo candidato era 5,83 s. Los seis ensayos de luz sostenían el cruce, pero tres movían demasiado la hora. 76B exige persistencia de la evidencia espacial y en una de sus rutas limita por separado la mediana y el peor desplazamiento. En las manos ya estudiadas añadió nueve cifras, las nueve acertadas. Dos procedían de los primeros exámenes. En las 120 manos adicionales no añadió ninguna. Este es el motivo para mantenerla como hipótesis de investigación.

| Archivo completo, solo como auditoría | Válidas de 10.320 cruces | Aciertos | Error medio | Falsos totales |
|---|---:|---:|---:|---:|
| 75C | 922 | 657 | 0,403 s | 135 |
| 76 | 931 | 691 | 0,388 s | 135 |
| 76B | 940 | 700 | 0,386 s | 135 |

El archivo incluye desarrollo, pruebas históricas, controles derivados y las tres cohortes nuevas. Sus 44.320 registros incluyen 34.000 controles con 133 falsos y 10.320 cruces con dos anticipos. No constituye una muestra independiente de usuarios. En las tres pruebas nuevas agrupadas, la cobertura descriptiva pasó de 93/880 a 95/880 con 76B, y los aciertos de 62 a 66. La última comprobación independiente tiene prioridad sobre esa comparación.

## Recomendación para la siguiente ronda

Entrenar un estimador que mantenga probabilidad explícita de que el color siga recuperándose al cerrar la ventana. Probarlo contra detenciones y luces locales con los mismos primeros segundos. Evaluar por separado si reconoce un cruce, si puede fecharlo y si conserva el reloj correcto cuando los demás discrepan. Dejar intacto el T90, el límite de diez segundos y la reserva 2.1.5. Antes de considerar un cambio en la aplicación hace falta medir la transferencia a videos reales con una referencia independiente.

## Ejecución y comprobaciones

Se entrenaron 33 redes de once representaciones y tres familias temporales con 7.104 secuencias sintéticas de aprendizaje y 1.248 de verificación. Google Cloud ejecutó quince entrenamientos en RTX PRO 6000 y dieciocho en L4. Hubo nueve GPU simultáneas durante 245 s. Se completaron 87.120 pasos con 7.318.080 presentaciones tras remuestreo y perturbaciones. La red auxiliar de gradientes se entrenó localmente. A la nube se enviaron tensores de simulación y código. El video personal y los exámenes quedaron fuera.

El costo estimado de esta ejecución, incluyendo la compilación, fue de USD 1,78 según la duración de los trabajos o USD 2,32 imputando también toda la espera del cliente. Se usaron las tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing). Las cifras no son una factura ni confirman el uso de créditos. Excluyen posibles cargos por otros servicios y tributos. Se verificó la eliminación de los recursos temporales y la coincidencia de servicios y permisos de cuentas de servicio con el estado inicial.

La auditoría verificó integridad de los 33 modelos, concordancia entre CPU y GPU del Mac, independencia del lote y ausencia de cambios relevantes en los prefijos al modificar cuadros posteriores. Se releyeron 28 MP4 para 76 y diez para 76B con la decisión de entrada guardada. Ambas ramas conservaron su decisión de emisión y discreparon menos de un fotograma de los resultados por lotes. El visor reúne nueve pares ilustrativos seleccionados por su comportamiento. Se probó la reproducción, el cambio de película, las tres capas de color y el diseño hasta 320 píxeles de ancho.

Gemini Neon revisó el diseño con el código y los resultados de la ronda anterior. Se incorporaron el control de independencia óptica, la separación del selector y las pruebas de contraste y rebote. Las dos solicitudes a Fable 5.2 devolvieron un aviso de cuota agotada y no aportaron un dictamen.

[Reproducción y verificación](Reproducir.md) · [Arquitectura](Diseno.md) · [Primera regla](Criterios.md) · [Revisión 76B](PlanB.md)
