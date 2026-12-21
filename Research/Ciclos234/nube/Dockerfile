FROM python:3.12-slim-bookworm
RUN python -m pip install --no-cache-dir --only-binary=:all: --disable-pip-version-check numpy==2.5.5 torch==2.15.0 google-cloud-storage==3.18.2 && python -c "import torch,numpy;print(torch.__version__,torch.version.cuda,numpy.__version__);assert torch.version.cuda"
ENV OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
WORKDIR /piloto
USER 65532:65532
