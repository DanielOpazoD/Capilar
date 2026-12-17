# Capilar 47 · Los primeros diez segundos

**El objetivo es identificar la recuperación óptica del mismo pulpejo y dar una respuesta útil antes de agotar el plazo.** La retirada visible inicia el reloj. El T90 sigue siendo el tiempo hasta el 90 % de la recuperación óptica estimada. Si acabó la ventana y el modelo no confirmó nada, se desconoce cuánto tardó. Un video de 40 s puede contener un relleno de 2 s.

[Qué medimos y qué falta demostrar](Criterio.md) · [Diseño y enmiendas](Plan.md) · [Resultados completos](datos/Resultados47.json)

Los ensayos son simulaciones locales. Los porcentajes no indican rendimiento en pacientes. El motor de investigación 47 funciona en Python. La aplicación de Mac y la de iPhone conservan su algoritmo de señal. Se cambió en ambas la presentación de los resultados largos.

## La comparación que importa para este uso

Dos series de 960 MP4 sintéticos, 480 manos en total. Se comparan 46 y 47 congelados sobre exactamente los mismos videos. Se cortaron las imágenes que recibía el lector a los 8 y a los 10 segundos de la retirada del simulador. El lector detecta el inicio por su cuenta. Las ventanas se superponen y no se suman. El generador incluye casos de 1,1 a 8 s en seis estratos de duración y curvas con pausa que pueden cruzar después, siempre antes de 10 s. Hay 960 tomas sin cruce. Se trata de un diseño de contraste, no de una distribución clínica de prevalencia.

| Plazo y modelo | Cruces ya ocurridos | Cifras tras el cruce | Cobertura | Error medio en esas cifras | Aciertos <0,50 s | Falsos totales |
|---|---:|---:|---:|---:|---:|---:|
| 8 s · 46 | 896 | 177 | 19,8 % | 0,584 s | 115 | 8 |
| 8 s · 47 | 896 | 177 | 19,8 % | 0,577 s | 116 | 8 |
| 10 s · 46 | 960 | 244 | 25,4 % | 0,759 s | 132 | 13 |
| 10 s · 47 | 960 | 251 | 26,1 % | 0,741 s | 140 | 13 |

Un cierre cuenta para cobertura si se emite tras el cruce del simulador, incluso si la fecha estimada tiene mucho error. A los 10 s se emitieron 264 cifras y hubo 1.656 abstenciones. **140 de las 960 recuperaciones obtuvieron una cifra con error inferior a medio segundo (14,6 %)**. De las 251 emitidas tras el cruce, el 55,8 % alcanzó esa precisión. Hubo 12 cierres en 960 negativos y uno prematuro en una recuperación. Son las mismas tomas falsas en ambos modelos. A 8 s todavía faltaban 64 cruces y los dos modelos tuvieron siete cierres en negativos y uno prematuro.

En las 244 cifras comunes a 10 s, el error medio pasó de 0,759 a 0,734 s. Con 5.000 remuestreos por mano, el intervalo descriptivo del 95 % para el cambio fue de −0,052 a −0,003 s. La diferencia de siete confirmaciones tuvo un intervalo de +2 a +12 y la de ocho aciertos de +3 a +14. Este resumen reúne dos experimentos bajo un mismo generador. Conservar los mismos falsos aquí no garantiza que no aumenten con otros videos.

| Subgrupo de 47 a 10 s | Cruces | Confirmaciones | Aciertos <0,50 s |
|---|---:|---:|---:|
| Evolución continua | 672 | 205 | 138 |
| Pausa y reanudación | 288 | 46 | 2 |
| Con guante | 450 | 127 | 72 |
| Sin guante | 510 | 124 | 68 |
| Tres dedos | 258 | 41 | 22 |

Los subgrupos se superponen. Solo 119 de 960 tuvieron error <0,50 s y menos de 5 s de demora desde el cruce. Tras una pausa solo lo consiguió uno. El T90 de referencia es conocido aquí porque se programó la curva. En un paciente, el momento en que se estabiliza el color también es incierto.

### Qué pasó al cambiar únicamente el reflejo

En la primera serie se cruzaron dos factores en 96 manos. Cada una tiene versiones con o sin blanqueamiento seguido de recuperación y con o sin reflejo local móvil. Se mantienen movimiento de cámara, mano, duración y ruido de origen. En los pares con recuperación, 47 confirmó **47 de 96 sin reflejo añadido y 10 de 96 con él**. Solo ocho obtuvieron cifra en ambos videos. En cuatro de esas ocho parejas, la cifra se desplazó al menos medio segundo sin cambiar la recuperación latente.

En una prueba diferente se entrenaron dos clasificadores de presencia con las primeras 48 manos y se reservaron otras 48. Para comparar al mismo tiempo los cuatro destinos y las mismas señales, se utilizaron las 43 manos de ajuste y 41 de examen con los cuatro mapas completos. Se excluyeron 12 familias. Estos porcentajes se refieren a 164 tomas evaluables y no son los aciertos de T90.

