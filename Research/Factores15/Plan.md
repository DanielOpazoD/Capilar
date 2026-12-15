# Prueba de Capilar con pausas de color

La referencia es 2.1.14, d96c64c. Los datos anteriores y las 40 bases de desarrollo con 10 variantes cada una sirven para idear la prueba. No se usan la reserva 2.1.5, grabaciones privadas ni resultados humanos. Se fija el plan antes de examinar las salidas de los lotes siguientes. El motor solo recibe los MP4 numerados.

## Lotes separados por semilla

* Prueba y réplica, cada una con 480 recuperaciones completas de 0,5 a 10 s, 80 grabaciones interrumpidas antes del T90 y 240 controles. Cada tramo tiene cuatro familias y las cuatro combinaciones de guante y vecino. Hay 80 controles convencionales y 160 con luz localizada fija o móvil. También hay reflejos superpuestos a recuperaciones verdaderas.
* Dos lotes específicos de 400 para estudiar el color repetido. Cada uno contiene 240 recuperaciones de 5 a 10 s, 40 cortes y 120 controles. Se ensayan retenciones de imágenes de 0,12 y 0,4 s, con luz ambiental fija. La mitad de las recuperaciones usa la familia simple. No se mezclan con la cobertura general.
* Cruces de 24 bases completas y 8 controles. Por base, diseño de 2 × 2 × 2 para compresión, ruido y reflejo móvil, más dos retenciones y cuantización de seis bits. Las once variantes de una misma base cuentan como un solo grupo y quedan fuera del criterio de tamaño para promover una regla.

## Decisión

Se contrasta solo el intervalo limitado exclusivamente por color repetido. Exigir T90 ≥ 5 s, observación de al menos dos T90 y 15 s, meseta estable, mismo dedo comprobado, control óptico ≤ 1,5 %, diferencia con el reposo ≤ 2 %, como máximo un voto de reflejo, cuatro zonas regulares, cambio de RGB a ambos lados del cruce, pausa máxima ≤ margen y recuperación oculta estimada ≤ 10 %. Deben concordar los sectores y los pares dentro de 1,5 márgenes. Se exige medio margen para el ajuste, el verde, la luminosidad, la proyección temprana, la sensibilidad y la diferencia entre mitades. El cruce debe sobrevivir al tomar solo la primera o la última muestra de cada tramo idéntico de RGB. Ninguna de estas variantes sustituye al T90 observado.

La referencia temporal es la retirada continua programada más el T90 programado menos la marca del primer cuadro de retirada. Se usa también el T90 continuo en un análisis de sensibilidad. El margen técnico es el mayor de 0,15 s y 5 % de la referencia. Se comprueban el valor interno y el mostrado con dos decimales. El error absoluto medio usa el mostrado. Un intervalo en un control también cuenta como falso positivo.

Para pasar a la app se exigen al menos 14 nuevas cifras en las cuatro series independientes, al menos una en cada una, sin añadir errores de margen, falsos positivos, cifras en cortes ni quitar lecturas. Con 14 aciertos de 14, el límite superior binomial unilateral de 95 % de error sería 19,3 % si fueran ensayos independientes con igual probabilidad. Es una barrera mínima de investigación. Tampoco debe empeorar el error medio de las series generales combinadas ni el de las específicas combinadas. Los cruces y el desarrollo no deben añadir errores. Si alguna condición falla la vía queda solo en laboratorio. Nunca se cuentan sus propuestas como resultados de la app.
