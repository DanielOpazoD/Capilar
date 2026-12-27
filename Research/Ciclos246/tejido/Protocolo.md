# Prueba 248 · Condiciones antes de transferir

## Material

Se reconstruyen los recortes de desarrollo de Fidelidad64 y se comprueba la igualdad de los 70 originales píxel a píxel. Se conservan únicamente recortes procedentes de la lista de entrenamiento palmar y en los que las marcas permiten inferir el lado de las dos manos por el orden de los dedos. No se examinan las imágenes de validación, prueba ni la reserva 2.1.5. No se extraen identidades del grupo. Los 48 pares resultantes son compatibles con manos contrarias de la misma persona. La lateralidad no tiene confirmación manual y las personas ya aparecieron en rondas previas.

Las primeras 12 parejas según el orden determinista de 64 sirvieron de piloto para ajustar la prueba. Las otras 36 son la transferencia interna. Cada pareja aporta una imagen nueva del lado opuesto y una foto anterior usada únicamente para el control de sustitución. El operador simulado procede de otra persona de la misma partición. Se aplican ocho poses por persona, en 13 condiciones cada una. El giro, la escala, el desplazamiento y la deformación radial se conocen. La unidad de independencia es la persona. El conjunto no permite medir eficacia clínica.

## Comparación

1. Mapa de 25 zonas de 241.
2. Su prueba posterior, al menos una zona fiable en cada cuadrante.
3. Control nativo estricto de 248. Tras compensar la deformación se verifica el relieve local en la resolución de entrada y se exige correspondencia central.
4. Candidato principal 248. Se permite recuperar una zona perdida por el flujo cuando se observa directamente su textura en la postura prevista. Se lee el color del cuadro actual.

## Decisiones

* Una pose limpia debe tener error mediano de las posiciones admitidas inferior a un píxel y error absoluto de log verde inferior a 0,015. Se compara la fracción de aciertos incluyendo abstenciones. Se busca conservar al menos el 95 % del número de aciertos de 241 en las tres condiciones limpias agrupadas. Se informan por separado sin cambio, cambio de 0,04 y cambio de 0,12. La condición adicional de reflejo sobre cambio de 0,04 se audita por separado. También se informa la señal verde/azul comparándola con la misma entrada conocida.
* Una lectura sobre núcleo tapado, media región cubierta, sustitución completa por otra persona, sustitución por la otra mano o guante completo es una falsa admisión de registro. Se pide cero. Cuando solo se tapa el borde se permite la lectura si las zonas usadas están libres. Se evalúa intersección con la máscara dilatada en dos píxeles en la posición programada o la estimada, y se pide cero poses con intersección. No es una prueba de falsos T90.
* Se comprueba estabilidad en seis cuadros de 18 archivos dorsales de desarrollo, frente a una copia con movimiento conocido. Se muestran los pares con diferencia absoluta inferior a 0,015 en log verde y log verde/azul. Se aplican las oclusiones sobre los cuadros originales con centro fijo en el recorte, sin pretender conocer la posición verdadera del tejido. Se busca conservar los aciertos de estabilidad de 241 y evitar toda aceptación de núcleo cubierto.
* Un incumplimiento impide adoptar la propuesta completa. El visor privado es retrospectivo y se genera después de fijar el ensayo. Se mantiene fuera de Git y del aprendizaje. No determina reposo, tiempo de recuperación ni estado de perfusión.
