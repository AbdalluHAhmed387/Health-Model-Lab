"""Import saved runs using MLflow's local file store or an explicit tracking server."""
import os,json
from pathlib import Path
os.environ.setdefault("MLFLOW_ALLOW_FILE_STORE","true")
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY","true")
import mlflow
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI",Path("mlruns").resolve().as_uri()))
def record(task,name,params,metrics):
    with mlflow.start_run(run_name=name):
        mlflow.set_tag("task",task)
        mlflow.log_params(params)
        mlflow.log_metrics(metrics)

def track(scope='all'):
    if scope!='heart':
        data=json.loads(Path('lab.json').read_text())
        for k in ('condition','stay'):
            mlflow.set_experiment('Simulation-'+k)
            for name,metrics in data[k]['validation'].items():
                params={'seed':71,'train_rows':data[k]['trainN'],'selected':name==data[k]['selected']}
                if name.startswith('LGBM'):
                    _,leaves,n,lr=name.split('-')
                    params.update(num_leaves=leaves,n_estimators=n,learning_rate=lr)
                values={'validation_'+m:v for m,v in metrics.items()}
                if params['selected']:
                    for group in ['test','fresh','shift']:
                        values.update({group+'_'+m:v for m,v in data[k][group].items()})
                record(k,name,params,values)
    if scope!='lab':
        mlflow.set_experiment('Heart-survey')
        b=json.loads(Path('benchmark.json').read_text())
        for name,rows in b['trials'].items():
            for r in rows:
                record('tuning',name,r['params'],dict(cv_ap=r['mean'],**{f'fold_{i}':v for i,v in enumerate(r['folds'])}))
        for v in b['votes']:
            record('voting',' + '.join(v['members']),{'members':v['members']},{'validation_ap':v['ap']})
        for k,r in b['comparison'].items():
            record('heart',k,dict(selected=k==b['winner'],threshold=r['threshold']),dict(validation_ap=r['validation_ap'],**{'test_'+n:v for n,v in r['test'].items() if n!='matrix'}))
if __name__=='__main__':
    track()
    print(len(mlflow.search_runs(search_all_experiments=True,output_format='list')))
