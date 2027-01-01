"""Run from this directory with dev dependencies. Optional input: Kaggle zip or CSV."""
import sys,json,warnings
from pathlib import Path
import numpy as np
import pandas as pd
from generator import generate
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,f1_score,mean_absolute_error, r2_score, confusion_matrix
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.ensemble import RandomForestClassifier,RandomForestRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from lightgbm import LGBMClassifier,LGBMRegressor

warnings.filterwarnings('ignore',message='X does not have valid feature names')
raw=generate()
if len(sys.argv)>1:
    published=pd.read_csv(sys.argv[1],float_precision='round_trip')
    pd.testing.assert_frame_equal(raw,published,check_exact=True)
    raw=published
    print('Kaggle matched exactly')
label='Medical Condition'
stay='LengthOfStay'
cols=['Age','Glucose','Blood Pressure','BMI','Oxygen Saturation','Cholesterol','Triglycerides','HbA1c','Smoking','Alcohol','Physical Activity','Diet Score','Family History','Stress Level','Sleep Hours']
def clean(df):
    x=df[cols].copy()
    for c in ['Physical Activity','Stress Level','Diet Score','Triglycerides']:
        x[c]=x[c].clip(lower=0)
    x['Oxygen Saturation']=x['Oxygen Saturation'].clip(upper=100)
    return x

dev,test=train_test_split(raw,test_size=.2,random_state=71)
train,val=train_test_split(dev,test_size=.2,random_state=71)
assert not(set(train.index)&set(val.index) or set(dev.index)&set(test.index))
assert not raw[cols].duplicated().any()
med=clean(train).median()
def features(df):
    x=clean(df).fillna(med)
    x['Glucose_HbA1c']=x.Glucose*x.HbA1c
    x['Lipid_ratio']=x.Triglycerides/x.Cholesterol
    return x.to_numpy()
fresh=generate(409,6000)
shift=generate(409,6000,True)
summary=dict(fields=cols,medians=med.to_dict(),missing=raw.isna().sum().to_dict(),
    counts=raw[label].value_counts().to_dict(),means=raw.groupby(label)[cols+[stay]].mean().round(2).to_dict(),
    splits=[len(train),len(val),len(test)])
for task in [label,stay]:
    clf=task==label
    key='condition' if clf else 'stay'
    def xy(d):
        f=d.dropna(subset=[task])
        return features(f),f[task].values
    x,y=xy(train)
    v,t=xy(val)
    def evaluate(m,a,b):
        pred=m.predict(a)
        if clf:
            return dict(macroF1=f1_score(b,pred,average='macro'),accuracy=accuracy_score(b,pred))
        return dict(MAE=mean_absolute_error(b,pred),R2=r2_score(b,pred))
    candidates={'Linear':make_pipeline(StandardScaler(),LogisticRegression(max_iter=600) if clf else Ridge()),
        'Forest':(RandomForestClassifier if clf else RandomForestRegressor)(n_estimators=90,min_samples_leaf=4,n_jobs=5,random_state=71)}
    for leaves,n,rate in [(7,100,.1),(15,120,.06),(31,100,.06),(15,180,.04)]:
        candidates[f'LGBM-{leaves}-{n}-{rate}']=(LGBMClassifier if clf else LGBMRegressor)(
            num_leaves=leaves,n_estimators=n,learning_rate=rate,random_state=71,n_jobs=4,verbosity=-1)
    scores={}
    for name,m in candidates.items():
        scores[name]=evaluate(m.fit(x,y),v,t)
        print(key,name,scores[name],flush=True)
    best=max(scores,key=lambda k:scores[k]['macroF1'] if clf else -scores[k]['MAE'])
    m=candidates[best]
    assert best.startswith('LGBM'),best
    m.booster_.save_model(key+'.txt')
    a,b=xy(test)
    report=dict(selected=best,validation=scores,trainN=len(y),valN=len(t),testN=len(b),test=evaluate(m,a,b),
        fresh=evaluate(m,*xy(fresh)),shift=evaluate(m,*xy(shift)))
    if clf:
        report.update(classes=list(m.classes_),matrix=confusion_matrix(b,m.predict(a),labels=m.classes_).tolist())
    else:
        report.update(baselineMAE=float(abs(b-np.median(y)).mean()))
    summary[key]=report
    print(report)
Path('lab.json').write_text(json.dumps(summary,indent=2))

import os
if os.getenv("TRACK_RUNS")=="1":
    from tracking import track
    track("lab")
