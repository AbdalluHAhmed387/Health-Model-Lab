from playwright.sync_api import sync_playwright
from lab import simulate,lab
import random
rng=random.Random(9)
rows=[{k:rng.randint(a,b) for k,(a,b) in lab['limits'].items()} for _ in range(30)]
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome')
    page=browser.new_page()
    page.goto('http://127.0.0.1:8747/')
    results=page.evaluate('async rows=>{const [e]=await bundle;return rows.map(row=>simulateLocal(e,row))}',rows)
    errors=[]
    for row,result in zip(rows,results):
        for k,r in simulate(row,True).items():
            for key in ['base','raw','value']:
                errors.append(abs(result[k][key]-r[key]))
            errors.extend(abs(v-result[k]['effects'][j]) for j,v in r['effects'].items())
    print('Maximum score and SHAP error',max(errors))
    assert max(errors)<1e-8
    browser.close()
