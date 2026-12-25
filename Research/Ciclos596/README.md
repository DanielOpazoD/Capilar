# Capilar 596–600 · Qué puede aprender una cámara pasiva de 588B

[Visor interactivo local](Capilar600.html) · [Resumen por banco y modelo](Resumen600.csv) · [Predicciones por toma](Predicciones600.csv) · [Protocolo](Plan.md) · [Réplica](Replica600.md)

**588B sigue como referencia global de investigación.** El lector 600 recupera muchas más mediciones que 594 con señales compatibles con la exportación del iPhone. También confunde sombras con recuperación y anticipa algunos cruces. La principal ganancia reproducible proviene del patrón espacial del tejido. Enseñar con 588B aporta una mejora adicional de aciertos, con un balance más incierto.

Todo lo evaluado aquí es simulado. No se usaron videos personales, datos de pacientes ni la reserva 2.1.5. Los cuadros Swift se procesaron en Mac. La aplicación instalada y su motor no se modificaron. No hay validación clínica.

## Qué se mide

Se fecha el primer cruce de la recuperación simulada al 90 % en el pulpejo. El reloj empieza en el primer movimiento de retirada **anotado externamente**. Hay 20 muestras anteriores a la compresión y 101 desde la retirada, a 10 Hz. La observación dura 10 s para confirmar cruces de hasta 8 s. La compresión no se observa en estas series. El centro y los puntos de seguimiento vienen definidos por la simulación o por la captura. Aquí se pone a prueba el cálculo una vez localizada la región. Ni la selección del dedo ni el comienzo automático de la retirada quedan validados.

Un acierto exige error absoluto inferior a 0,5 s. La cobertura cuenta toda cifra en una recuperación, incluso si es errónea. El error absoluto medio (MAE) excluye las abstenciones. Un falso positivo (FP) es una cifra en un control sin cruce. Una anticipación es una cifra de hasta 8 s en un caso con cruce posterior. La abstención no indica prolongación. No se estima una categoría de prolongación, por lo que no hay tasa de falsas prolongaciones evaluable.

## Resultado principal

Cuatro bancos nuevos aportan 2.560 familias con una recuperación, seis controles y una recuperación posterior a 8 s cada una. Los porcentajes de aciertos y cobertura incluyen todas las recuperaciones. Las comparaciones con el profesor cambian también la información disponible.

| Modelo | Aciertos / 2.560 | Cifras | Cobertura | MAE en cifras | Aciertos 6–8 s / 1.600 | Aciertos 7,5–8 s / 640 | FP / 15.360 | Anticipaciones / 2.560 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 594 | 89 | 89 | 3,5 % | 0,064 s | 43 | 7 | 15 | 0 |
| 588B con dos iluminadores simulados | 842 | 844 | 33,0 % | 0,094 s | 388 | 66 | 28 | 2 |
| 600 | 1.374 | 1.403 | 54,8 % | 0,120 s | 748 | 214 | 554 | 21 |
| 600 estricto | 279 | 282 | 11,0 % | 0,091 s | 127 | 20 | 40 | 1 |

600 gana 1.291 aciertos y pierde 6 frente a 594, con una mejora neta de 50,20 puntos porcentuales (intervalo de remuestreo del 95 % de 48,16 a 52,11). Hay 545 FP nuevos y 6 evitados. En las 84 recuperaciones con cifra de ambos, el MAE sube de 0,062 a 0,081 s. **Aumenta la cobertura, empeora la precisión temporal condicionada y no se cumple el objetivo de conservar los FP.** De las 554 alarmas, 310 corresponden a recuperación incompleta compensada por luz, 226 a sombras, 16 a giro y 2 a recuperación detenida.

Frente al profesor, 600 gana 750 aciertos y pierde 218. Entre 628 recuperaciones medidas por ambos, el MAE pasa de 0,090 a 0,094 s. Añade 547 FP y evita 21. Con esta mezcla concreta, 1.374 de las 1.978 cifras totales de 600 fueron aciertos (69,5 %). Para 588B fueron 842 de 874 (96,3 %). Esta proporción depende directamente de cuántos controles se incluyan.

### De dónde sale la mejora

Se continuaron los cuatro pesos del brazo geométrico de 594, redes 8–11. En cada semilla se repitieron los lotes, el calendario de aprendizaje y el criterio de selección de la mejor época. Las columnas nuevas se inicializaron a cero. La fila A ya incorpora nuevas simulaciones, reentrenamiento y otra regla de decisión. La diferencia de A con 594 no aísla ninguno de esos cambios.

| Variante a umbral común | Aciertos | FP | Anticipaciones |
|---|---:|---:|---:|
| A · Continuación de 594 | 1.283 | 731 | 33 |
| B · A más profesor | 1.284 | 727 | 25 |
| C · A más información espacial | 1.476 | 636 | 20 |
| D · C más profesor | 1.533 | 680 | 37 |

