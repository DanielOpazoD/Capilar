# Capilar 25 · Modelo temporal conjunto

15 de diciembre de 2026. Prototipo local con videos sintéticos. Se mantiene el T90 de color de la aplicación desde el comienzo de la retirada del operador. En el laboratorio la referencia es el T90 de la fracción de sangre programada. El modelo no mide directamente el volumen de sangre. No hay validación clínica ni datos de personas en este experimento.

**Decisión.** Conservar la segunda versión como candidato de investigación. En la confirmación, las mismas 414 lecturas mejoraron de 191 a 230 aciertos. La dependencia del reflejo se redujo, pero aún supera el objetivo de 0,20 s. El seguimiento residual empeoró la posición y el intervalo sigue siendo amplio. La versión de iPhone y el motor Swift no cambian.

## Representación

1. [Escenas](banco25.py). Se vuelve a proyectar la geometría 3D en distintos instantes. Hay traslación, giro e inclinación del dedo, un vecino opcional, retirada con guante o sin él y un foco especular que deriva por la piel. Se interpola radiancia entre poses cercanas. Se usan cuatro cámaras sintéticas y video H.264 con 20, 24 o 30 fps. Los pares rápido y lento comparten escena, tiempos, semilla, perfil, movimiento y exposición programada. El control automático puede reaccionar de forma distinta al propio brillo. La toma quieta congela también el desplazamiento del foco.
2. [Observación ciega](observar25.py). Se preservan los cuadros, el origen del reloj y el control de calidad del lector 24. El seguimiento de la punta aporta una trayectoria por cuadro. Hay 25 parches de pulpejo, 36 de falange y una referencia de fondo. El ajuste usa tiempo real entre cuadros y excluye los primeros 0,16 s sin reiniciar el reloj cuando se descubre el pulpejo. La pose de referencia es la del final. No se reconstruye la deformación de la piel.
3. [Inversión](estado25.py). En cada instante se aproxima el cambio de RGB lineal mediante una plantilla tisular localizada, tres cambios de ganancia global, desplazamiento residual según los gradientes de la imagen y brillo aditivo no negativo por parche. La firma cromática del brillo se estima en los testigos. Se elimina el brillo por complemento de Schur con penalización asimétrica y se resuelve la cadena de estados acoplados en una matriz de bandas. Cuatro iteraciones reducen el peso de observaciones discordantes. Se suavizan los estados y se conserva el error de registro. Es una aproximación linealizada. Si el brillo y la señal local comparten color y localización, el RGB monocular puede ser ambiguo.
4. [Primer candidato](leer25.py). Un bosque ajusta la señal a partir del estado y de los residuos de cada instante. Se entrenó con 15.120 observaciones de 276 videos utilizables. Se combinan estado normalizado (65 %) y corrección aprendida (35 %). Una exponencial estirada estima la recuperación con origen fijo. Se probaron también versiones sin brillo, sin el término residual de movimiento y sin acoplamiento temporal.
5. [Versión conservadora](protegido25.py). La primera versión generó falsas lecturas adicionales. La segunda conserva todas las puertas de aceptación del lector 24 con compensación continua y exige señal suficiente. Dos bosques entrenados con 739 secuencias de 187 escenas interpretan [trayectorias completas](secuencia25.py). Se promedian la duración directa y una corrección multiplicativa del ajuste físico. Solo los métodos que ya daban cifra son elegibles. Esta restricción impide aumentar el número de falsos positivos y también impide aumentar la cobertura.

La revisión de Fable 5.2 motivó el ensayo con duraciones coincidentes, controles de ritmo, parches retenidos y un segundo destello. La decisión del método se tomó antes de cada evaluación. Las versiones, planes y huellas están en Git.

## Diseño y resultados

Se generaron 3.612 videos. Primer entrenamiento 288, piloto 144, calibración 60, prueba 720, réplica 576, segundo entrenamiento 768, confirmación 864 y estrés 192. Las semillas son disjuntas entre bancos. Las variantes de una escena están relacionadas. La puntuación une etiquetas y predicciones tras comprobar archivos e identificadores por SHA-256. No se usó la reserva 2.1.5.

### Primer candidato

[Protocolo](Plan.md) y lector fijados en c2a5557. Todas las comparaciones usan Capilar 24 con compensación continua sobre el mismo banco. Acierto significa error absoluto estricto <0,5 s. La abstención no cuenta como acierto. MAE es el error absoluto medio entre cifras emitidas. Cada cifra sobre un control nulo cuenta como falsa.

| Banco | Lecturas 24 → 25 | Aciertos 24 → 25 | MAE 24 → 25 | Falsas 24 → 25 |
|---|---:|---:|---:|---:|
| Piloto, 96 maniobras | 62 → 73 | 30 → 36 | 0,912 → 0,808 s | 0 → 0 de 48 |
| Prueba, 480 | 306 → 365 | 108 → 148 | 1,077 → 0,950 s | 0 → 6 de 240 |
| Réplica, 384 | 252 → 299 | 135 → 163 | 0,689 → 0,748 s | 0 → 4 de 192 |

