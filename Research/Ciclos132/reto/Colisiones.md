# Dos desenlaces distintos que producen el mismo MP4

El [reto de estrés](Intervalo.md) contiene dos parejas sin intervención óptica añadida en las que los dos videos son exactamente iguales, byte por byte. Las diferencias de los RGB previos a la codificación alcanzan como máximo un nivel sobre 255. La conversión al formato de video y su compresión eliminaron las diferencias observables. La coincidencia es de los archivos de entrada. No es una colisión criptográfica.

Cada pareja corresponde a **una misma mano simulada**. El índice 0 tiene recuperación y el índice 1 se detiene sin cruzar el 90 % en los diez segundos observados. Las cuatro etiquetas se conservan sin sustituir los videos ni retirar casos del denominador.

| Semilla | T90 de referencia, índice 0 | Recuperación a los 10 s, índice 0 | T90 de referencia, índice 1 | Recuperación a los 10 s, índice 1 |
|---|---:|---:|---|---:|
| 6300056 | 7,645565 s | 93,6201 % | Sin cruce | 89,2403 % |
| 6300081 | 7,060050 s | 94,7142 % | Sin cruce | 88,0366 % |

## Identificación de los MP4

| Semilla | Clave del índice 0 | Clave del índice 1 | SHA-256 común |
|---|---|---|---|
| 6300056 | `deb5ab1a4f5749b19259eb12` | `d756556441db61aefecd2812` | `eace2ff1e44b3123ab3ef4fb79c1d9006fb1fa1fb60f2597a01e00e254ac8730` |
| 6300081 | `7c3d2f9f61f2d071492ac188` | `63d3631457c69692bbaa6a0b` | `91a4021f79b487dce1855c8f38df72953781e52c7ec59afd5f6d92225cbaf37e` |

## Cuándo se separaban los RGB de entrada al codificador

El primer cuadro tiene índice cero. El tiempo de la primera diferencia se calcula como la diferencia de índices respecto a la retirada real, dividida por 30 cuadros por segundo. Los tiempos de la última columna comparan ese instante con el T90 positivo de referencia.

| Semilla | CRF | Cuadro de retirada | Primer cuadro RGB distinto | Cuadros distintos antes de codificar | Tiempo desde la retirada | Anticipación respecto al T90 |
|---|---:|---:|---:|---:|---:|---:|
| 6300056 | 25 | 111 | 293 | 117 de 412 | 6,066667 s | 1,578898 s |
| 6300081 | 26 | 103 | 292 | 112 de 404 | 6,300000 s | 0,760050 s |

La [auditoría de integridad](../simulador/IntegridadGlobal.json) registra ambos casos en `byteIdenticalPairs`. El [verificador de gemelos](gemelos132.py) compara directamente los bytes de ambos archivos, examina el RGB antes del codificador en una carpeta temporal y exige reproducir la huella de cada MP4. Los [perfiles observados](../simulador/Perfiles.json) también resultaron idénticos dentro de cada pareja. La comprobación es independiente de cualquier predicción de T90.

## Qué implica para la evaluación

Un lector determinista que solo vea el video recibe la misma información en cada miembro de la pareja. Tanto si espera hasta el final como si decide antes, deberá producir la misma salida. Para evitar todo falso positivo en los controles de estas parejas tendrá que abstenerse también en sus dos recuperaciones. Aun acertando en el resto, el máximo de recuperaciones admitidas con esa restricción sería 382 de 384 (99,48 %) en este reto. Este límite corresponde a los archivos simulados concretos y no estima la frecuencia de esa pérdida de información en grabaciones reales.