Con 3.000 remuestreos emparejados por familia, el efecto medio de las 12 señales adicionales fue **+8,63 puntos de aciertos** (7,23 a 9,98) y −0,46 puntos de tasa de FP. Incluyen gradientes locales normalizados, diferencia centro-periferia, cambio transversal de color, textura y posición. La prueba identifica su contribución conjunta. El efecto medio del profesor fue **+1,13 puntos** (0,39 a 1,82) y +0,13 de FP. La ganancia de enseñar fue de 1 acierto sin estas señales y 57 con ellas. El efecto de enseñar sobre U(2) fue +0,44 (−0,49 a 1,35). Los intervalos describen variación entre familias sintéticas con las redes fijas.

El [profesor](Profesor596.md) entrega su trayectoria, apoyo, aceptación, reloj, dispersión y veto durante el entrenamiento. El veto anula el término de apoyo y la aceptación limita la imitación temporal. Las pérdidas de trayectoria y de la tarea auxiliar conservan información incluso si hubo veto. El profesor recibe luz generada en función del estado latente. El alumno recibe únicamente medidas pasivas durante la inferencia. El procedimiento no demuestra que una cámara real recupere información ausente.

La selección de [598](Criterio598.json) usó 432 familias y 16 perfiles piloto, separados del examen. Eligió los cuatro brazos juntos. La mediana de 16 relojes fecha el T90. El ajuste de color por canal comprueba concordancia y el residuo de los últimos 1,5 s. La dispersión indicada en el lector es orientativa, sin calibración para pacientes. Se conservan los [resultados del ajuste](Desarrollo598.json) y los [resultados detallados](Resultados600.json), incluidas las referencias con corte simple de 0,5.

## Pruebas que cambian la decisión

**Captura Swift a 1080p.** Se generaron cuadros BGRA y se pasaron por el extractor Directa 570. La [primera serie](Cuadros600.md) perdió 37 de 588 tomas. La confirmación perdió 13 de 392. Se incluyen todas las pérdidas. Cada perfil tiene tres variantes positivas que comparten duración. Los 80 perfiles de examen aportan 240 recuperaciones, 660 controles y 80 pendientes. Ningún método anticipó un cruce en estos bancos. Los 16 perfiles piloto se excluyen.

| Banco Swift | 594 | 600 | 600 estricto | 600R |
|---|---:|---:|---:|---:|
| 48 perfiles, aciertos / 144 | 0 | 60 | 7 | Fuera del protocolo |
| FP / 396 | 0 | 20 | 0 | Fuera del protocolo |
| 32 perfiles nuevos, aciertos / 96 | 0 | 42 | 1 | 7 |
| FP / 264 | 0 | 9 | 0 | 0 |

En conjunto, 600 acertó 102 de 240, con 29 FP. Todas sus cifras en recuperaciones tuvieron error menor de 0,5 s. Diez FP fueron copias exactas. Entre 7,5 y 8 s acertó 3 de 36 y 8 de 24. El corte estricto acertó 8 de 240 y tuvo 0 FP de 660. El cero en estos controles no garantiza ausencia de falsos positivos en otras condiciones.

**Confirmación adicional.** Tras observar la concentración de errores en sombras y compensación local se añadió 600R. [Su protocolo](Replica600.md) y su regla se fijaron antes de evaluar las nuevas familias. Solo puede retirar cifras de 600. En el [examen de 960 familias](Confirmacion600.json) los resultados fueron los siguientes.

| Modelo | Aciertos / 960 | Cifras | MAE | FP / 5.760 | Anticipaciones / 960 |
|---|---:|---:|---:|---:|---:|
| 594 | 28 | 28 | 0,054 s | 2 | 0 |
| 588B | 288 | 288 | 0,098 s | 2 | 0 |
| 600 | 506 | 523 | 0,134 s | 190 | 4 |
| 600 estricto | 78 | 78 | 0,084 s | 11 | 0 |
| 600R | 169 | 171 | 0,101 s | 31 | 0 |

**Dependencia de las referencias.** Al sustituir solo la evolución de tres testigos periféricos en [2.560 pares](Sensibilidad600.md), 600 cambió 22 decisiones entre cifra y abstención. En 131 recuperaciones medidas en ambos lados, la mediana del cambio absoluto fue 0,157 s y el percentil 90 fue 0,316 s. El MAE entre todas las recuperaciones medidas de cada banco pasó de 0,126 a 0,211 s. La calidad de la referencia periférica sigue siendo importante.

