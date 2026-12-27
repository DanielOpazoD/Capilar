# Capilar 278 · Un reloj sobre el tejido proyectado

Se mide el contraste logarítmico de verde respecto de rojo en tres parches que siguen coordenadas materiales. Dos están en la falange y el central en la zona comprimida. Se compara cada parche con su propio color de reposo. La primera imagen de recuperación se toma como amplitud inicial y la frontera se busca entre muestras con déficit mayor al 10 % y menor o igual al 10 %. Se comprueba la cola en las dos referencias y se rechazan cruces repetidos separados o huecos prolongados.

El experimento usa 121 cuadros de recuperación a 12 Hz y un cuadro previo de reposo. Simula textura, brillo móvil, cambios de ganancia, giro, inclinación y deformación. El caso de guante introduce una oclusión entre 4,08 y 4,67 s y un desplazamiento posterior. La forma de la curva varía por mano. Cada mano produce un cruce de 6 a menos de 8 s y un control detenido antes del 90 %, con y sin oclusión.

Seis manos para el piloto y 24 manos para la comprobación posterior. El registro de textura usa el rojo. Las dos estimaciones geométricas se basan en los mismos píxeles y la misma política de verificación de identidad.

| Método y condición | Cifras de 24 | Aciertos | Error medio absoluto | FP de 24 |
|---|---:|---:|---:|---:|
| Plano, visible | 1 | 1 | 0,373 s | 0 |
| Plano, guante | 1 | 1 | 0,411 s | 0 |
| Curvo, visible | 20 | 17 | 0,335 s | 0 |
| Curvo, guante | 20 | 17 | 0,303 s | 0 |

Ninguno aceptó el guante como punto de medición. El plano produce tan pocas cifras que sus errores medios tienen escaso valor comparativo. Las 48 recuperaciones corresponden a 24 manos. Este ensayo no se suma al banco MP4.

**Limitaciones decisivas.** Se conocen el centro de partida, el diámetro, el eje, la imagen de reposo y el instante de retirada. El centro se ve al soltar. El generador y la superficie comparten supuestos geométricos. Por eso el ensayo demuestra el funcionamiento conjunto del registro y del reloj bajo condiciones favorables. No demuestra localización automática en personas. El lector MP4 usa las normales de una superficie aproximada en la retícula de 127 puntos y la dirección fotométrica estimada a partir del rojo. No ejecuta este registro denso sobre cada video.

Para verificar, ejecutar `python superficie/reloj.py` con NumPy. El archivo [Registros.npz](Registros.npz) contiene los tres niveles en cada instante y un valor ausente en los cuadros sin identidad. [Resultados](Resultados.json).
