// Path-dependent TreeSHAP via integration of each leaf's multilinear extension.
const bundle=Promise.all(['engine.json','model.json','reference.json','scores.bin'].map(async f=>{
 const r=await fetch(f);if(!r.ok)throw Error('Model download failed. Reload to retry.')
 return f.endsWith('bin')?new Float64Array(await r.arrayBuffer()):r.json()
}))
function explainTrees(trees,x,quad){
 const values=x.map(()=>0)
 function visit(t,path){
  if(typeof t==='number'){
   const entries=[...path]
   for(const [a,w] of quad){
    let prod=w*t
    for(const [i,[z,o]] of entries)prod*=z+a*(o-z)
    for(const [i,[z,o]] of entries)values[i]+=prod*(o-z)/(z+a*(o-z))
   }
   return
  }
  const [i,limit,p,l,r]=t, [z,o]=path.get(i)||[1,1],left=x[i]<=limit
  visit(l,new Map(path).set(i,[z*p,left?o:0]))
  visit(r,new Map(path).set(i,[z*(1-p),left?0:o]))
 }
 trees.forEach(t=>visit(t,new Map()))
 return values
}
function simulateLocal({lab,trees,quad},row){
 const keys=[...lab.fields,'Glucose × HbA1c','Triglycerides / cholesterol']
 const x=[...lab.fields.map(k=>row[k]),row.Glucose*row.HbA1c,row.Triglycerides/row.Cholesterol]
 const result={}
 for(const [key,forest] of Object.entries(trees)){
  const names=lab.condition.classes,n=key==='stay'?1:names.length
  const raw=Array(n).fill(0)
  forest.forEach((t,j)=>{
   while(typeof t!=='number')t=t[x[t[0]]<=t[1]?3:4]
   raw[j%n]+=t
  })
  const best=raw.indexOf(Math.max(...raw)),sum=raw.reduce((a,v)=>a+Math.exp(v),0)
  const scores=raw.map(v=>Math.exp(v)/sum)
  const effects=explainTrees(forest.filter((_,i)=>i%n===best),x,quad)
  result[key]={raw:raw[best],base:raw[best]-effects.reduce((a,b)=>a+b,0),value:n===1?raw[0]:scores[best],effects:Object.fromEntries(keys.map((k,i)=>[k,effects[i]]))}
  if(n>1)Object.assign(result[key],{label:names[best],scores:Object.fromEntries(names.map((k,i)=>[k,scores[i]]))})
 }
 return result
}
async function localRequest(path,opt={}){
 const [engine,m,ref,table]=await bundle
 const respond=x=>Response.json(x)
 const hist=JSON.parse(localStorage.getItem('lab-hist-v1')||'null')||Object.fromEntries(Object.entries(ref).map(([k,v])=>[k,v.counts.map(()=>0)]))
 if(path==='/api/lab/monitor'){
  const n=hist.Age.reduce((a,b)=>a+b,0),psi={}
  if(n>=100)for(const [k,v] of Object.entries(hist)){
   const counts=ref[k].counts,total=counts.reduce((a,b)=>a+b,0)
   psi[k]=v.reduce((s,x,i)=>{
    const p=(x+.5)/(n+.5*v.length),q=(counts[i]+.5)/(total+.5*v.length)
    return s+(p-q)*Math.log(p/q)
   },0)
  }
  return respond({n,psi})
 }
 if(path.startsWith('/api/lab')){
  if(!opt.body)return respond(engine.lab)
  const row=JSON.parse(opt.body)
  if(!path.includes('demo=true')){
   for(const [k,v] of Object.entries(ref))hist[k][v.cuts.filter(t=>row[k]>t).length]++
   localStorage.setItem('lab-hist-v1',JSON.stringify(hist))
  }
  return respond(simulateLocal(engine,row))
 }
 const records=Number(localStorage.getItem('survey-count')||0)
 if(path==='/api/model')return respond({...m,usage:{records}})
 const keys=Object.keys(m.terms)
 function lookup(row){
  let i=0
  for(const k of keys){
   const j=m.terms[k].indexOf(row[k])
   if(j===-1)throw Error('Check the value for '+k)
   i=i*m.terms[k].length+j
  }
  return table[i]
 }
 if(path==='/api/predict'){
  const row=JSON.parse(opt.body),score=lookup(row)
  const effects=Object.fromEntries(keys.map(k=>[k,100*(score-lookup({...row,[k]:m.reference[k]}))]))
  localStorage.setItem('survey-count',records+1)
  return respond({score,label:Number(score>=m.threshold),effects})
 }
 if(opt.body.size>256000)throw Error('File exceeds 256 KB.')
 const [header,...lines]=(await opt.body.text()).trim().split(/\r?\n/).map(l=>l.split(',').map(s=>s.replace(/^"(.*)"$/,'$1')))
 if(header.length!==keys.length||!keys.every(k=>header.includes(k))||!lines.length||lines.length>1000)throw Error('Use the CSV template with 1–1,000 records.')
 const out=lines.map((l,j)=>{
  if(l.length!==keys.length)throw Error('Check row '+(j+1))
  const score=lookup(Object.fromEntries(header.map((k,i)=>[k,l[i]])))
  return [j+1,Number(score>=m.threshold),score].join(',')
 })
 localStorage.setItem('survey-count',records+out.length)
 return new Response(['row,predicted_response,score',...out].join('\n'),{headers:{'Content-Type':'text/csv'}})
}