**Límite de identificación.** En el generador alternativo cada llegada tiene una copia indistinguible. En 320 familias, 600 acertó 6, dio otras 4 cifras erróneas y aceptó 24 controles. En las 240 familias adicionales acertó 8 y aceptó 23 controles. 600R acertó 1 y aceptó 5. Un cambio de umbral no permite distinguir dos causas con idéntica observación. En el [histórico de siete bancos](Historico600.md) se reutilizan deliberadamente algunas señales pasivas. En 2.096 recuperaciones, 11.864 controles y 2.032 pendientes, 588B logró 886 aciertos, 181 FP y 0 anticipaciones. 600 llegó a 842 aciertos, 4.522 FP y 335 anticipaciones. 594 obtuvo 243 aciertos, 1.232 FP y 100 anticipaciones. La multiplicidad artificial no estima la prevalencia en uso real.

**Decisión global.** El [criterio anunciado](Plan.md) U(2) resta del porcentaje de aciertos el de cifras erróneas y el doble de las tasas de FP y anticipaciones. En los cuatro bancos emparejados, 600 supera a 588B por 43,68 a 32,29. La diferencia sigue siendo positiva al ponderar las alarmas por 1 o por 4. Al considerar el número bruto de errores con dos puntos de coste por alarma, 588B gana 780 a 195. El histórico favorece también a 588B en U(2), por 39,22 a −71,99. Como sensibilidad descriptiva, con igual peso para el bloque histórico y el bloque nuevo, 588B obtiene 35,76 y 600 obtiene −14,15. El resultado no justifica reemplazar a 588B. La mejora espacial sí justifica conservar esa información en futuros candidatos pasivos.

**Próxima prueba de mayor valor.** Usar el movimiento de retirada, la deformación durante el contacto y el cambio de textura antes de que el pulpejo quede libre. Grabar controles de sombra con el mismo gesto y sin compresión. Medir el aporte de esas señales frente al lector actual con referencia independiente y separación por persona. El objetivo es romper la equivalencia entre las dos causas que sobreviven en los datos posteriores a la retirada.

## Ejecución local y trazabilidad

Desde Research/Ciclos596, con Python 3.12, NumPy y PyTorch, para leer una exportación Directa 570. El tiempo en microsegundos debe corresponder al cuadro de inicio de retirada. Los 4.000.000 del ejemplo solo aplican al archivo de prueba. El ejemplo contiene una señal deliberadamente ambigua. El lector no acepta MOV convencional ni requiere acceso a la nube.

```bash
source entorno.sh
python3 -B lector600.py ../Ciclos590/ejemplos/par-identico.json --retirada-us 4000000 --version 600
python3 -B lector600.py ../Ciclos590/ejemplos/par-identico.json --retirada-us 4000000 --version 600R
python3 -B lector600.py ../Ciclos590/ejemplos/par-identico.json --retirada-us 4000000 --version estricto
```

El [script completo](reproducir600.sh) evalúa los pesos publicados en una copia limpia de macOS con Apple Silicon, Xcode y las dependencias anteriores. Incluye la serie histórica, que necesita sus generadores de 588. Puede tardar varios minutos y requiere varios GB libres. El cálculo por lotes usó Metal. Las diferencias numéricas entre dispositivos pueden afectar decisiones cercanas al corte. El visor y los CSV se pueden consultar sin ejecutar ningún programa.

```bash
CAPILAR_597=mps CAPILAR_591=mps bash reproducir600.sh
```

Para reproducir el entrenamiento se requieren además los datos de desarrollo. El generador [banco596.py](banco596.py) acepta entrena y verifica, y [maestro597.py](maestro597.py) calcula las dos series del profesor. [preparar597.py](preparar597.py) empaqueta las entradas cuantizadas con paso de 0,0005, etiquetas y pesos originales bajo build/ciclos596/nube. El entrenamiento [597](train597.py) y su [entrada de Cloud Run](nube/entrenar597.py) comprueban las [huellas de los datos](nube/matrices.json). La réplica local con pesos publicados no necesita volver a entrenar. El entrenamiento opcional del bosque de 600R requiere scikit-learn y las 24.576 tomas de entrenamiento.

Se ejecutaron 16 redes × 6.000 pasos × 128 ejemplos en cuatro NVIDIA L4 de Google Cloud. Son 12.288.000 presentaciones repetidas de 24.576 secuencias. Las 2.560 secuencias de verificación se utilizaron para seleccionar los pesos, sin los exámenes. Las cuatro GPU coincidieron durante 161 s en dos regiones. El coste estimado del cómputo con la espera del cliente fue 0,34 USD según las [tarifas de Cloud Run](https://cloud.google.com/run/pricing). Es una estimación del ciclo, sin conciliación de factura, créditos o cargos auxiliares. [Registro de ejecución](nube/Nube.json) y [cierre](nube/Restauracion.json). Se eliminaron los dos trabajos, el depósito y la cuenta temporal. Los 37 servicios y las cuatro asignaciones de cuentas de servicio revisadas coinciden con el estado inicial.
