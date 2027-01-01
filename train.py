"""From the raw 2022 survey to a frozen, exhaustive inference table."""
import os
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[var]='4'
import sys, json, hashlib, itertools, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold, GroupShuffleSplit
from sklearn.metrics import (average_precision_score as ap, roc_auc_score, precision_recall_curve,
    confusion_matrix, precision_score, recall_score, f1_score, brier_score_loss)

fields='AgeCategory Sex GeneralHealth SmokerStatus PhysicalActivities HadAngina HadStroke HadDiabetes HadKidneyDisease HadCOPD DifficultyWalking'.split()
target='HadHeartAttack'
source=Path(sys.argv[1])
raw=pd.read_csv(source,usecols=fields+[target,'State'],dtype=str)
df=raw.dropna().copy()
for k in fields[5:]+[target]:
    if k=='HadDiabetes':
        df[k]=df[k].replace({'No, pre-diabetes or borderline diabetes':'No','Yes, but only during pregnancy (female)':'No'})
    df[k]=df[k].map({'No':'0','Yes':'1'})
assert not df.isna().any().any()
def split(f):
    a,b=next(GroupShuffleSplit(1,test_size=.2,random_state=42).split(f,groups=f.State))
    assert set(f.iloc[a].State).isdisjoint(f.iloc[b].State)
    return f.iloc[a],f.iloc[b]
dev,test=split(df)
train,val=split(dev)
print('rows',len(raw),len(train),len(val),len(test))
def encode(a,b):
    assert set(a.State).isdisjoint(b.State)
    enc=OneHotEncoder(dtype=np.float32,sparse_output=False)
    return enc,enc.fit_transform(a[fields]),a[target].astype(int).values,enc.transform(b[fields]),b[target].astype(int).values

folds=[encode(train.iloc[a],train.iloc[b]) for a,b in GroupKFold(3).split(train,groups=train.State)]
enc,X,y,V,vy=encode(train,val)
def factory(name,params):
    if name=='Logistic':
        return LogisticRegression(max_iter=600,tol=1e-7,**params)
    if name=='Forest':
        return RandomForestClassifier(random_state=42,n_jobs=6,**params)
    if name=='XGBoost':
        from xgboost import XGBClassifier
        return XGBClassifier(tree_method='hist',random_state=42,n_jobs=5,**params)
    if name=='LightGBM':
        from lightgbm import LGBMClassifier
        return LGBMClassifier(random_state=42,n_jobs=5,verbosity=-1,deterministic=True,force_col_wise=True,**params)
    from catboost import CatBoostClassifier
    return CatBoostClassifier(random_seed=42,thread_count=5,verbose=False,allow_writing_files=False,**params)

grid={
'Logistic':[dict(C=c) for c in [.001,.01,.1,1,10]],
'Forest':[dict(n_estimators=n,max_depth=d,min_samples_leaf=l) for n,d,l in [(80,9,60),(100,14,25),(120,18,10),(100,16,60)]],
'LightGBM':[dict(n_estimators=n,num_leaves=d,learning_rate=r,min_child_samples=80) for n,d,r in [(80,7,.1),(150,15,.05),(100,31,.08),(180,7,.06)]],
'XGBoost':[dict(n_estimators=n,max_depth=d,learning_rate=r,reg_lambda=3) for n,d,r in [(100,3,.1),(150,4,.06),(100,6,.08),(200,3,.07)]],
'CatBoost':[dict(iterations=n,depth=d,learning_rate=r) for n,d,r in [(120,4,.1),(160,6,.08),(120,8,.08),(220,5,.06)]]}
warnings.filterwarnings('ignore',message='X does not have valid feature names')
def score(m,x):
    return m.predict_proba(x)[:,1].astype(float)
def cutoff(s):
    p,r,t=precision_recall_curve(vy,s)
    return float(t[np.argmax((2*p*r/(p+r+1e-15))[:-1])])
trials={}
models={}
valid={}
for name,configs in grid.items():
    trials[name]=[]
    for params in configs:
        scores=[float(ap(ty,score(factory(name,params).fit(tx,yy),tv))) for _,tx,yy,tv,ty in folds]
        trials[name].append(dict(params=params,folds=scores,mean=float(np.mean(scores))))
        print(name,params,np.mean(scores),flush=True)
    best=max(trials[name],key=lambda t:t['mean'])
    models[name]=factory(name,best['params']).fit(X,y)
    valid[name]=score(models[name],V)
# Tune soft voting on validation only. Each candidate contains at least two models.
votes=[]
for size in range(2,6):
    for subset in itertools.combinations(models,size):
        pred=np.mean([valid[k] for k in subset],axis=0)
        votes.append(dict(members=list(subset),ap=float(ap(vy,pred))))
members=max(votes,key=lambda v:v['ap'])['members']
def ensemble(d):
    return np.mean([d[k] for k in members],axis=0)
valid['Ensemble']=ensemble(valid)
selection={k:dict(validation_ap=float(ap(vy,s)),threshold=cutoff(s)) for k,s in valid.items()}
winner=max(selection,key=lambda k:selection[k]['validation_ap'])
print('Locked selection',winner,selection,flush=True)

# Materialize all valid category combinations without executing a serialized model at runtime.
terms={k:list(c) for k,c in zip(fields,enc.categories_)}
profiles=pd.DataFrame(itertools.product(*terms.values()),columns=fields)
P=enc.transform(profiles)
def evaluate(x):
    d={k:score(m,x) for k,m in models.items()}
    d['Ensemble']=ensemble(d)
    return d
table=evaluate(P)[winner]
def indices(f):
    return np.ravel_multi_index([pd.Categorical(f[k],categories=v).codes for k,v in terms.items()],tuple(map(len,terms.values())))
assert np.allclose(table[indices(val)],valid[winner],atol=1e-7,rtol=0)
def metrics(y,s,t):
    pred=s>=t
    return dict(auc=float(roc_auc_score(y,s)),ap=float(ap(y,s)),precision=float(precision_score(y,pred)),
        recall=float(recall_score(y,pred)),f1=float(f1_score(y,pred)),brier=float(brier_score_loss(y,s)),
        prevalence=float(y.mean()),matrix=confusion_matrix(y,pred).tolist())
ty=test[target].astype(int).values
scores=evaluate(enc.transform(test[fields]))
assert np.allclose(table[indices(test)],scores[winner],atol=1e-7,rtol=0)
threshold=selection[winner]['threshold']
assert np.array_equal(table[indices(test)]>=threshold,scores[winner]>=threshold)
for k,s in scores.items():
    selection[k]['test']=metrics(ty,s,selection[k]['threshold'])
    print(k,selection[k]['test'])
ref={k:train[k].mode().iloc[0] for k in fields}
info=dict(name=winner,terms=terms,reference=ref,threshold=threshold,metrics=selection[winner]['test'],
    splits={k:dict(n=len(f),states=sorted(f.State.unique())) for k,f in zip(['train','validation','test'],[train,val,test])},
    sha256=hashlib.sha256(source.read_bytes()).hexdigest(),members=members if winner=='Ensemble' else [winner])
payload=table.astype('<f8').tobytes()
info['table_sha256']=hashlib.sha256(payload).hexdigest()
Path('scores.bin').write_bytes(payload)
Path('model.json').write_text(json.dumps(info,indent=2))
Path('benchmark.json').write_text(json.dumps(dict(winner=winner,comparison=selection,trials=trials,votes=votes),indent=2))

import os
if os.getenv("TRACK_RUNS")=="1":
    from tracking import track
    track("heart")
