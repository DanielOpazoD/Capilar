# Capilar 288–292

Ronda preparada a partir de la regresión observada en 286. El lector 244 sigue siendo la referencia operativa.

## Decisión inicial

No se promueve todavía una regla nueva. El objetivo de esta ronda es probar si la persistencia espacial del cambio de color y la estabilidad de referencias externas pueden separar recuperación real de iluminación compartida o movimiento. Una señal que no pueda distinguir esas causas se convierte en abstención o intervalo amplio.

## Estado reproducible

- Protocolo: `Protocolo.md`.
- Datos de desarrollo y resultados previos: `../Ciclos282/`.
- La prueba numérica de `pruebas286.py` requiere el entorno científico con NumPy. En esta estación el intérprete disponible no tiene NumPy, por lo que no se presenta una ejecución nueva como resultado.
- No se modifican las cifras históricas de 244 ni la reserva 2.1.5.

## Próxima ejecución

1. Construir mapas núcleo, halo, cuadrantes y falange para cada ventana.
2. Estimar dos correcciones de iluminación, una común y otra localizada.
3. Medir persistencia, dirección y concordancia temporal en las dos ventanas posteriores al cruce.
4. Evaluar en un banco congelado, incluyendo la pareja histórica 303 y las rampas cromáticas fuera de entrenamiento.
5. Promover solo si no aparece ningún falso positivo histórico nuevo, no aumentan los errores grandes y la cobertura de intervalos alcanza 90 % en cada banco.

Las conclusiones de esta ronda serán técnicas y simuladas. No constituyen validación clínica ni superioridad frente a observadores humanos.
