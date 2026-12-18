# Cómo comprobar Capilar 75

## Alcance

Laboratorio de simulación de video. Para leer el informe y abrir el visor de la entrega basta un navegador local compatible con MP4. Para la auditoría de los CSV se necesita Python y la copia de ComparacionB.csv de 74. El entrenamiento y la repetición completa requieren las dependencias de las rondas anteriores. El banco de videos, las matrices intermedias, el entorno virtual y la configuración privada de Google Cloud se guardan fuera de Git.

## Integridad y conteo

En Research/Especialistas75, con el entorno del proyecto que incluye NumPy, PyTorch, OpenCV y FFmpeg, ejecutar lo siguiente.

```sh
set -e
. ./entorno.sh
python - <<'PY'
from politica_c75 import verify
from entrenar75 import assign
from inferir75 import load
verify()
assert sorted(i for g in range(3) for w in range(3) for i in assign(g,w)) == list(range(33))
assert len(load()) == 33
PY
python auditar75.py
```

Los cierres de integridad son acumulativos. Politica.json incluye las huellas de las decisiones, la regla de referencia, el código de entrenamiento, la verificación y las pruebas de control. PoliticaB.json y PoliticaC.json añaden sus dependencias. Los pesos de las 33 redes se comprueban con Entrenamiento.json. La comparación de puntajes distingue una cifra acertada de una cifra válida pero imprecisa. Los controles de iluminación se identifican con los nombres temprana y reto.

## Reconstruir los bancos

El punto de partida es el [laboratorio 74](../Revision74/Reproducir.md) con su banco de aprendizaje, salidas de 74B y videos de las intervenciones. Se guardan los productos temporales en build/r75. Ejecutar las etapas en procesos independientes para que cada uno cargue su cohorte. Cada fase consume el resultado de la anterior.

```sh
set -e
. ./entorno.sh
mkdir -p ../../build/r75
for BANCO74 in prueba75 replica75
do
    export BANCO74
    for fase in pintar observar base lectores luces tablas preparar inferir
    do
        python bancos75.py "$fase"
    done
done
unset BANCO74
python luces75.py
python referencia75.py
python predecir75.py control ajuste
python predecir75.py prueba75 replica75 inicial segunda examen repite repite2 historico mixto lento confirmacion
python evaluar75.py
python releer75.py
python pares75.py
python guardar_pares75.py
python contrastar75.py
python margen75.py
python visor75.py
for fase in pintar observar base lectores luces tablas preparar inferir temprana referencia
do
    python reserva75.py "$fase"
done
python evaluar_b75.py --prueba
python ejecutar_c75.py
python auditar75.py
python auditoria_c75.py
```

El ejecutor de 75C distingue las abstenciones de las aprobaciones que en la salida de 75B tienen el mismo nombre «juez de color». Una abstención nunca aporta una cifra al ensayo de inversión de luz. El exportador de parejas convierte los enteros de NumPy a números de JSON. Se usa por separado para no modificar la regla congelada. La generación inicial de la cohorte adicional se reinició antes de medir, tras corregir el directorio de salida de los procesos secundarios. Se aislaron los clips incompletos y se regeneraron los 960 clips con el generador de 74.

**Comparación independiente.** Desde el mismo entorno se pueden usar Lector75, LectorB75 y LectorC75 con analizar(ruta). El argumento previo permite repetir exactamente la entrada de la cadena histórica. Los datos internos de control y predicción son de investigación. El método medir sigue devolviendo el valor que recibía de la aplicación.

## Entrenamiento y cierre

El banco de 74 se identifica con SHA-256 en Nube.json. Tiene grupos entrena y verifica, con tensores x de 38 × 13 × 24, label con cinco campos y truth de 38 × 28. La selección de época solo ve verifica. Entrenar las redes de nuevo puede cambiar los pesos y obliga a crear otra versión del protocolo. Usar una copia de trabajo independiente si se quiere repetir el entrenamiento. No se necesita pagar cómputo para la auditoría.

En la nube se suministraron los módulos entrenar75.py, red75.py, red74.py y red73.py junto con banco74.npz. La función assign reparte los índices entre tres grupos de tres tareas, cada una con una GPU visible. La configuración de entrenamiento aplica un máximo de 2.880 pasos de 84 ejemplos por red. Las cuentas de servicio y sus accesos son temporales. validar75.py comprueba tarjetas y pesos descargados, además de medir el solapamiento de entrenamientos. nube75.py registra el costo estimado y comprueba los indicadores de cierre locales. El manifiesto público no contiene credenciales.

cinetica75.py y vigilancia75.py entrenan las dos redes auxiliares en CPU con las mismas particiones. calibrar75.py construye la corrección de tiempo con cinco particiones de manos de desarrollo. Los archivos ya entrenados permiten la inferencia sin repetir esta parte.

## Identidad de una fila

La clave compuesta es group, name, key. Comparacion.csv conserva 74B y 75 por película, incluye los cuatro tiempos, pesos, error previsto, señales y respuesta a variaciones de luz cuando están disponibles. ComparacionB.csv añade el grupo extra75 y compara 74B con 75B. Los cambios de 75C respecto a B se registran de forma íntegra en el campo affected de ResultadosC.json. Para reconstruir 75C conservar todas las filas de 75B y quitar exclusivamente las cifras donde kept sea falso. Una fila sin tiempo es una abstención. Las claves de los videos no entran como variables del modelo.