En la prueba, retirar el término de brillo bajó de 148 a 117 aciertos. Al reservar cinco zonas para estimar su verde a partir del rojo, el error medio en unidades lineales pasó de 0,03556 sin el término de brillo a 0,02614 con él. Las zonas retenidas sí participan en el seguimiento, la pose y la línea de base final. El error con acoplamiento temporal desactivado fue 0,02613. Sin la corrección residual del movimiento se lograron 156 aciertos. El registro inicial ya sigue la traslación. El error de desplazamiento respecto a la posición final creció de 0,593 a 0,741 píxeles en la prueba. La evidencia respalda sobre todo el término de brillo. [Resultados y ablaciones](resultados.json).

### Confirmación con 72 escenas diferentes

[Segundo protocolo](Segundo.md) fijado en 12156ac. Cada escena tiene ocho recuperaciones y cuatro controles. El CSV y el visor distinguen los métodos de cada ensayo.

| Métrica | Compensación 24 | Temporal 25 conservador |
|---|---:|---:|
| Lecturas | 414/576 | 414/576 |
| Aciertos del total | 191/576 (33,2 %) | 230/576 (39,9 %) |
| Aciertos entre las cifras | 46,1 % | 55,6 % |
| MAE | 0,873 s | 0,679 s |
| Percentil 90 del error | 2,161 s | 1,676 s |
| Falsos positivos | 2/288 | 2/288 |
| Diferencia absoluta mediana al cambiar solo el ritmo del brillo | 1,114 s | 0,602 s |

La diferencia de aciertos sobre el total fue de +6,77 puntos porcentuales. El intervalo descriptivo del 95 % por 10.000 remuestreos de escenas fue de +1,04 a +12,67 puntos. El intervalo de error de la lectura se calibró con 40 cifras de otras 60 escenas, mediante el cuantil de rango superior de los errores absolutos. Su semiancho nominal del 90 % fue de 2,176 s y cubrió 395/414. Es marginal, depende de la distribución del simulador y no garantiza el error individual. No se transfiere a personas.

| Condición | Cifras de 72 | Aciertos 24 → 25 | MAE 24 → 25 |
|---|---:|---:|---:|
| Dedo y foco quietos, reflejo lento | 55 | 15 → 21 | 1,598 → 0,985 s |
| Sin brillo añadido | 58 | 36 → 40 | 0,480 → 0,509 s |
| Reflejo rápido, 1,1 s | 55 | 31 → 34 | 0,540 → 0,502 s |
| Reflejo al doble de velocidad | 52 | 26 → 34 | 0,565 → 0,554 s |
| Reflejo al mismo ritmo que la sangre | 51 | 34 → 30 | 0,524 → 0,592 s |
| Reflejo con el doble de duración | 45 | 10 → 24 | 1,356 → 0,658 s |
| Reflejo lento, 7,2 s | 50 | 18 → 24 | 1,189 → 0,855 s |
| Dos focos y caída no exponencial | 48 | 21 → 23 | 0,816 → 0,802 s |

De 47 parejas rápido/lento con dos cifras comunes, solo 9 respetaron una diferencia ≤0,20 s, frente a 6 con el lector 24. En el intervalo de 2 a 3 s bajaron los aciertos de 30 a 26. En el de 3 a 4 s subieron de 37 a 51. Los dos falsos positivos aparecieron con dos reflejos. El error relativo de posición empeoró de 0,666 a 0,809 píxeles. Los 414 ensayos con señal plana se abstuvieron por diseño. Estirar el reloj por 1,25 produjo una razón mediana de 1,205. Un predictor constante basado en la mediana de entrenamiento acertó 55 veces entre las 414 lecturas. [Informe completo](confirmacion.json).

### Prueba adicional de estrés

Se mantuvo el modelo congelado y se reutilizaron 32 nuevas escenas con tres variantes y sus nulos correspondientes. La base dio 12 aciertos de 32 en el lector 25 y 11 en el 24. Con un movimiento irregular se obtuvieron 10 frente a 6. Con un segundo destello, 9 frente a 8. En ambos cambios, el desplazamiento mediano de la cifra superó 0,30 s en las 19 parejas disponibles. Ambos lectores rechazaron los 96 nulos. Las dos variantes modifican el movimiento frente a la base. [Datos](desafio.json).

## Reproducción local

Desde esta carpeta, con Python 3.12, NumPy, SciPy, scikit-learn, joblib, OpenCV y FFmpeg con libx264 en las versiones de la [ronda 24](../Optica24/README.md). Node comprueba el visor. El segundo argumento es la carpeta de modelos locales de aquella ronda. Se requiere un directorio nuevo para la réplica. Los pesos de joblib se cargan solo desde entrenamiento local de confianza. Los codecs y las versiones de bibliotecas pueden alterar los resultados.

```sh
./reproducir.sh ../../build/r25-replica ../../build/r24
python3 analizar25.py video-sintetico.mp4 lectura.json
```

El análisis individual usa los pesos de build/r24 y build/r25 y escribe un JSON nuevo. Los modelos y los videos sintéticos se conservan localmente fuera de Git. Las gráficas del visor muestran variables intermedias y las 72 parejas de la confirmación. El CSV incluye las 2.352 filas de prueba, réplica, confirmación y estrés. Los campos vacíos indican abstención o que esa versión no se ejecutó en el banco.
