import hashlib, struct
import csv, io, json, math, os, sqlite3
from contextlib import closing
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError

root = Path(__file__).resolve().parent
model = json.loads((root/'model.json').read_text())
terms = model['terms']
payload = (root/'scores.bin').read_bytes()
if hashlib.sha256(payload).hexdigest() != model['table_sha256']:
    raise RuntimeError("Model table checksum mismatch")
size = math.prod(map(len, terms.values()))
scores = struct.unpack(f'<{size}d', payload)
if not all(0 <= p <= 1 for p in scores):
    raise RuntimeError("Invalid model scores")

def lookup(row):
    pos = 0
    for field, cats in terms.items():
        pos = pos * len(cats) + cats.index(row[field])
    return scores[pos]

app = FastAPI(title="Health Model Lab",version="3.0")
db = os.getenv("PULSE_DB", str(root/'pulse.sqlite'))

@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({'detail':'Expected a JSON object with string categories.'},422)

@app.middleware("http")
async def limit(request: Request, call_next):
    if request.method == 'POST':
        length = request.headers.get('content-length','')
        if not length.isdecimal() or len(length)>7 or int(length)>256000:
            return JSONResponse({'detail':'Send up to 256 KB with Content-Length.'},413)
    response = await call_next(request)
    response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response

def count(kind, n):
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute('CREATE TABLE IF NOT EXISTS totals(kind TEXT PRIMARY KEY, runs INTEGER, records INTEGER)')
        if kind:
            conn.execute('INSERT INTO totals VALUES (?,1,?) ON CONFLICT(kind) DO UPDATE SET runs=runs+1, records=records+excluded.records',(kind,n))
        return dict(zip(['runs','records'],conn.execute('SELECT coalesce(sum(runs),0),coalesce(sum(records),0) FROM totals').fetchone()))

def classify(row, index=1):
    if set(row)!=set(terms):
        raise HTTPException(422,'Use the exact fields in the CSV template.')
    for key,values in terms.items():
        if row[key] not in values:
            raise HTTPException(422,f'Row {index}: invalid {key}')
    score = lookup(row)
    # Difference in percentage points when just one input returns to its modal value.
    effects = {k: 100*(score-lookup({**row, k:v})) for k,v in model['reference'].items()}
    return dict(score=score,label=int(score>=model['threshold']),effects=effects)

@app.get('/api/model')
def metadata():
    return {**model,'usage':count(None,0)}

@app.post('/api/predict')
def predict(row: dict[str,str]):
    result = classify(row)
    count('single',1)
    return result

@app.post('/api/batch')
async def batch(request: Request):
    try:
        rows = csv.reader(io.StringIO((await request.body()).decode('utf-8-sig'),newline=''),strict=True)
        header = next(rows,[])
        if len(header)!=len(terms) or set(header)!=set(terms):
            raise HTTPException(422,'Check column names against the template.')
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(['row','predicted_response','score'])
        n = 0
        for n,values in enumerate(rows,1):
            if n>1000 or len(values)!=len(header):
                raise HTTPException(422,f'Check row {n}. Limit 1,000 complete rows.')
            r = classify(dict(zip(header,values)),n)
            writer.writerow([n,r['label'],r['score']])
        if not n:
            raise HTTPException(422,'Add at least one record.')
    except (UnicodeError,csv.Error):
        raise HTTPException(422,'Invalid UTF-8 CSV.') from None
    count('batch',n)
    return Response(out.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="results.csv"'})

from lab import router
app.include_router(router)
app.mount('/',StaticFiles(directory=root/'web',html=True))

