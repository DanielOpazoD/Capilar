"""Puente local de una pareja 162 a dos videos RGB sin pérdidas para lector160."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import subprocess
import tempfile
from pathlib import Path

import cv2 as cv
import numpy as np

MAGIC = b"CAP162V1"
FRAME = 144 * 256 * 3 * 2
MAX_MOV = 128 * 1024 * 1024
MAX_FILE = 8 + 2400 * FRAME + MAX_MOV + 65536 + 36
FIELDS = {
    "version", "layout", "width", "height", "denominator", "movieBytes",
    "directUS", "decodedUS", "dropped", "skipped", "gaps",
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def unique(items):
    data = dict(items)
    require(len(data) == len(items), "Campo repetido")
    return data


def validate(path: Path):
    require(not path.is_symlink() and path.is_file(), "Se necesita un archivo local regular")
    with path.open("rb") as stream:
        size = os.fstat(stream.fileno()).st_size
        require(4 * FRAME < size <= MAX_FILE, "Tamaño incompatible")
        require(stream.read(8) == MAGIC, "Formato incompatible")
        stream.seek(-36, os.SEEK_END)
        length, = struct.unpack("<I", stream.read(4))
        expected = stream.read(32)
        require(0 < length < 65536, "Metadatos fuera de rango")
        stream.seek(0)
        digest = hashlib.sha256()
        left = size - 32
        while left:
            block = stream.read(min(1048576, left))
            require(block, "Archivo incompleto")
            digest.update(block)
            left -= len(block)
        require(digest.digest() == expected, "La suma de integridad no coincide")
        stream.seek(size - 36 - length)
        meta = json.loads(stream.read(length), object_pairs_hook=unique)
    require(isinstance(meta, dict) and set(meta) == FIELDS, "Manifiesto incompatible")
    for k in FIELDS - {"layout", "decodedUS", "directUS"}:
        require(type(meta[k]) is int and meta[k] >= 0, "Entero inválido")
    require(meta["version"] == 1 and meta["layout"] == "RGB16LE" and
            meta["denominator"] == 225 and meta["width"] == 144 and meta["height"] == 256,
            "Geometría o formato sin soporte")
    a, b = meta["directUS"], meta["decodedUS"]
    require(type(a) is list and type(b) is list and 2 <= len(a) == len(b) <= 1200,
            "Recuento de cuadros inválido")
    require(0 < meta["movieBytes"] <= MAX_MOV and
            8 + 2 * len(a) * FRAME + meta["movieBytes"] + length + 36 == size,
            "La longitud de la toma no concuerda")
    for t, end in ((a, 40000000), (b, 40005000)):
        require(all(type(x) is int and 0 <= x < end for x in t)
                and all(x < y for x, y in zip(t, t[1:])), "Tiempos fuera de orden")
    require(max(abs(x-y) for x, y in zip(a,b)) <= 4000, "Desfase superior a 4 ms")
    require(sum(d > 50000 for d in np.diff(a)) <= meta["gaps"] <=
            sum(d >= 50000 for d in np.diff(a)), "Recuento de saltos incompatible")
    return meta


def exact_pts(t, start=0):
    # Árbol de profundidad logarítmica. No interpolar los huecos con un FPS nominal.
    if len(t) == 1:
        return str(t[0])
    mid = len(t) // 2
    return f"if(lt(N,{start+mid}),{exact_pts(t[:mid], start)},{exact_pts(t[mid:], start+mid)})"


def restore_movie(src: Path, dst: Path, meta):
    stamps = meta["decodedUS"]
    with src.open("rb") as reader, dst.open("xb") as movie:
        reader.seek(8 + 2 * len(stamps) * FRAME)
        left = meta["movieBytes"]
        while left:
            block = reader.read(min(1048576, left))
            require(block, "MOV incompleto")
            movie.write(block)
            left -= len(block)
    info = subprocess.check_output([
        "ffprobe", "-loglevel", "error", "-protocol_whitelist", "file", "-show_entries",
        "stream=codec_name,width,height:frame=best_effort_timestamp_time", "-of", "json", str(dst),
    ], timeout=120)
    info = json.loads(info)
    streams = info.get("streams", [])
    require(len(streams) == 1 and streams[0].get("codec_name") == "h264" and
            streams[0].get("width") == 1080 and streams[0].get("height") == 1920,
            "Se esperaba una única pista H.264 vertical")
    observed = [float(f.get("best_effort_timestamp_time","nan")) for f in info.get("frames", [])]
    require(len(observed) == len(stamps) and np.isfinite(observed).all()
            and np.max(np.abs(np.array(observed)*1e6 - stamps)) <= 4000,
            "Los tiempos del MOV y de su decodificación discrepan")


def rgb8(frame):
    # El lector heredado usa BGR de 8 bits. El archivo retiene la media exacta.
    return ((frame + 112) // 225).astype(np.uint8)


def to_video(dst: Path, frames, pts):
    relative = [v-pts[0] for v in pts]
    graph = "settb=1/1000000,setpts='" + exact_pts(relative) + "'"
    command = [
        "ffmpeg", "-nostdin", "-loglevel", "error", "-n", "-f", "rawvideo",
        "-pixel_format", "rgb24", "-video_size", "144x256", "-framerate", "30", "-i", "pipe:0",
        "-vf", graph, "-enc_time_base", "1:1000000", "-fps_mode", "passthrough",
        "-pix_fmt", "rgb24", "-c:v", "rawvideo", "-video_track_timescale", "1000000", str(dst),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
        try:
            for frame in frames:
                proc.stdin.write(rgb8(frame).tobytes())
            proc.stdin.close()
            require(proc.wait(timeout=120) == 0, "No se pudo crear el MOV RGB")
        except BaseException:
            proc.kill()
            raise
    # Reproducir con la misma interfaz del lector, comprobar colores y tiempos uno a uno.
    cap = cv.VideoCapture(str(dst))
    try:
        for frame, expected in zip(frames, relative, strict=True):
            ok, bgr = cap.read()
            require(ok and np.array_equal(bgr[:, :, ::-1], rgb8(frame)), "La lectura alteró el RGB")
            actual = cap.get(cv.CAP_PROP_POS_MSEC) * 1000
            require(abs(actual-expected) <= 2, "La lectura alteró los tiempos")
        require(not cap.read()[0], "Hay cuadros adicionales")
    finally:
        cap.release()


def compare(reader, version, direct, replay):
    def analyze(path, bypass):
        try:
            response = (reader.analyze(path, direct=bypass) if version == 166
                        else reader.analyze(path))
        except ValueError:
            return dict(confirmado=False, resultado="Lectura no reproducible", t90_s=None)
        event = response.get("event")
        value = float(event["t90"]) if event and response["confirmed"] else None
        # El intervalo 8–10 s no se convierte en una cifra puntual.
        return dict(confirmado=bool(response["confirmed"]), resultado=response["reason"],
                    t90_s=value if value is not None and 0 < value < 8 else None)

    def delta(left, right):
        x, y = left["t90_s"], right["t90_s"]
        return None if x is None or y is None else round(y-x,6)

    a = analyze(direct,True)
    b = analyze(replay,False)
    result = dict(lector=version,directo=a,decodificado=b)
    # Mantener el mismo reloj al comparar imágenes. Sólo MOV recibe la
    # restauración en la política por defecto del lector 166.
    if version == 166:
        common = analyze(replay,True)
        result.update(decodificado_sin_restauracion=common,
                      delta_restauracion_mov_s=delta(common,b))
    else:
        common = b
    result["delta_mov_menos_directo_mismo_reloj_s"] = delta(a,common)
    return result


def atlas(src: Path):
    """Vistas RGB previas al redondeo. Ejes rama, cuadro, fila, columna, canal."""
    meta = validate(src)
    n = len(meta["directUS"])
    data = np.memmap(src, mode="r", dtype="<u2", offset=8, shape=(2, n, 256, 144, 3))
    require(int(data.max()) <= 255*225, "Media RGB fuera de rango")
    return meta, data


def process(src: Path, folder: Path, reader=None, version=160):
    meta, data = atlas(src)
    n = len(meta["directUS"])
    original = folder / "Original.mov"
    restore_movie(src,original,meta)
    a, b = folder / "Directo.mov", folder / "Decodificado.mov"
    to_video(a,data[0],meta["directUS"])
    to_video(b,data[1],meta["decodedUS"])
    # Comparación subnivel previa al redondeo. Son diferencias de imagen, no de T90.
    error = 0.0
    for direct, file in zip(*data, strict=True):
        error += float(np.abs(direct.astype(np.int32) - file).mean()) / 225
    summary = dict(investigacion=True, cuadros=n, descartados=meta["dropped"],
                   omitidos=meta["skipped"], saltos=meta["gaps"], error_rgb=error/n,
                   desfase_us=max(abs(x-y) for x,y in zip(meta["directUS"],meta["decodedUS"])))
    if reader is not None:
        summary.update(compare(reader,version,a,b))
    return summary


def run(src: Path, save: Path | None = None, reader=None, version=160):
    # Solo crear la carpeta solicitada si pasan todas las comprobaciones.
    if save is not None:
        require(not save.exists() and not save.is_symlink() and save.parent.is_dir(),
                "Elegir un destino nuevo en una carpeta existente")
    with tempfile.TemporaryDirectory(prefix="capilar162-", dir=save.parent if save else None) as tmp:
        folder = Path(tmp) / "Par"
        folder.mkdir(mode=0o700)
        summary = process(src,folder,reader,version)
        for video in folder.iterdir():
            video.chmod(0o600)
        if save:
            save.mkdir(mode=0o700)
            try:
                os.replace(folder,save)
            except BaseException:
                save.rmdir()
                raise
        return summary


def main():
    parser = argparse.ArgumentParser(description="Solo investigación local. La toma puede identificar a una persona.")
    parser.add_argument("archivo", type=Path)
    parser.add_argument("--guardar", type=Path, help="Conservar los tres videos en una carpeta nueva")
    parser.add_argument("--lector", type=int, choices=(160,166), help="Usar el lector de investigación local")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        reader = None
        if args.lector:
            if args.lector == 166:
                from lector166 import Reader
            else:
                from lector160 import Reader
            reader = Reader()
        result = run(args.archivo,args.guardar,reader,args.lector)
    except (ValueError,OSError,subprocess.SubprocessError,ImportError,RecursionError) as exc:
        parser.exit(1, "Importación cancelada. " + (str(exc) if isinstance(exc, ValueError)
             else "Revisa archivo, espacio, FFmpeg, Python y dependencias locales.") + "\n")
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))


if __name__ == "__main__":
    main()
