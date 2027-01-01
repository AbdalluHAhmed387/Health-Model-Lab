from pathlib import Path
import os,sqlite3,json,bisect,math
from contextlib import closing
ref=json.loads(Path(__file__).with_name('reference.json').read_text())
def observe(profile=None):
    db=os.environ.get('LAB_DB',str(Path(__file__).with_name('lab.sqlite')))
    with closing(sqlite3.connect(db)) as c,c:
        c.execute('CREATE TABLE IF NOT EXISTS histogram (field TEXT, bucket INTEGER, n INTEGER, PRIMARY KEY(field,bucket))')
        if profile:
            c.executemany('INSERT INTO histogram VALUES (?,?,1) ON CONFLICT(field,bucket) DO UPDATE SET n=n+1',[(k,bisect.bisect_left(v['cuts'],profile[k])) for k,v in ref.items()])
        actual={k:[0]*len(v['counts']) for k,v in ref.items()}
        for k,i,n in c.execute('SELECT * FROM histogram'):
            actual[k][i]=n
    n=sum(actual['Age'])
    psi={}
    if n>=100:
        for k,v in actual.items():
            expected=ref[k]['counts']
            pairs=[((a+.5)/(n+.5*len(v)),(b+.5)/(sum(expected)+.5*len(v))) for a,b in zip(v,expected)]
            psi[k]=sum((p-q)*math.log(p/q) for p,q in pairs)
    return dict(n=n,psi=psi)
