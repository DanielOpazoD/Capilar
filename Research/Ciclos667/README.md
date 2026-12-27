# Capilar 667–675 · Corregir el reloj sin dar por recuperado el tejido

[Comparación interactiva](Capilar674.html) · [Examen final](Balance674.csv) · [Comprobación individual y Swift](Verificacion674.json) · [Ensayo con luz controlada](Luz670.md)

**674 pasa a ser el lector de investigación para Directa 570 del iPhone sin accesorios.** Conserva la decisión de 663C sobre si hay evidencia suficiente. Solo corrige los tiempos que ya se podían medir. 588B sigue siendo la referencia para dos iluminadores. No se instaló software ni se grabaron personas en esta ronda. Los datos son simulaciones de señales o imágenes sintéticas.

## Examen inicial

Se reservaron 3.072 familias con 55.296 tomas. Hay varias exposiciones de la misma familia. Las cifras de la tabla describen ese diseño experimental y no estiman la frecuencia de resultados en una población. El reloj empieza en el primer movimiento de retirada, que se proporciona al lector junto con el lugar examinado. Se observan hasta 10 s para confirmar retrospectivamente el cruce del 90 % ocurrido hasta 8 s. Una abstención no clasifica el relleno como prolongado.

| Indicador | 663C | 674 |
|---|---:|---:|
| Llegadas con cifra de 7.680 | 2.079 (27,07 %) | 2.079 (27,07 %) |
| Aciertos con error menor de 0,5 s | 2.031 | 2.044 |
| Cifras con error de 0,5 s o más | 48 | 35 |
| Error absoluto medio en las 2.079 llegadas con cifra | 0,10847 s | 0,10319 s |
| Aciertos en 4.764 llegadas de 6 a 8 s | 1.026 | 1.034 |
| Aciertos en 1.779 llegadas de 7,5 a 8 s | 267 | 269 |
| Cifras en 39.936 controles sin cruce | 210 | 210 |
| Cifras prematuras en 7.680 llegadas posteriores a 8 s | 23 | 23 |

La diferencia de error medio fue −0,00529 s. El intervalo percentil del 95 % por 2.000 remuestreos de familias fue de −0,00743 a −0,00332 s. La mejora puntual supera por poco el requisito de 0,005 s, y el intervalo incluye beneficios menores. Hubo 13 correcciones que pasaron a ser aciertos y ninguna pérdida de aciertos en este examen. Ocho familias consiguieron su primer acierto. La identidad de todas las cifras se mantuvo. El [criterio acordado antes del examen](Plan674.md) y el [resultado](Decision674.json) se conservan juntos.

**Dónde mejora y dónde retrocede.** Once de los trece nuevos aciertos proceden de la simulación de iluminación nueva, con muy baja cobertura (174 de 1.536 llegadas). Allí el error baja de 0,248 a 0,191 s. En el grupo general de la mezcla histórica pasa de 0,0918 a 0,0890 s con 1.049 lecturas de 2.304. En otras luces aumenta de 0,1002 a 0,1026 s sin perder aciertos. En la mezcla histórica completa la mejora es de 0,00049 s, con intervalo que incluye cero. Cerca de 8 s solo se miden 277 de 1.779 casos. El nuevo estudio es más heterogéneo que el de 665. Comparar sus porcentajes globales sin poner ambos lectores en las mismas escenas induce a error.

**Comprobación independiente de la ruta por lotes.** Se repitió la inferencia de 437 tomas individuales, incluidas las 13 transiciones y las 233 alarmas y anticipaciones. La diferencia numérica máxima fue 0,0000011 s. En la prueba histórica del extractor Swift con 1.176 secuencias de imágenes sintéticas se mantuvieron 147 aciertos de 288 llegadas y el error de las cifras pasó de 0,0678 a 0,0555 s. Es un banco ya examinado y excluido del entrenamiento del corrector. No acredita rendimiento en pacientes, en teléfonos físicos ni al seleccionar automáticamente el dedo.

## Réplica y balance conjunto

