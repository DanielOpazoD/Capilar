# Capilar 126–130 · Plan antes de evaluar

Medimos la primera recuperación del 90 % del cambio simulado desde que comienza la retirada del operador. Una cifra acierta si su error absoluto es estrictamente menor de medio segundo. Todo anuncio en una detención, otro control o antes del cruce verdadero es falso. Las nuevas decisiones se toman al final de la ventana, a los 9,9 s de la retirada estimada. Se incluyen las ausencias de perfil. No se modifica la reserva 2.1.5, la app ni el criterio al ver resultados.

1. **126** localizar la discontinuidad de aceptación en el 124 e intervenir sobre su fecha sin cambiar la evidencia.
2. **127** construir una admisión sin acceso a la fecha propuesta. Exigir invariancia al sustituir el reloj. Distinguir este control de los sesgos implícitos de la imagen.
3. **128** entrenar doce redes para estimar existencia del evento, fecha condicional y color bajo perturbaciones comunes, con un especialista de ponderación suave centrado en siete segundos.
4. **129** combinar relojes y comparar en bancos históricos el error firmado, la precisión, los errores grandes y los falsos. Congelar una única regla de decisión sin cortes por tiempo. No permitir que decisiones del 124 determinen si se acepta una toma.
5. **130** someter el lector a tres pruebas prospectivas y revisar si sobreviven el beneficio y la seguridad. La comparación entre variantes se informa sin elegir a posteriori un reemplazo.

Entrenamiento GPU en los 6.968 perfiles históricos de 128, idénticos a 122, y 480 para seleccionar época. Las series 96–125 quedan disponibles para ajuste local, calibración y selección. No hay garantía de generalización de ninguna de sus métricas. Se bloquean los parámetros antes de calcular decisiones sobre las nuevas manos. El lector recibe observaciones de una sola toma. El tiempo real y el gemelo son sólo para entrenamiento o evaluación.

## Decisión

Se mantiene el lector 85 como comparador de rendimiento y se exige cero falsos nuevos **por identidad** tanto frente a 82B como frente a 85 en cada banco. Se audita también el 124. La banda objetivo incluye 6,00 y excluye 8,00 segundos de T90 verdadero. Nunca se selecciona una toma usando su banda real.

En el examen general 131 (96 manos, 960 MP4) y por separado en el desafío de 6–8 s (96 manos, 768 videos con cuatro condiciones ópticas), se exige aumentar estrictamente cifras válidas y aciertos de 6–8, mejorar estrictamente su proporción de aciertos entre válidas y no empeorar su error absoluto medio ni su número de errores de al menos un segundo. Globalmente en el 131 se exige no reducir cifras, aciertos ni precisión y no aumentar el error medio ni los errores grandes. El tercer banco de deriva (48 manos, 192 MP4) comprueba falsos y transferencia óptica. Se informan los intervalos por remuestreo de manos, los cambios por condición y el sesgo residual, incluso ante una decisión negativa. Ningún resultado se interpreta como evidencia de validación clínica.
