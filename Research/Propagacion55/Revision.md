# Revisión y decisiones de Capilar 55

Las consultas externas usaron texto técnico y datos de simulación. No incluyeron videos personales. Los archivos Fable.md, Critica.md y Neon.md del paquete local contienen las respuestas técnicas originales. Sus propuestas se evaluaron como hipótesis.

## Gemini Neon

Gemini Neon, con esfuerzo xhigh, advirtió que la salida de un reflejo puede imitar una transición de color coherente en dos canales. Propuso medir cuánto cambio persiste, comparar con variación acromática y usar una proyección en luz lineal. Se incorporaron la persistencia, una transformación aproximada de luz y la comparación con el rojo. La separación es incompleta y depende de la respuesta de la cámara.

También señaló que centrar y suavizar con cuadros posteriores puede anticipar una decisión. Se recalculó cada lectura sobre su propio prefijo y se verificó con recortes físicos. Eso permite reproducir la decisión en ese instante. No asegura que el instante elegido sea correcto.

## Fable 5.2

Se recibieron dos revisiones con esfuerzo máximo. En la revisión de resultados, Fable propuso invertir la dirección del reflejo y dejar fijo el tejido. Se ejecutó esa prueba con 512 videos nuevos. El resultado confirmó que la secuencia aparente es muy sensible a la luz. En el análisis adicional de pares con excursión similar quedaron pocas parejas. Los detalles están en Gradientes.md.

La revisión más extensa recomendó separar demora, ritmo y amplitud, comparar con parches permutados y comprobar si una onda desplaza el centro. Se comprobó la invariancia de los resúmenes temporales al permutar la malla. El ajuste del plano estima demoras locales en relación con la amplitud. No separa aún de forma independiente la dilatación temporal del retardo. La diferencia de inestabilidad de la zona frente a su gemelo simultáneo fue pequeña. No se levantó ese veto.

## Decisión

Se mantiene el modelo espacial evaluado como lector principal de esta ronda. La alternativa temporal que conserva la anatomía de 54 queda disponible mediante `--temporal`. Obtuvo más cifras válidas y aciertos en el análisis posterior y en la réplica. La mejora del sistema no permite atribuir al gradiente una ventaja independiente. Las direcciones del visor son indicadores de imagen. No se comunican como dirección de perfusión.

La siguiente prueba indicada es repetir la inversión de luz con un control óptico independiente y videos reales autorizados. Harían falta una referencia temporal independiente y reglas de abstención fijadas antes de abrir esa evaluación. Las pruebas actuales no establecen que esta herramienta pueda utilizarse para tomar decisiones clínicas.
