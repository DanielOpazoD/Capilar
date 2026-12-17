from inferir63 import ROOT,HERE,save,paths,digest
import json

def main():
    timing=json.loads((ROOT/'gpu/timing.json').read_text())
    count=0;seen=0
    for phase in timing['stages']:
        s=phase['phase']
        files=[json.loads((ROOT/f'gpu/{s}{j}.json').read_text()) for j in range(3)]
        models=[m for f in files for m in f['models']]
        assert all(f['gpu']==files[0]['gpu'] for f in files)
        assert set(paths(s))=={ROOT/'gpu'/m['name'] for m in models}
        assert all(digest(ROOT/'gpu'/m['name'])==m['sha256'] for m in models)
        phase.update(models=len(models),accelerator=files[0]['gpu'],clips=files[0]['n'],
            sequences=sum(m['seen'] for m in models),pairs=files[0].get('pairs'),
            parameters=dict(batch=files[0]['batch'],steps=models[0]['steps'],torch=files[0]['torch'],cuda=files[0]['cuda']),
            sequencesPerSecondPerGPU=sum(m['seen'] for m in models)/sum(m['seconds'] for m in models))
        count+=len(models);seen+=phase['sequences']
    rate=.00036522+20*.000018+80*.000002
    total=timing['build']*.006/60+sum(p['jobs']*p['client'] for p in timing['stages'])*rate
    save(HERE/'Gpu.json',dict(timing,models=count,seen=seen,estimateUSD=total,
        runUSDperSecond=rate,buildUSDperMinute=.006,sources=['https://cloud.google.com/run/pricing','https://cloud.google.com/build/pricing']))
if __name__=='__main__':main()
