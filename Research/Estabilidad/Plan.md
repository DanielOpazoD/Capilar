# Evaluación de Capilar 2.1.6

El punto de partida es 88ca7d2. Se mantienen el cruce de 90 %, el primer movimiento y las coordenadas del sitio. El ajuste es secundario. Se distingue entre un resultado numérico con intervalo, un intervalo solo y una abstención. El color estable y la precisión suficiente para mostrar un número son decisiones distintas.

- El laboratorio utiliza T de 1, 2, 3 y 5 s, formas 0,85, 1 y 1,7 y finales a 1, 1,5, 2 y 3 T. Se exige que ningún resultado puntual se aleje más de 0,15 s o 5 %, el mayor. Se informa toda abstención.
- La serie 6 y los pares de distinta duración sirven para desarrollar el método. La reserva histórica de 2.1.5 se conserva como regresión, sin seleccionar los umbrales con ella. La serie 7 calibra las escalas de los intervalos por separado para cada corte y para el ajuste. Se usa el máximo de las desviaciones relativas de las variantes de una escena con lectura ordinaria. El cuantil de trabajo es 0,90. Las variantes de una escena no son ensayos independientes.
- Tras fijar el código se abre la serie 8, con semillas nuevas en las tres familias de escenas habituales. Se incluye una prueba adicional de 120 pares con respuesta de dos componentes, ruido, deriva de exposición y retirada entre cuadros, más 320 controles. Se cuentan como falsos positivos todas las respuestas a controles, incluidos intervalos. Se exige cero controles aceptados adicionales. No se seleccionan ventanas ni umbrales con estos lotes.
- Se comparan el error absoluto medio del cruce y del ajuste en las mismas maniobras, los errores de más de 0,5 s, los intervalos que contienen el objetivo y los pares en que el intervalo del corto incluye el cruce largo. La referencia es el T90 programado menos el retraso hasta el primer cuadro observable de retirada.
- Una cota inferior física requeriría verificarse en cada familia y fracción observada, incluida la de dos componentes. Mientras esto no se demuestre, la interfaz identifica el intervalo como técnico y advierte de mesetas sin alcanzar. Un vídeo corto puede terminar después del T90 real.

## Segunda iteración

El motor e8e615b produjo dos mesetas aparentes en clips recortados con respuesta de dos componentes. Solo 6 de los 29 pares medibles tenían el cruce largo dentro del intervalo del corto. Se conservan los resultados iniciales. Los lotes originales son regresiones para esta segunda iteración.

Se exige observar hasta 3 veces el mayor T90 entre cruce y ajuste, o 2 veces si se dispone de una comprobación independiente del reposo a menos de un 10 % de la amplitud. También basta la duración de la guía, 10 s o 15 s para retornos de 5 s o más. No se sustituye el cruce. Se descarta la cota física incluso si el ajuste converge. Se conserva el objetivo de cero falsos positivos adicionales, también contando las respuestas con solo intervalo.

La comprobación independiente siguiente consta de 200 pares con respuestas de dos componentes y 160 controles. Se varían el peso y la escala de la componente lenta, el balance de blancos, el brillo y la fase de retirada. Se comparan el T90 en pares, la cobertura de los intervalos, las mesetas aparentes en los cortes y los falsos positivos adicionales. En los vídeos cortos la grabación termina al T90 programado y en los largos dura 10 o 15 s más allá de la retirada.

## Tercera iteración

En la segunda etapa, una de las 200 tomas truncadas de confirmación obtuvo una cifra 2,14 s demasiado corta. El reposo concordaba con el color final pese a la presencia de una componente lenta. Se retira la excepción de dos veces el T90. El reposo queda exclusivamente como comprobación y no puede anticipar la confirmación. La exigencia general es tres veces el mayor de los dos tiempos o completar la guía. Los lotes anteriores se consideran ahora pruebas de regresión. Se guarda la evaluación intermedia.

Se añade un último ensayo independiente con 120 registros truncados y 80 controles, nuevas semillas y respuestas de dos componentes. Se observa la frecuencia de mesetas aparentes, el número de cifras, el error y los controles con lectura adicional. No se ajustan parámetros con este lote.
