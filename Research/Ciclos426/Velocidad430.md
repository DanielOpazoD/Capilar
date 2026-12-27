# 430 · Banco de velocidades y forma

Se reservaron las manos simuladas 31006001 a 31006012 para comparar estimaciones de T90 con cambios de velocidad conocidos. Las 288 tomas se distribuyen en 96 tríos con T90 de 6,5, 7,5 y 8,5 s. Las 144 parejas de dos curvas, Hill y doble, conservan el mismo T90 y los demás factores. Cada mano aporta 24 variantes. La semilla de la mano, el tiempo simulado y los índices de pares y tríos se usan para las comprobaciones y la evaluación. Ninguna comparación entre videos está disponible para emitir una lectura.

Se obtuvieron 288 archivos distintos y 288 perfiles válidos con 38 ventanas de 124 señales. Los intervalos se remuestrean por mano completa. La separación ideal de los extremos del trío es 2 s. La diferencia ideal entre dos formas de igual T90 es cero. Una salida constante puede cumplir la segunda propiedad ignorando la primera. Las dos se examinan junto al error absoluto. Un reloj relativo sin origen se compara solo en las diferencias.

El reloj fijo de 426 conserva la señal relativa de 418 y añade un origen estimado en otra etapa. Se mide por separado de los relojes de las redes entrenadas en esta generación. Este banco solo contiene recuperaciones completas y no permite establecer el número de falsas alarmas.

```bash
source ./entorno.sh
bash velocidad430.sh render
bash velocidad430.sh extract
"$P" -B -m unittest pruebasVelocidad430
```

Con el lector sellado, diagnostico430.py compara las predicciones. El ensayo de desarrollo de la calibración previa se detalla en [Ancla426.md](Ancla426.md).
