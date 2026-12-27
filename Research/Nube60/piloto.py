"""Piloto opcional en un proyecto nuevo. El modo predeterminado solo verifica el plan en el Mac."""
from pathlib import Path
from datetime import datetime,timezone
import os,sys,subprocess,secrets,json,time,hashlib
from comparar import FOLDER,HERE,BASE,validate,summarize,equivalent

REGION='us-central1'
TASKS=5
LIMIT=180
BUILD=600

def cost():
    # Tarifas de lista de CPU y memoria para Run Jobs en Iowa, sin aplicar capa gratuita.
    run=TASKS*LIMIT*(.000018+.000002)
    return dict(seconds_per_task=LIMIT,tasks=TASKS,retries=0,region=REGION,
                run_usd=round(run,5),build_usd=round(BUILD/60*.006,4),
                note='Sin almacenamiento, red, arranque, impuestos ni conversión. No constituye un límite de cobro.')

def source():
    m=validate()
    ref=json.loads((HERE/'Mac.json').read_text())
    computed=hashlib.sha256(json.dumps({k:v for k,v in m.items() if k!='id'},sort_keys=True).encode()).hexdigest()
    if computed!=m['id'] or m['id']!=ref['id']:
        raise ValueError('La entrada difiere del ensayo local.')
    if (HERE/'Dockerfile').read_text().splitlines()[-1]!='CMD ["python", "-B", "-u", "capas.py"]':
        raise ValueError('Contenedor inesperado.')
    return m,ref

def call(*args,project=None,timeout=180):
    cmd=['gcloud','--configuration=capilar','--quiet']
    if project:
        cmd+=['--project='+project]
    p=subprocess.run(cmd+list(args),text=True,capture_output=True,timeout=timeout,
          env=dict(os.environ,CLOUDSDK_CORE_DISABLE_USAGE_REPORTING='1',
                   CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK='1'))
    if p.returncode:
        raise RuntimeError(' '.join(args[:3])+' — '+p.stderr[-1200:])
    return p.stdout.strip()

def identity():
    rows=json.loads(call('billing','accounts','list','--format=json'))
    eligible=[v['name'].split('/')[-1] for v in rows if v.get('currencyCode')=='CLP'
              and v.get('open') and v.get('displayName')=='Mi cuenta de facturación']
    if len(eligible)!=1:
        raise RuntimeError('La cuenta de facturación revisada no se identifica de forma unívoca.')
    return eligible[0]

def create_plan(project):
    registry=f'{REGION}-docker.pkg.dev/{project}/prueba/zonas:v60'
    builder=f'compilar@{project}.iam.gserviceaccount.com'
    worker=f'evaluar@{project}.iam.gserviceaccount.com'
    return dict(project=project,registry=registry,builder=builder,worker=worker,
      bucket=f'gs://{project}-entrada',job='capas-60',
      build={'steps':[{'name':'gcr.io/cloud-builders/docker','args':['build','--tag',registry,'.']}],
         'images':[registry],'timeout':str(BUILD)+'s','options':{'logging':'CLOUD_LOGGING_ONLY'},
         'serviceAccount':'projects/'+project+'/serviceAccounts/'+builder})

