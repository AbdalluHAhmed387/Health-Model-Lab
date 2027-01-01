import json,numpy as np
from generator import generate
from sklearn.model_selection import train_test_split
from pathlib import Path
a,_=train_test_split(generate(),test_size=.2,random_state=71)
a,_=train_test_split(a,test_size=.2,random_state=71)
ref={}
for k,median in json.loads(Path('lab.json').read_text())['medians'].items():
    x=a[k].fillna(median)
    if k=='Oxygen Saturation':x=x.clip(upper=100)
    if k in ['Physical Activity','Stress Level','Diet Score','Triglycerides']:x=x.clip(lower=0)
    cuts=[.5] if x.nunique()==2 else np.unique(x.quantile([.2,.4,.6,.8])).tolist()
    ref[k]=dict(cuts=cuts,counts=np.bincount(np.searchsorted(cuts,x),minlength=len(cuts)+1).tolist())
Path('reference.json').write_text(json.dumps(ref))
