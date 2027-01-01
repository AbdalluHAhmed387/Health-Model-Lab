import unittest,csv,json,math
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path

data=Path('web/example.csv').read_bytes()
a,b=list(csv.DictReader(data.decode().splitlines()))
def call(endpoint='model',body=None,status=200):
    if isinstance(body,dict):
        body=json.dumps(body).encode()
    req=Request('http://127.0.0.1:8746/api/'+endpoint,body,{'Content-Type':'text/csv' if endpoint=='batch' else 'application/json'})
    try:
        resp=urlopen(req,timeout=10)
    except HTTPError as e:
        resp=e
    with resp:
        payload=resp.read()
        assert resp.status==status,(resp.status,payload[:100])
        return payload if endpoint=='batch' else json.loads(payload)

class Tests(unittest.TestCase):
    def test_examples(self):
        for i,row in enumerate([a,b]):
            r=call('predict',row)
            self.assertEqual(r['label'],i)
            for k,v in call()['reference'].items():
                other=call('predict',{**row,k:v})
                self.assertAlmostEqual(r['effects'][k],100*(r['score']-other['score']))
    def test_parity(self):
        rows=list(csv.DictReader(call('batch',data).decode().splitlines()))
        for row,src in zip(rows,[a,b],strict=True):
            self.assertEqual(float(row['score']),call('predict',src)['score'])
    def test_missing(self):call('predict',{},422)
    def test_extra(self):call('predict',dict(a,Name='x'),422)
    def test_type(self):call('predict',dict(a,HadStroke=True),422)
    def test_unknown(self):call('predict',dict(a,Sex='NA'),422)
    def test_invalid_csv(self):
        for raw in [b'',b'\xff',data.splitlines()[0],data.replace(b'Sex',b'AgeCategory'),data+b'bad',data.replace(b'Female',b'=1')]:
            call('batch',raw,422)
    def test_limits(self):
        h,r,_=data.splitlines()
        call('batch',h+b'\n'+(r+b'\n')*1000)
        call('batch',h+b'\n'+(r+b'\n')*1001,422)
        call('batch',b'x'*256001,413)
    def test_disjoint(self):
        groups=[set(x['states']) for x in call()['splits'].values()]
        self.assertEqual(sum(map(len,groups)),len(set.union(*groups)))
    def test_parallel(self):
        with ThreadPoolExecutor(6) as pool:
            self.assertEqual(list(pool.map(lambda row:call('predict',row)['label'],[a,b]*10)),[0,1]*10)
