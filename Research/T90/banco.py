"""Compila el banco autónomo. No necesita dependencias ni vídeos."""
from pathlib import Path
import concurrent.futures, csv, os, subprocess
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'build'/'T90'
DURATIONS = ('0.4','0.6','0.8','1','1.5','2','2.5','3','4','5','6','8')

def sample(t):
    dest = OUT/f'celdas-{t}.csv'
    with dest.open('w') as stream:
        subprocess.run([OUT/'Banco',t], stdout=stream, check=True)
    print('T90',t,flush=True)
    return dest

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run(['swiftc','-O','-wmo','Sources/Signal.swift','Research/T90/Banco.swift',
                    '-o',OUT/'Banco'],cwd=ROOT,check=True)
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get('THREADS',5))) as executor:
        files = list(executor.map(sample, DURATIONS))
    with (OUT/'celdas.csv').open('w') as f:
        for i, path in enumerate(files):
            lines = path.read_text().splitlines(keepends=True)
            assert len(lines)==2881
            f.writelines(lines[int(i>0):])
    data = list(csv.DictReader((OUT/'celdas.csv').open()))
    assert len(data)==34560
    for row in data:
        n = int(row['emitidas'])
        assert 0 <= n <= int(row['central']) <= int(row['total'])
        assert bool(row['de_s'])==(n>1)
        if n:
            parts = ('efecto_oculto_s','efecto_pico_s','efecto_cola_s','residuo_s')
            assert abs(float(row['sesgo_s'])-sum(float(row[k]) for k in parts)) < 3e-6
        else:
            assert not row['sesgo_s'] and not row['mae_s']
    print(len(data),'celdas,',sum(int(r['total']) for r in data),'ensayos')
if __name__=='__main__':
    main()