| Pregunta a los 8 s | Brillo medio | Brillo y color por región | Además, distribución entre puntos |
|---|---:|---:|---:|
| ¿Se simuló recuperación tras blanqueamiento? | 79,9 % | 95,1 % | 93,3 % |
| ¿Se añadió un reflejo local? | 75,0 % | 81,7 % | 92,7 % |

El modelo espacial detectó 79 de 82 reflejos y marcó 9 de 82 ausentes. Con color fueron 54 de 82 y dos falsas alarmas. La mejora en acierto total al añadir espacio fue de 11 puntos, con intervalo por mano de 3,7 a 18,9 puntos. Para el tejido, los falsos aumentaron de 4 a 7 y el intervalo del cambio de acierto incluyó cero. El modelo espacial se conserva para estudiar el reflejo. No se le permite validar una medición.

### Qué pasó con la predicción continua

Cada medio segundo con seguimiento válido, cuatro redes temporales causales anticipan cuánto cambiará el contraste en cuatro zonas dentro de 1, 2 y 4 s. Al vencimiento se resta el cambio previsto del observado. Solo entonces puede aprovecharse la discrepancia para reconocer avance, discordancia, pausa o posible reanudación. Un hueco de seguimiento queda sin comprobar. Los pronósticos que no vencen no pueden confirmar un T90.

Un segundo par de redes compara el avance simulado futuro con el que se esperaría solo por el tiempo transcurrido. Se puntúan los plazos ya completos antes de los 10 s con emisión antes del cruce o en negativos. Cada video tiene el mismo peso. Solo el simulador permite comprobar el avance latente y el instante real de cruce. En una cámara se puede verificar el cambio de contraste.

| Plazo | Videos utilizables de 960 | Error del avance en puntos, reloj → señal | Brier del cruce, reloj → señal |
|---|---:|---:|---:|
| 1 s | 735 | 2,53 → 2,35 | 0,195 → 0,189 |
| 2 s | 735 | 4,29 → 3,98 | 0,283 → 0,268 |
| 4 s | 687 | 7,39 → 6,55 | 0,354 → 0,321 |

Brier mide el error cuadrático de una probabilidad. Menor es mejor. A 4 s el supuesto de cambio cero dio 6,92 puntos de error. La diferencia de la red frente a ese control incluyó cero. La primera señal anatómica del laboratorio se busca entre los segundos 7 y 13 del archivo, lo cual deja sin pronóstico anticipado a parte de los rellenos rápidos. Un pronóstico acertado del color puede coincidir con una recuperación del tejido mal estimada.

### Qué descartamos

En los primeros 960 videos, a los 10 s hubo 118 → 123 confirmaciones, 60 → 62 aciertos, 9 → 9 falsos y error medio de 0,770 → 0,790 s. Los 123 cierres positivos de 94 manos se usaron después para entrenar el ajuste de tiempo 47C. **Solo la segunda serie de 960 videos sirve para evaluar 47C**. Los lectores 46 y 47 permanecieron congelados en ambas series.

| Segunda serie a 10 s | Confirmaciones | Aciertos <0,50 s | Error medio | Falsos |
|---|---:|---:|---:|---:|
| 46 | 126 | 72 | 0,749 s | 4 |
| 47 | 128 | 78 | 0,694 s | 4 |
| 47C | 128 | 68 | 0,657 s | 4 |

47C mantuvo la hora de emisión y ajustó la estimación usando solo datos ya disponibles. En las 23 reanudaciones con cifra bajó el error de 1,84 a 1,48 s. Perdió 11 aciertos en los casos continuos y recuperó solo uno en las pausas. Se descarta como sustituto general. El criterio se fijó antes de evaluar esas nuevas manos.

## Estudio anterior de estrés, fuera de la ventana de uso

El primer examen tenía 333 de 480 cruces de 10 s o más. Permitía emitir hasta casi el final de un archivo de 40 s. El ejemplo de la captura estaba en el segundo **28,5 del archivo**, 25,17 s después de iniciar la retirada. Tenía un T90 programado de 25,73 s. Se retiró de la portada. Estas pruebas no se mezclan con el resultado práctico.

| Serie anterior | Confirmaciones de 46 → 47 | Aciertos <0,50 s | Falsos | Error en casos comunes |
|---|---:|---:|---:|---:|
| Principal, 768 videos | 200 → 209 de 480 | 22 → 26 | 9 → 9 | 2,046 → 2,002 s |
| Reflejos tardíos, 192 | 36 → 36 de 96 | 5 → 5 | 3 → 3 | 2,080 → 2,003 s |
| Réplica, 384 | 90 → 92 de 240 | 16 → 21 | 5 → 5 | 1,695 → 1,626 s |

