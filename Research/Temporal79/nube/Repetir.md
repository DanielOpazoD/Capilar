# Réplica de los 27 entrenamientos de Capilar 79

El script comprueba los SHA-256 del código y el banco de entrenamiento y verificación. Desde este directorio, con Python 3.10 o posterior, la comprobación local se ejecuta con

    python3 repetir79.py --codigo .. --banco ../../../build/r76/banco74.npz

Ajustar las rutas si cambia la ubicación. Con `--verificar /ruta/a/gpu` comprueba además los 27 informes, la asignación de cada red a su grupo y la integridad de los pesos guardados.

## Réplica opcional de pago

Esta variante separa el aprovisionamiento de la ejecución. Requiere un proyecto propio con gcloud configurado, facturación, Cloud Run Jobs, Artifact Registry, almacenamiento, permisos y cuota para tres RTX PRO 6000 y tres L4 en us-central1 y tres L4 en us-east4. El proyecto original utilizó una imagen de Cloud Build construida con solo el Dockerfile adjunto como contexto. Hay que preparar una imagen linux/amd64 privada y referenciarla por digest, un bucket privado vacío y exclusivo con prevención de acceso público y acceso uniforme, y una cuenta de servicio con lectura de objetos y creación restringida a resultado/ en ese bucket. La cuenta que lanza los trabajos necesita poder usar esa identidad y gestionar los objetos y trabajos.

    python3 repetir79.py --codigo .. --banco ../../../build/r76/banco74.npz \
      --proyecto "$PROJECT" --cuenta "$WORKER" --imagen "$IMAGE_DIGEST" \
      --bucket "$BUCKET" --salida ./nueva-corrida --ejecutar

Usar el nombre del bucket sin gs:// y la referencia completa a la imagen en us-central1-docker.pkg.dev con @sha256. Cada uno de los tres trabajos procesa tres tareas simultáneas, con una GPU por tarea y tres redes por GPU. Los límites por tarea son de 900 segundos y cero reintentos, con 20 vCPU y 80 GiB en las RTX y 4 vCPU y 16 GiB en las L4. Una red puede detenerse al siguiente control al superar 215 segundos. El equipo y la carga pueden cambiar el número de pasos y los pesos. Los hashes verifican la procedencia e integridad de cada corrida. No se exige igualdad bit a bit entre reentrenamientos.

El script retira los trabajos que crea al terminar la ejecución. El bucket, los objetos, la imagen y las identidades quedan a cargo de quien los aprovisionó. Comprobar y retirar los recursos tras cada réplica, también si se interrumpe. Ver [tarifas de Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing).
