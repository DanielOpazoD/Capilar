#!/usr/bin/env python3
"""Convierte una tabla de un registrador independiente en la referencia 280 sin conservar metadatos."""
import argparse
import csv
import json
import os
from pathlib import Path


def validate(ok, message):
    if not ok:
        raise ValueError(message)


def convert(path, dark, count_error, timing_us, origin):
    """Solo acepta tiempo relativo y tres canales adquiridos simultáneamente."""
    validate(origin in ("synthetic","instrument"),"Origen")
    validate(0<=dark<=1e9 and 0<count_error<=1e9 and 0<=timing_us<=250000,"Cotas")
    validate(path.stat().st_size<=8_000_000,"CSV demasiado grande")
    data=[]
    with path.open(encoding="utf-8-sig",newline="") as stream:
        reader=csv.reader(stream,strict=True)
        validate(next(reader,[])==["us","counts","beacon","trigger"],"Cabecera")
        for i,row in enumerate(reader,2):
            validate(len(data)<60_000 and len(row)==4 and row[3] in ("0","1"),f"Fila {i}")
            try:
                us,counts,beacon,active=int(row[0]),float(row[1]),float(row[2]),row[3]=="1"
            except ValueError:
                raise ValueError(f"Formato numérico en fila {i}") from None
            validate(0<=us<=120_000_000 and dark+count_error<counts<=1e9
                     and 0<=beacon<=1e9,f"Escala en fila {i}")
            if data:
                validate(0<us-data[-1]["us"]<=8000,f"Reloj en fila {i}")
                validate(active or not data[-1]["trigger"],f"Disparo en fila {i}")
            data.append(dict(us=us,counts=counts,beacon=beacon,trigger=active))
    validate(len(data)>=2 and not data[0]["trigger"] and data[-1]["trigger"],"Disparo")
    result=dict(schema="capilar-photodiode-280",origin=origin,independent=True,
                dark=dark,countError=count_error,timingUS=timing_us,rows=data)
    encoded=json.dumps(result,allow_nan=False,separators=(",",":")).encode()
    validate(len(encoded)<=8_000_000,"JSON demasiado grande")
    return encoded


def save(data,path):
    # No sustituir originales ni seguir enlaces. Crear con acceso del propietario.
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as f:
        f.write(data)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv",type=Path)
    parser.add_argument("json",type=Path)
    parser.add_argument("--oscuro",type=float,required=True)
    parser.add_argument("--error-cuentas",type=float,required=True)
    parser.add_argument("--tiempo-us",type=int,required=True)
    parser.add_argument("--origen",choices=["synthetic","instrument"],required=True)
    parser.add_argument("--independiente",action="store_true",required=True,
                        help="Confirmo que los datos no proceden de la cámara ni de su vídeo.")
    args=parser.parse_args()
    try:
        save(convert(args.csv,args.oscuro,args.error_cuentas,args.tiempo_us,args.origen),args.json)
    except (ValueError,csv.Error) as problem:
        parser.error(str(problem))
    except OSError:
        parser.error("No se pudo abrir el CSV o crear un JSON nuevo. Comprueba los permisos y el destino.")
    print("Referencia creada. La app verificará el reloj, las anclas y el disparo.")