Se evaluaron otras 1.536 familias sin recalibrar el reloj, de acuerdo con el [plan de réplica](Replica674.md). En esas [27.648 tomas](Replica674.csv), el error medio se redujo en 5,19 ms, con intervalo de 2,22 a 8,20 ms de mejora. De 990 mediciones, siete se convirtieron en aciertos y tres dejaron de serlo. En el grupo de 6 a 8 s hubo un acierto neto adicional. Se reprodujo la dirección del beneficio, con menos aciertos netos por cada mil cifras que en el primer examen.

| Las dos pruebas juntas | 663C | 674 |
|---|---:|---:|
| Cifras en 11.520 recuperaciones hasta 8 s | 3.069 (26,64 %) | 3.069 (26,64 %) |
| Aciertos con error menor de 0,5 s | 2.992 | 3.009 |
| Errores de al menos 0,5 s | 77 | 60 |
| Error medio absoluto sobre esas 3.069 cifras | 0,10980 s | 0,10455 s |
| Aciertos en 7.143 recuperaciones de 6 a 8 s | 1.520 | 1.529 |
| Aciertos en 2.656 recuperaciones de 7,5 a 8 s | 394 | 397 |
| Falsas alarmas en 59.904 controles | 321 | 321 |
| Anticipaciones en 11.520 cruces posteriores a 8 s | 39 | 39 |

El [conjunto de 4.608 familias](Conjunto674.csv) suma 82.944 tomas correlacionadas. El error medio disminuye en 5,26 ms (intervalo por familia de 3,56 a 7,02 ms). Mejoran 1.592 cifras y empeoran 1.477. Con el criterio de 0,5 s hay 20 aciertos ganados y 3 perdidos. La detección la sigue decidiendo 663C, lo que explica la cobertura idéntica y la persistencia de las mismas alarmas.

El beneficio depende de la mezcla. De los 17 aciertos netos, 12 corresponden a la luz nueva y 5 al grupo general. En otras luces el error medio aumenta 2,70 ms sin pérdida neta de aciertos. En las condiciones históricas de cámara el error cambia −0,31 ms en base, −0,69 ms con cambio de tono y +0,17 ms con deriva. En las tres, el intervalo de la diferencia incluye cero. El buen resultado global por sí solo no permite anticipar cuánto mejoraría una captura real.

La [auditoría por toma](Cambios674.csv) también revisa el indicador informativo de cercanía a 8 s (desde 7,2 s). Ocho recuperaciones entran en esa franja y seis salen. Dos controles que ya daban una falsa alarma pasan a esa franja. Ninguna anticipación cambia de franja. El lector expone tanto `cercaDe8_663C` como `cercaDe8` para revisar estos casos.

## Qué se probó

