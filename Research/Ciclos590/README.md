# Capilar 590–594 · Qué distingue el iPhone sin accesorios

[Visor interactivo](Capilar594.html) · [Protocolo](Plan.md) · [Cierre antes del examen](Cierre593.md) · [Datos por toma](Resultados594.csv) · [Réplica](Replica594.csv)

**Decisión.** Conservar la combinación de 593 como candidata experimental para seguir investigando. Mantener la aplicación instalada y su medición habitual sin cambios. Descartar la regla adicional de luz continua 594C. Todos los ensayos de esta ronda son sintéticos. Ninguna cifra estima rendimiento clínico o la eficacia en el teléfono de una persona.

## Resultado principal

Se compara con el lector de investigación 582, que funciona con la misma captura pasiva. 588B requiere dos iluminadores simulados y ocho subexposiciones por paso. El tiempo cero es la primera retirada programada del operador. El objetivo sigue siendo el primer cruce del 90 % hasta los 8 segundos. Se permiten 2 s adicionales solo para confirmar. Una cifra en un control sin cruce cuenta como falsa alarma. Una cifra en una llegada posterior a 8 s se registra por separado como anticipación. La abstención no significa que el relleno esté prolongado.

| Banco | Aciertos 582 → 594 | De 6 a 8 s | De 7,5 a 8 s | Falsos positivos | Nuevos | Anticipaciones de 594 |
|---|---:|---:|---:|---:|---:|---:|
| Habitual | 19 → 32 / 640 | 15 → 21 / 400 | 3 → 5 / 160 | 10 → 6 / 3.840 | 0 | 0 / 640 |
| Óptica difícil | 3 → 10 / 640 | 3 → 7 / 400 | 1 → 1 / 160 | 0 → 0 / 3.840 | 0 | 0 / 640 |
| Réplica habitual | 19 → 42 / 640 | 13 → 27 / 400 | 3 → 4 / 160 | 12 → 3 / 3.840 | 0 | 0 / 640 |
| [Cuadros Swift](Cuadros594.md) | 0 → 0 / 96 | 0 → 0 / 48 | 0 → 0 / 24 | 0 → 0 / 232 | 0 | 0 / 32 |
| [Segundo simulador](Desafio594.md) | 0 → 0 / 400 | 0 → 0 / 250 | 0 → 0 / 100 | 0 → 0 / 2.400 | 0 | 0 / 400 |

Un acierto exige error absoluto inferior a 0,5 s. En estos cinco exámenes las cifras en recuperaciones válidas de ambos lectores cumplieron esa condición. No se cuentan los controles en el error temporal. El cero de Swift y del segundo simulador viene de abstenerse en todas las tomas, por lo que allí no hay error temporal estimable. [Resultados completos](Resultados594.json) y [réplica con la misma regla](Replica594.json).

**Tres bancos del mismo generador.** Las 1.920 familias suman 15.360 tomas. La cobertura subió de 2,14 % a 4,38 % y quedó sin cifra el 95,62 % de las llegadas. Hubo 43 aciertos ganados y ninguno perdido. Entre los 41 positivos que ambos midieron, el error absoluto medio bajó de 0,058 a 0,045 s. Al incluir los recién aceptados, el error de 594 fue 0,062 s. Los nueve falsos remanentes corresponden a recuperación parcial compensada por iluminación local. Al remuestrear por familia 3.000 veces, los intervalos descriptivos del 95 % del aumento de aciertos fueron 1,09 a 3,13 puntos porcentuales en el banco habitual, 0,47 a 1,88 en óptica difícil y 2,34 a 5,16 en la réplica. Las proporciones reflejan el reparto artificial de causas.

## Las cinco propuestas

