FROM python:3.12-slim-bookworm
RUN python -m pip install --no-cache-dir --only-binary=:all: --disable-pip-version-check numpy==2.5.5
WORKDIR /piloto
COPY capas.py manifest.json datos-*.npz red-*.npz ./
USER 65532:65532
CMD ["python", "-B", "-u", "capas.py"]