- **667.** Se cruzaron cuatro estados de tejido con dos condiciones de luz. En cada familia se conservan la perturbación, el ruido y la pose al cambiar de recuperación. El control parcial se detiene entre el 80 % y el 90 %. Las cuatro posibilidades incluyen también la ausencia de blanqueamiento y un cruce posterior al horizonte. Se reservó una combinación de borde móvil y memoria de cámara. El [generador](factorial667.py) trabaja en el espacio de contrastes relativos, sin renderizar vídeo. El T90 corresponde a la media de las fracciones de las 13 zonas. El generador histórico 590 las pondera por amplitud.
- **668 y 669.** Cada red recibe mapas de 21 zonas, 20 muestras previas y 101 desde la retirada, textura y pose. Usa convoluciones temporales dilatadas y predice una distribución en intervalos de 100 ms. Ante censura a los 10 s solo se usa la masa posterior conjunta. La pérdida no identifica por separado una recuperación muy tardía y una que nunca ocurra. 669 añade supervisión de contraste tisular, movimiento, residuo óptico y trayectoria. El residuo incluye ruido y procesado. No representa una medición independiente de la luz. Los pares se usan al entrenar. En la lectura solo entra una toma.
- **670.** [Una fuente controlada simulada](Luz670.md) permitió mejorar de 75 a 344 aciertos en 1.024 llegadas con movimiento y luz independiente, con pérdidas en quietud. Con compensación compartida del 50 % aparecieron 13 falsas alarmas y 14 anticipaciones. No se presupone que la conmutación sea viable en iPhone. La captura física quedó intacta.
- **671.** El [corte de calibración](Cortes671.json) eligió 668 para rescatar abstenciones. En el [examen inicial](Balance671-test.csv), sin las copias exactas, sumó 19 aciertos pero también [dos falsas alarmas en recuperaciones parciales compensadas](Causas671-test.csv) y ningún acierto lento adicional. Se descartó. El umbral era conservador porque también contemplaba errores sobre aciertos anteriores. La [reconstrucción de 669](Color671-test.csv) redujo el error del contraste central de 0,0961 con compensación de anillo a 0,0404 en unidades de 22 × Δlog(R/G). Una mejor reconstrucción media no basta para atribuir el final de la recuperación. Las copias exactas tienen idénticas entradas y decisiones aunque cambie la verdad programada.
- **672.** Vetar cifras de confianza muy baja evitó una anticipación en el primer examen y ninguna en la réplica. Faltó reproducibilidad. El lector activo no usa este veto.
- **673.** El [ajuste lineal robusto](Ajuste673.json) ganó 12 y 10 aciertos netos en [examen](Reloj673-test.csv) y [réplica](Reloj673-replica.csv). Sin embargo, en el conjunto [histórico 664–665](Transferencia673.csv) perdió 21 aciertos netos en 7.588 cifras. El error subió de 0,0984 a 0,1198 s, sobre todo con otras luces. Por ello se abandonó como corrección general. Las comparaciones de 671–673 corresponden a conjuntos distintos del examen final y pasaron a desarrollo.
- **674.** Se compararon conservar 663C, una corrección lineal, 96 árboles aleatorizados y una combinación. Se eligieron [los árboles](Reloj674.json) por menor error medio en cinco pliegues sin familias compartidas. Hubo 10.307 cifras de desarrollo en 6.284 familias. La corrección usa diferencias de tiempo y masa de las redes alrededor de su mediana, se limita a ±0,25 s y nunca admite ni retira una toma. No se usaron los identificadores, el generador o el tipo de luz como predictores. La regla y los pesos se guardaron antes del nuevo examen. Tras advertir que una muestra sistemática de controles coincidía con una única franja temporal, se completaron todos los controles sin cambiar el modelo.

## 675 · Por qué cambia la cobertura

La [auditoría de la iluminación](Deriva675.md) separa la corrección del tiempo de la decisión de medir. En 512 familias nuevas, al aumentar solo la amplitud de la perturbación, las cifras cayeron de 192 a 38 y aparecieron falsas alarmas en controles antes rechazados. El experimento mantiene el modelo congelado.

## Uso y reproducción

Desde esta carpeta, con Python, NumPy, PyTorch y las dependencias del lector histórico instaladas, se puede evaluar la reserva sin GPU de pago. Si hay MPS disponible, se usa para las redes nuevas. La ruta individual devuelve también el tiempo previo y la corrección. El ejemplo contiene una señal sintética ambigua.

```bash
source entorno.sh
"$P" -B ../ModeloActual/actual.py ../Ciclos590/ejemplos/par-identico.json --retirada-us 4000000
bash reproducir674.sh --pruebas
bash reproducir674.sh --examen
"$P" -Bu replica674.py
"$P" -Bu auditar674.py
```

Las opciones `--pruebas` y `--todo` requieren scikit-learn. Para `--todo` también se necesitan las predicciones y señales archivadas de 664–665. [El script](reproducir674.sh) detalla las rutas. Se evalúan los pesos publicados aunque se reproduzca el entrenamiento local del corrector. Las diferencias entre plataformas pueden modificar el último decimal. Las tablas se escriben en build/ciclos667. El directorio de evaluación debe estar libre de matrices de intentos anteriores si se modifica el generador.

Para las redes 668 y 669 se usaron cuatro NVIDIA L4 en Google Cloud Run, dos semillas por arquitectura, 12.000 pasos por red y lotes de 128. Las dos arquitecturas compartieron los mismos grupos de entrenamiento por semilla. Las 6.144.000 presentaciones incluyen repeticiones de 49.152 familias simuladas. [El manifiesto](nube/Manifest669.json) identifica el código enviado y los pesos se validan en las pruebas. El [coste de cómputo estimado](nube/Nube.json) fue de unos US$0,31 incluyendo espera, sin conciliación de factura, almacenamiento o impuestos. Se [verificó la retirada](nube/Restauracion.json) de recursos temporales y la restauración de servicios y permisos.