1. **590 · Reflejo superficial.** El [simulador](fisica590.py) suma radiancia difusa y un reflejo especular móvil antes de codificar RGB. Se genera otra imagen hipotética con igual iluminación y ruido, retirando el lóbulo especular. Es una aproximación ideal a la separación mediante polarización, sin pérdidas fotónicas ni fuga de polarizadores. La captura normal no incluye esta vía. Una prueba de identidad de canales detectó que la intensidad conservaba azul en lugar de verde. Se corrigió y se regeneraron los bancos antes de entrenar.
2. **591 · Color y aprendizaje.** Se reconstruye la evolución relativa de tres canales en el espacio de logaritmos, con contrastes cromáticos y brillo común. Esto no identifica un espectro físico completo. Se entrenaron cuatro réplicas por representación con convoluciones temporales y GRU. En la rama geométrica una tarea auxiliar predice la diferencia respecto a la imagen sin brillo durante el entrenamiento. Los canales auxiliares se cortan antes de cualquier normalización de la entrada pasiva.
3. **592 · Geometría y referencia individual.** Se proyecta una superficie elipsoidal aproximada, se rota con el giro del teléfono y se siguen textura, brillo, curvatura y desplazamiento del reflejo. La inclinación de la cámara no mide la pose del dedo. Restar un plano elimina gran parte de la componente frontal. Se ajusta una corrección individual con 14 instantes en reposo y se comprueba en los seis siguientes. El [reloj físico](espectro592.py) separa avance en la dirección inicial de color y deriva perpendicular. El bosque de 112 árboles solo usa datos de entrenamiento.
4. **593 · Decisión temporal.** Doce redes pasivas aportan evidencia, ocho aportan el reloj. Dos ajustes físicos evalúan la cola y el acuerdo entre tiempo cromático y tiempo conjunto. Se combinan la revisión de cifras previas y la aceptación de nuevas cifras. El indicador de dispersión no constituye un intervalo calibrado. El [cierre d2d0bb0b](Cierre593.md) precede a la apertura de los resultados. Se preserva el umbral congelado de 1,045.
5. **594 · Aplicación a la señal disponible.** El [lector local](lector594.py) consume el JSON Directa 570 de la compilación 574. Usa el mismo centro y los mismos testigos desde el reposo y un instante de retirada anotado externamente. No utiliza el canal virtual ni activa emisores. Una oclusión al inicio puede impedir la medición. No se ha comprobado el T90 en una captura directa real en esta ronda.

### Qué aporta cada representación

Ablación en 640 llegadas, 3.840 controles y 640 pendientes del banco habitual, con el corte común de las redes sin filtros. Los contrastes no aíslan la aportación específica de la tarea auxiliar frente a la geometría porque cambian juntas.

| Representación | Aciertos / cifras | Error medio | Falsos | Anticipaciones |
|---|---:|---:|---:|---:|
| Color central | 108 / 118 | 0,215 s | 60 | 5 |
| RGB y testigos | 440 / 454 | 0,122 s | 244 | 10 |
| Geometría y aprendizaje auxiliar | 479 / 490 | 0,112 s | 263 | 20 |
| Con acceso a la imagen virtual sin brillo | 485 / 493 | 0,096 s | 234 | 15 |
| Decisión pasiva completa | 32 / 32 | 0,055 s | 6 | 0 |

En Swift la red geométrica sola acertó 29 de 96 y también emitió 21 falsos positivos. El sistema completo obtuvo señal en 90 de 96 llegadas, pasó el control de contraste en 73 y cumplió las condiciones físicas y temporales en 44. Ninguna superó el último corte. El mayor puntaje elegible fue 0,995. El control de confianza concentra el rechazo, pero bajar el umbral expone errores de atribución.

### Dos comprobaciones adicionales en Swift

- **[594B · Zonas fijas](Cuadros594B.md).** La lectura parcial recuperó las 22 señales incompletas con 10 o 12 zonas centrales, sin inventar valores. Ninguna dio una cifra adicional. Los dos perfiles recuperados compartían desfase espacial nulo. Al ocultar una o tres zonas en las 338 tomas completas tampoco hubo cifras finales. Las tres variantes se etiquetan por separado en el CSV y no aumentan la muestra.
- **[594C · Luz integrada](Plan594C.md).** Se añadió una segunda regla que exige cámara quieta, comparación ambiente/LED y acuerdo del reloj verde bajo dos hipótesis de iluminación. El primer banco se utilizó para elegirla. Se cerró en 9506af88 antes de evaluar las dos series nuevas.