En el primer examen las nueve lecturas adicionales contenían solo un acierto <0,50 s. En la mano 1471136 se eligió el modelo de reanudación aunque la curva real era continua. Se informó 16,18 s para 6,05 s. El contraste seguía aumentando en las cuatro señales tras el cruce del simulador. El error de 10,13 s superó incluso el semiancho técnico de 8,03 s. La incertidumbre que informa el modelo no constituye garantía.

- A 4 s, el error del contraste en el primer examen fue 1,33 para la red, 1,71 para el reloj y 2,10 para persistencia. La banda nominal del 90 % cubrió el 91,7 % de las observaciones y bajó al 75,1 % con reflejos tardíos.
- Se generaron además 192 videos para aislar el efecto de añadir un destello. En las 90 parejas evaluables que contenían su inicio a plazo de 4 s, la banda pasó de cubrir el 86,0 % sin destello al 21,3 % con él. Adaptarla con errores pasados elevó esto a 22,5 %. Al promediar toda la toma con reflejo, el ancho aumentó de 10,28 a 17,48 y la puntuación CRPS empeoró de 2,91 a 3,07. La ampliación no se adoptó.
- En 480 parejas del primer examen coincidieron los pronósticos de 7.107 visitas durante los tramos compartidos. En las tres series se repitieron las decisiones de 47 sobre MP4 físicamente recortados. Los controles de sustitución del futuro se detallan en el JSON. Se verifica la identidad en la región de contacto, sin dar por probada la continuidad de cada punto.
- La variante sin retroalimentación obtuvo 208 confirmaciones y 30 aciertos en el primer examen, frente a 209 y 26 con ella. Esto impide atribuir a la comprobación continua por sí sola la mejora del T90. El piloto 47B aumentó los aciertos a 34 con 8 falsos, pero con reflejo perdió un acierto frente a 47. Ambos quedan como comparadores.

## Aplicaciones y reproducibilidad

En Mac e iPhone el resumen puede mostrar **≥10 s**, o **≥8 s** si hay entre 8 y 10 s de seguimiento. Se exige una cifra admitida, meseta estable, ausencia de conflictos y que tanto el extremo inferior del intervalo del cruce como el del ajuste alcancen el límite. Si existe incertidumbre se evita afirmar prolongación. Una toma rechazada conserva su rechazo. El límite de presentación no modifica el algoritmo de fondo, el cronometraje, los detalles técnicos ni el CSV. Las aplicaciones analizan el archivo completo y no dan todavía una alarma en tiempo real. Una respuesta que requiera fotogramas posteriores al plazo no se considera disponible dentro de él.

El visor local **Explorar.html** muestra siete ejemplos cortos seleccionados, con 86 centros de muestreo y el reloj desde la retirada. Para comprobar un pronóstico, elegir el plazo y pulsar **Comprobar**. La tabla **Ventana.csv** incluye la primera serie y **Replica.csv** la segunda, una fila por video, plazo y método. **Mediciones.csv** y **Pronosticos.csv** corresponden a los ensayos anteriores. El ZIP del visor debe descomprimirse manteniendo la carpeta de clips.

Desde la raíz del proyecto, con el entorno local de Python, FFmpeg y los pesos de las rondas anteriores disponibles, se puede analizar un video y guardar un registro nuevo. La herramienta de investigación conserva la historia completa del archivo para auditoría.

```sh
cd Research/Innovacion47
export PYTHON="$PWD/../../../work/env/bin/python"
. ./entorno.sh
"$PYTHON" seguimiento47.py /ruta/video.mp4 /ruta/registro-nuevo.json
"$PYTHON" pruebas47.py
```

Para reproducir las fases en el equipo de desarrollo, los siguientes programas se ejecutan en orden. Las cachés de entrenamiento de 44 y 45 y las de desarrollo de 46 son requisitos. La monitorización interna y la calibración separaron 158 manos del curso temporal. Los sellos SHA-256 verifican los pesos del examen, que pueden cambiar al reentrenar con otras versiones de los paquetes. Las grabaciones personales y la reserva 2.1.5 quedaron fuera del estudio.

```sh
for fase in datos entrenar desarrollo visitas aprender_fases calibrar rapido evaluar_dev \
  banco reflejos examen auditar resumen intervencion bandas avance replica ensayo recortes \
  mapa huella plazo practica fechado replica_corta resultado_corto conjunto panel pruebas entrega
do
  "$PYTHON" "${fase}47.py" || break
done
```

Para las pruebas del visor, usar Node con playwright-core y Google Chrome. Las variables Y y U deben apuntar a la carpeta de entrega y a build/r47. El paquete de parámetros incluye solo los pesos adicionales de esta ronda. No es una instalación autónoma. Los modelos nuevos no se distribuyen con las aplicaciones nativas.
