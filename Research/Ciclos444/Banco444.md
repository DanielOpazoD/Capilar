# Capilar 444 · El dedo que se comprimió y el dedo vecino

El brazo principal contiene 264 películas de 88 manos sintéticas, sin una segunda recuperación programada. Otras 264 películas repiten esas escenas con palidez, recuperación y brillo artificiales en un dedo diferente. Son 88 unidades independientes por semilla, con seis condiciones por unidad. La variación de anatomía, luz y compresión de este generador no acredita que reproduzca la población clínica.

| Partición | Manos | Llega por brazo | Se detiene por brazo | Sin blanqueamiento por brazo | Videos |
|---|---:|---:|---:|---:|---:|
| Desarrollo y piloto | 24 | 24 | 24 | 24 | 144 |
| Examen | 32 | 32 | 32 | 32 | 192 |
| Réplica | 32 | 32 | 32 | 32 | 192 |

Los dos brazos comparten el mismo ruido de origen, la cámara, el operador, las condiciones ópticas y la cinética del objetivo en cada par. El compresor puede propagar diferencias entre regiones del cuadro. El brazo sin fenómeno local conserva el gesto, la oclusión y la variación de la cámara. El pulpejo tiene déficit de blanqueamiento cero en sus 13 zonas. Desactivamos en todas las condiciones la luz focal artificial del objetivo para evitar que identifique por sí misma un control. La réplica usa otras semillas del mismo generador.

## Reloj y referencia

Cada mano tiene una recuperación completa de referencia y su contraparte interrumpida al 70, 80, 85, 88, 89 o 89,5 %. El T90 del caso completo se distribuye en cuatro bandas de igual tamaño por partición, de 1,5 a menos de 6 s, 6 a menos de 7 s, 7 a menos de 8 s y 8 a 8,5 s. En cada banda hay cantidades iguales por nivel de cada factor binario por separado, incluyendo Hill y doble exponencial, movimiento de cámara, caída de luz, contraste y CRF 18 o 28. El operador lleva guantes en 46 de 88 manos.

Se conserva la curva de recuperación ponderada a 30 Hz durante 10 s, con 301 muestras desde el inicio de la retirada. Los 71 niveles de 60 a 95 % usan el primer cuadro que alcanza el nivel. Un objetivo sin blanqueamiento tiene recuperación indefinida y ningún cruce. La captura del lector recibe el MP4 y su huella de integridad, estima por sí sola la retirada y no consulta la curva verdadera.

## Qué información sobrevivió a la compresión

[Auditoría de píxeles](Pixeles444.json) compara todos los planos YUV cuadro a cuadro hasta la primera diferencia. El tiempo cero es la retirada. En cada par de llegada y detención se cuenta cuántos permanecían idénticos hasta el T90 de la llegada y medio segundo después, inclusive.

| Partición | Vecino | Pares | Idénticos hasta T90 | Hasta T90 + 0,5 s | Todo el video |
|---|---|---:|---:|---:|---:|
| Desarrollo | Sin efecto | 24 | 3 | 1 | 0 |
| Desarrollo | Con efecto | 24 | 4 | 1 | 1 |
| Examen | Sin efecto | 32 | 2 | 0 | 0 |
| Examen | Con efecto | 32 | 2 | 0 | 0 |
| Réplica | Sin efecto | 32 | 3 | 0 | 0 |
| Réplica | Con efecto | 32 | 3 | 0 | 0 |

En las dos evaluaciones, las diez parejas idénticas hasta el T90 tenían CRF 28. Cuatro se detenían al 88 %, una al 89 % y cinco al 89,5 %. Cada mano tiene un CRF asignado. La asociación puede depender también del contraste y de la geometría. Un solo píxel diferente basta para separar los archivos en esta auditoría. No demuestra que una persona o un modelo detecte la diferencia ni que ocurra en el pulpejo.

En desarrollo, dos objetivos con desenlaces opuestos de la mano 31013007 dieron exactamente el mismo MP4 con vecino. El caso completo alcanza el T90 a los 7,567 s y el otro se detiene al 88 %. Ambos se conservan para documentar la ambigüedad. Las 528 entradas al codificador fueron distintas. Hubo 527 MP4 únicos y ninguna coincidencia de archivo entre manos.

En los 264 pares de intervención sobre el vecino se detectó algún cambio, en 255 de ellos antes de la retirada. El simulador comienza el blanqueamiento del vecino al aplicar presión al objetivo. El ejercicio contrasta la identificación de la zona y la influencia del cambio simultáneo de otra zona. La primera diferencia visible de un video no representa necesariamente el inicio de una recuperación.

## Reproducción local

Desde Research/Ciclos444, en el entorno histórico del proyecto, con FFmpeg y las aserciones activas, ejecutar los comandos siguientes. El material de trabajo queda en build/ciclos444/banco. Es posible pasar uno o más nombres de partición tras cada modo. Las películas se escriben antes de publicar el manifiesto de cada mano.

```bash
source ./entorno.sh
bash simular444.sh render
uv run --offline --with av==19.1.0 --with numpy python -B pixeles444.py
"$P" -B -m unittest pruebas444
CAP_CPU=10 CAP_COLOR=2 bash simular444.sh capture
bash simular444.sh profiles
```

La comprobación de los clips requiere el banco local completo. Las pruebas de diseño y la comprobación del resumen YUV también funcionan con NumPy y el archivo JSON distribuido. Cambiar la versión de FFmpeg puede modificar el bitstream y las coincidencias exactas.