| Captura 1080p generada y procesada por Swift | Aciertos / cifras con 594C | Llegadas | FP de 582 → 594 → 594C | Anticipaciones de 594C |
|---|---:|---:|---:|---:|
| [Ajuste](Luz594-cuadros.json) | 5 / 5 | 96 | 0 → 0 → 0 / 232 | 0 / 32 |
| [Réplica](Luz594-segunda.json) | 3 / 5 | 96 | 0 → 0 → 1 / 232 | 0 / 32 |
| [Compensación local](Luz594-mixtas.json) | 5 / 5 | 32 | 1 → 0 → 0 / 32 | Sin pendientes |

En las tres series, 594 sin la segunda regla se abstuvo en las 224 llegadas. En la réplica 594C fechó dos variantes del mismo perfil a 6,29 y 6,31 s con T90 de 5,72 s. Además aceptó una llegada a 7,62 s y su control idéntico, asignando 7,55 s a ambas. Los dos archivos de señal coinciden byte por byte. La luz previa y el giroscopio tampoco resuelven esa ambigüedad. El resultado impide adoptar 594C. En el segundo simulador cada llegada tiene una copia idéntica y 582 se abstiene. Allí cualquier cifra nueva en un positivo obliga a una falsa alarma nueva en su copia.

**Siguiente prueba de mayor valor.** Registrar con el iPhone sin accesorios la evolución de la zona comprimida durante el contacto y la retirada, con tiempos anotados y referencia independiente de recuperación. Comparar con sombras sin compresión del mismo pulpejo. Medir primero si el gesto y el cambio local de textura distinguen esas causas antes de ajustar otro umbral. Las simulaciones actuales fijan el inicio y ocultan la fase de compresión. No pueden responder esa pregunta.

## Reproducción y límites

Cuatro NVIDIA L4 de Google Cloud ejecutaron 16 redes × 4.800 pasos × 128 ejemplos por paso. Son 9.830.400 presentaciones repetidas de 24.576 series, con otras 2.560 de selección y 6.400 de ajuste local. [Recibo de ejecución](nube/Nube.json) y [restauración del proyecto](nube/Restauracion.json). Se eliminaron dos trabajos, un depósito y una cuenta temporal. Solo se enviaron código y matrices sintéticas. La comprobación de servicios y asignaciones IAM de cuentas de servicio no mostró diferencias al cierre.

En macOS Apple Silicon con Xcode, Python 3.12, NumPy y PyTorch, ejecutar desde Research/Ciclos590 en una copia limpia. Para el ejemplo y los exámenes se incluyen los pesos y el bosque. El entrenamiento opcional del bosque requiere además scikit-learn. La prueba de lectura utiliza exactamente una de las dos señales sintéticas idénticas del visor.

```bash
export CAPILAR_PYTHON=python3
source entorno.sh
"$P" -B lector594.py ejemplos/par-identico.json --retirada-us 4000000
"$P" -B -m unittest pruebas590f pruebas591 pruebas592 pruebas594d pruebas594
CAPILAR_591=mps bash reproducir594.sh
```

Para una exportación propia, el argumento es el cameraUS exacto del cuadro de primer movimiento, en microsegundos. La cifra del ejemplo no es un valor por defecto. El programa exige dos segundos de reposo y diez desde la retirada. Un MOV convencional no contiene este formato. La opción de lectura parcial se activa con --parcial. El ensayo descartado 594C solo está disponible en el programa de evaluación. La reproducción completa genera archivos en build/ciclos590, incluye pruebas de captura y exige que esa carpeta no exista al comenzar. Las decisiones pueden variar marginalmente con las bibliotecas y el dispositivo de cálculo. El lector y el visor funcionan localmente.