def execute():
    m,ref=source()
    account=identity()
    project='capilar-lab-'+secrets.token_hex(5)
    d=create_plan(project)
    builder,worker=d['builder'],d['worker']
    bucket=d['bucket']
    record=BASE/(project+'.json')
    flags={}
    def checkpoint(key,val=True):
        flags[key]=val
        record.write_text(json.dumps(dict(project=project,created=flags),indent=2))
        print(key,flush=True)
    def cmd(*args,**options):
        return call(*args,project=project,**options)
    # Un proyecto recién creado y exclusivo impide afectar proyectos existentes.
    print('Proyecto exclusivo',project,flush=True)
    call('projects','create',project,'--name=Capilar laboratorio')
    checkpoint('proyecto')
    try:
        checkpoint('vinculacion_iniciada')
        call('billing','projects','link',project,'--billing-account='+account)
        checkpoint('vinculado')
        cmd('services','enable','run.googleapis.com','cloudbuild.googleapis.com',
           'artifactregistry.googleapis.com','storage.googleapis.com','iam.googleapis.com','logging.googleapis.com',
           timeout=300)
        checkpoint('servicios')
        cmd('iam','service-accounts','create','compilar')
        checkpoint('compilar')
        cmd('iam','service-accounts','create','evaluar')
        checkpoint('evaluar')
        cmd('storage','buckets','create',bucket,'--location='+REGION,'--uniform-bucket-level-access',
             '--public-access-prevention','--soft-delete-duration=0')
        checkpoint('entrada')
        cmd('artifacts','repositories','create','prueba','--location='+REGION,'--repository-format=docker')
        checkpoint('registro')
        account_arg='--member=serviceAccount:'+builder
        cmd('projects','add-iam-policy-binding',project,account_arg,'--role=roles/logging.logWriter','--condition=None')
        cmd('artifacts','repositories','add-iam-policy-binding','prueba','--location='+REGION,
            account_arg,'--role=roles/artifactregistry.writer')
        cmd('storage','buckets','add-iam-policy-binding',bucket,account_arg,'--role=roles/storage.objectViewer')
        checkpoint('permisos')
        config=BASE/'cloudbuild.json'
        config.write_text(json.dumps(d['build']))
        start=time.monotonic()
        source()
        cmd('builds','submit',str(FOLDER),'--region='+REGION,'--config='+str(config),
            '--gcs-source-staging-dir='+bucket+'/codigo','--suppress-logs',timeout=BUILD+210)
        built=time.monotonic()-start
        checkpoint('contenedor')
        cmd('run','jobs','create',d['job'],'--region='+REGION,'--image='+d['registry'],
            '--service-account='+worker,'--cpu=1','--memory=1Gi','--tasks='+str(TASKS),
            '--parallelism='+str(TASKS),'--max-retries=0','--task-timeout='+str(LIMIT)+'s')
        checkpoint('trabajo')
        started=time.monotonic()
        cmd('run','jobs','execute',d['job'],'--region='+REGION,'--wait',timeout=LIMIT*TASKS+120)
        seconds=time.monotonic()-started
        checkpoint('terminado')
        filt='resource.type="cloud_run_job" AND resource.labels.job_name="capas-60" AND jsonPayload.c60.ref="'+m['id']+'"'
        rows=[]
        for _ in range(15):
            logs=json.loads(cmd('logging','read',filt,'--limit=10','--freshness=1h','--format=json'))
            rows=[u['jsonPayload']['c60'] for u in logs]
            if len(rows)>=5:
                break
            time.sleep(4)
        obs=summarize(m,rows)
        equivalent(ref,obs)
        obs.update(build= built,launch_and_wait=seconds,task_seconds=[u['seconds'] for u in rows],
                   region=REGION,execution=datetime.now(timezone.utc).isoformat())
        (BASE/'Cloud.json').write_text(json.dumps(obs,indent=2)+'\n')
        checkpoint('paridad')
    finally:
        issues=[]
        def release(key,*args):
            if not flags.get(key):
                return
            try:
                cmd(*args)
                checkpoint('retirado_'+key)
            except Exception as exc:
                issues.append((key,str(exc)))
        release('trabajo','run','jobs','delete',d['job'],'--region='+REGION)
        release('registro','artifacts','repositories','delete','prueba','--location='+REGION)
        release('entrada','storage','rm','--recursive',bucket)
        release('compilar','iam','service-accounts','delete',builder)
        release('evaluar','iam','service-accounts','delete',worker)
        release('vinculacion_iniciada','billing','projects','unlink',project)
        if issues:
            raise RuntimeError('Revisar la limpieza del proyecto exclusivo '+project+': '+str(issues))
        checkpoint('limpio')

if __name__=='__main__':
    if sys.argv[1:]==['--ejecutar-proyecto-nuevo']:
        execute()
    elif len(sys.argv)==1:
        source()
        print('Simulación local del plan. Sin llamadas remotas.')
        print(json.dumps(cost(),indent=2,ensure_ascii=False))
    else:
        sys.exit('Opción inválida.')
