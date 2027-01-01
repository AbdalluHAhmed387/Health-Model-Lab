import json, math
from pathlib import Path
import numpy as np
import lightgbm as lgb
from fastapi import APIRouter,HTTPException
from threading import Lock

router=APIRouter(prefix='/api/lab')
base=Path(__file__).resolve().parent
lab=json.loads((base/'lab.json').read_text())
models={k:lgb.Booster(model_file=str(base/(k+'.txt'))) for k in ['condition','stay']}
lock=Lock()
fields=lab['fields']
features=fields+['Glucose × HbA1c','Triglycerides / cholesterol']
lab['limits']=dict(zip(fields,[(10,89),(1,400),(1,300),(1,80),(1,100),(1,500),(0,600),(1,20),(0,1),(0,1),(0,20),(0,20),(0,1),(0,20),(0,24)]))

@router.get('')
def details():
    return lab

@router.post('')
def simulate(profile:dict,demo:bool=False):
    if set(profile)!=set(fields):
        raise HTTPException(422,'Use exactly the 15 simulation fields.')
    for k,(lo,hi) in lab['limits'].items():
        v=profile[k]
        if type(v) not in (float,int) or not lo<=v<=hi or ((hi==1 or k=='Age') and int(v)!=v):
            raise HTTPException(422,f'Invalid value for {k}')
    x=np.array([[profile[k] for k in fields]+[profile['Glucose']*profile['HbA1c'],profile['Triglycerides']/profile['Cholesterol']]],dtype=float)
    out={}
    with lock:
        for key,m in models.items():
            logits=m.predict(x,raw_score=True,num_threads=1).reshape(-1)
            values=m.predict(x,num_threads=1).reshape(-1)
            shap=m.predict(x,pred_contrib=True,num_threads=1).reshape(-1,len(features)+1)
            if not np.allclose(shap.sum(axis=1),logits,atol=1e-8,rtol=0):
                raise RuntimeError('SHAP verification failed')
            i=int(values.argmax())
            out[key]=dict(value=float(values[i]),raw=float(logits[i]),base=float(shap[i,-1]),effects=dict(zip(features,shap[i,:-1].tolist())))
            if key=='condition':
                names=lab[key]['classes']
                out[key].update(label=names[i],scores=dict(zip(names,values.tolist())))
    if not demo:
        observe(profile)
    return out

from drift import observe
@router.get('/monitor')
def monitoring():
    return observe()
