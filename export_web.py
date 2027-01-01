from pathlib import Path
import shutil,json,sys
import numpy as np
from lab import lab,models
dest=Path(sys.argv[1])
shutil.copytree('web',dest,dirs_exist_ok=True)
for f in ['reference.json','model.json','scores.bin']:
    shutil.copy2(f,dest/f)
def tree(t):
    if 'leaf_value' in t:return t['leaf_value']
    l=t['left_child']
    assert t['decision_type']=='<='
    return [t['split_feature'],t['threshold'],l.get('internal_count',l.get('leaf_count'))/t['internal_count'],tree(l),tree(t['right_child'])]
nodes,weights=np.polynomial.legendre.leggauss(10)
trees={k:[tree(t['tree_structure']) for t in m.dump_model()['tree_info']] for k,m in models.items()}
(dest/'engine.json').write_text(json.dumps(dict(lab=lab,trees=trees,quad=list(zip((nodes+1)/2,weights/2))),separators=(',',':')))
for f in ['index.html','heart.html']:
    p=dest/f
    s=p.read_text(encoding='utf-8-sig').replace('<script src="brand.js"','<script src="engine.js"></script><script src="brand.js"').replace('href="/docs"','href="index.html"').replace('API docs ↗','Simulator').replace('API ↗','Simulator').replace('since setup','since setup').replace('Compare the latest simulations','Compare simulations on this browser').replace('Only aggregate usage counts are saved.','Only aggregate counts are saved in this browser.')
    p.write_text(s,encoding='utf8')
for f in ['lab.js','app.js']:
    p=dest/f
    p.write_text(p.read_text(encoding='utf-8-sig').replace("fetch('/api/","localRequest('/api/"),encoding='utf8')
shutil.copy('engine.js',dest)
