from capturar81 import HOME,process,ProcessPoolExecutor,json,time
if __name__=='__main__':
    f=HOME/'inversion.json'
    while not f.is_file():time.sleep(3)
    with ProcessPoolExecutor(3) as pool:
        tasks=[(HOME/'inversion'/'clips'/(r['key']+'.mp4'),r['sha']) for r in json.loads(f.read_text())]
        print(len(list(pool.map(process,tasks))))
