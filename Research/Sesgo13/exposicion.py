"""Exploración posterior de la escena 0059. Mantener la semilla, ruido y movimiento."""
from pathlib import Path
import json
import math
import os
import subprocess
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import load, require
from Research.Identidad.generar import Escena, manos
from Research.Optica11.recompresion import recode
from Research.Sesgo13.escenas import plan
from Research.Sesgo13.evaluar import VARIANTS, outside


class Exposure(Escena):
    def capture(self, image, t):
        drift = math.tanh((t-self.start)/2.2)*self.sign
        osc = math.sin(1.3*t+self.wave)
        factor = 1 + self.amount*.026*drift + self.amount*.007*osc
        grain = self.noise.standard_normal((*image.shape[:2], 1), dtype=np.float32)
        data = image*factor + grain*.85
        return manos.cv.warpAffine(data, np.float32([[1,0,self.motion*osc],[0,1,self.motion*drift]]),
                                   (data.shape[1], data.shape[0]), borderMode=manos.cv.BORDER_REPLICATE)


def inspect(root, binary):
    lab = load(root/'build/original.csv')['0059']
    case = plan('replica')[59]
    _, i, group, seed, kind, scene, look, light, family, quality, target, length, rest, hidden, patchy, _ = case
    require(group == 'general' and light == 'exposicion' and quality == 'minima_compresion'
            and kind == 'completo' and not hidden and int(lab['seed']) == seed, 'Escena')
    truth = target - (1-float(lab['phase']))/float(lab['fps'])
    out = root/'exposicion'
    out.mkdir(exist_ok=True)
    os.chdir(out)
    result = []
    env = dict(os.environ, CAPILAR_AUDIT='1')
    for var in ('EXPORT', 'PULP_DIAG', 'CAPILAR_REFERENCE_215'):
        env.pop(var, None)
    for num, factor in enumerate([1, 0, .5, 1.5, -1]):
        tag = 'luz'+str(num)
        effect = Exposure(seed, family, light, False, patchy)
        effect.shape = max(1.2, effect.shape)
        effect.amount = factor
        effect.encoding = lambda hz, _: ['-crf', '6', '-g', str(max(1, hz//2))]
        row = manos.render((tag, i, scene, seed, look, hidden), duration=target, tail=0,
                           stress=effect, recording=length, rest_time=rest)
        require(row['release'] == float(lab['release']), 'Reloj')
        paths = [Path('build',tag,'0059.mp4')]
        for q in [18,26]:
            Path('build', tag+'-crf'+str(q)).mkdir(exist_ok=True)
            paths.append(Path(recode((tag,'0059',q))))
        data = subprocess.check_output([binary, *paths], text=True, env=env)
        values = list(map(json.loads, data.splitlines()))
        require(len(values) == len(paths), 'Resultados')
        for name, path, record in zip(VARIANTS, paths, values):
            if factor == 1:
                require(path.read_bytes() == (root/'build'/name/'0059.mp4').read_bytes(),
                        'No se reprodujo el archivo original ' + name)
            status = 'cifra' if record.get('point') else 'intervalo' if 'seconds' in record else 'rechazo'
            before = record.get('seconds') if status == 'cifra' else None
            after = record.get('refresh90', before)
            result.append(dict(luz=factor, calidad=name, salida=status, observado=before,
                               alternativa=record.get('refresh90'), referencia=truth,
                               fuera_antes=outside(before, truth) if before else None,
                               fuera_despues=outside(after, truth) if after else None))
            print(factor, name, status, before, record.get('refresh90'), flush=True)
    (root/'resultados/exposicion.json').write_text(json.dumps(result, ensure_ascii=False,
                                                            indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    inspect(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
