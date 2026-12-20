# Reproducir Capilar 83

En el paquete local, ejecutar con Python estándar sin optimizaciones.

    python3 -B verificacion83.py
    python3 -B auditoria/pruebas.py

El ZIP incluye los registros, 12 ejemplos de video, el panel, los pesos y el código de la ronda. El lector autónomo requiere el repositorio y los pesos previos. No se distribuyen grabaciones privadas ni credenciales.

En Research/Optica83, cargar el entorno de Python 3.12 con NumPy, OpenCV, PyTorch, SciPy y scikit-learn utilizado en las rondas previas.

    . ./entorno.sh
    python -B pruebas83.py
    python -B lector83.py Caso1-1.mp4 Caso1-2.mp4

Se necesita video vertical 9∶16, reposo visible, retirada y unos diez segundos de observación posteriores. Una salida nula es abstención. El instante de anuncio se refiere al tiempo de la película. No mide el tiempo de cómputo.

Para reconstruir todo el estudio desde los bancos históricos, conservar los datos y dependencias de 82. Crear build/r83 vacío y seguir [simulador](simulador/README.md) y [banco externo](externo/README.md). Usar capturar83.py para los tres grupos principales y simulador/lentos83.py para la réplica. Este último necesita la carpeta raw creada por la captura. Obtener los objetivos con latente83.py y referencia83.py. La referencia nueva solo se abre en optica83.py.

El banco de GPU se construye con banco83.py. [Las instrucciones de nube](nube/Repetir.md) son opcionales y con coste. Se pueden utilizar directamente los pesos publicados. datos83.py reconstruye el desarrollo. inferir83.py requiere una copia de los doce resultados y tarjetas en build/r83/gpu. politica83.py ajusta la regla con los datos de desarrollo. Para una reproducción de entrenamiento trabajar en una copia separada. El lector comprueba el sello de esta versión y los anteriores.

Para replicar los resultados con los pesos y el sello publicados usar, en orden, evaluar83.py, auditoria/revisar.py, verificacion83.py --crear, optica83.py, externo/evaluar.py, futuro83.py, repetir_lentos.py, relectura83.py, panel83.py y verificacion83.py. La entrada repetir_lentos.py conserva el lector y usa recontar83.py para resolver los dos estratos de cámara en la tabla secundaria. El panel se comprueba con Node, Chrome y playwright-core mediante comprobar.cjs.
