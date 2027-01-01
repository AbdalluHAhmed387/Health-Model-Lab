const $=s=>document.querySelector(s)
const names=['Age group','Sex','General health','Smoking status','Physical activity','Angina','Stroke','Diabetes','Kidney disease','Chronic obstructive lung disease (COPD)','Difficulty walking']
let model,keys,samples,index=0,revision=0
const pct=x=>(100*x).toFixed(1)+'%'
const fail=e=>$('#error').textContent=e.message
async function api(path,options){
 const r=await fetch('/api/'+path,options)
 if(!r.ok)throw Error((await r.json()).detail || 'Request failed')
 return path==='batch'?r.blob():r.json()
}
document.querySelectorAll('nav button').forEach((btn,i)=>btn.onclick=()=>{
 document.querySelector('.active').classList.remove('active')
 btn.classList.add('active')
 document.querySelectorAll('section').forEach((s,j)=>s.hidden=i!==j)
 $('#error').textContent=''
 if(i===2)report().catch(fail)
})
function reset(){
 revision++
 $('#error').textContent=''
 $('#status').textContent='READY'
 $('#result').innerHTML='<div class="big">—</div><p>Run the profile to see its score.</p>'
 $('#effects').textContent='Waiting for a classification.'
}
async function run(){
 reset()
 const id=revision
 const row=Object.fromEntries(keys.map((k,i)=>[k,i<5?$('#'+k).value:String(Number($('#'+k).checked))]))
 $('#status').textContent='RUNNING'
 try{
 const r=await api('predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(row)})
 if(id!==revision)return
 $('#status').textContent='COMPLETE'
 $('#result').innerHTML='<div class="big">'+pct(r.score)+'</div>Score for “Yes”<div class="meter"><i style="left:'+pct(model.threshold)+'"></i><span style="width:'+pct(r.score)+'"></span></div><div class="line"><b>Predicted response · '+(r.label?'Yes':'No')+'</b><span>Yes starts at '+pct(model.threshold)+'</span></div><p>Survey question: Have you ever had a heart attack?</p>'
 const parts=Object.entries(r.effects).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]))
 $('#effects').innerHTML=parts.slice(0,5).map(([k,v])=>'<div class="line">'+names[keys.indexOf(k)]+'<b>'+(v>0?'+':'')+v.toFixed(2)+" points"+'</b></div><div class="bar"><div style="width:'+pct(Math.abs(v/(parts[0][1]||1)))+';background:'+(v>0?'#bf6b40':'#31846c')+'"></div></div>').join('')
 }catch(e){if(id===revision){reset();fail(e)}}
}
function sample(){
 keys.forEach((k,i)=>{const el=$('#'+k),v=samples[index][i];if(i<5)el.value=v;else el.checked=v==='1'})
 return run()
}
async function init(){
 model=await api('model')
 keys=Object.keys(model.terms)
 samples=(await (await fetch('example.csv')).text()).trim().split(/\r?\n/).slice(1).map(x=>x.split(','))
 keys.forEach((k,i)=>{
 if(i<5)$('#inputs').innerHTML+='<label>'+names[i]+'<select id="'+k+'">'+model.terms[k].map(v=>'<option>'+v+'</option>').join('')+'</select></label>'
 else $('#flags').innerHTML+='<label class="flag">'+names[i]+'<input type="checkbox" id="'+k+'"></label>'
 })
 $('form').oninput=reset
 $('form').onsubmit=async e=>{e.preventDefault();await run();if(innerWidth<=780)$('aside').scrollIntoView()}
 $('#example').onclick=()=>{index=1-index;sample()}
 await sample()
}
async function report(){
 const {metrics:m,splits:s,usage:u}=await api('model')
 const cards={ 'ROC AUC':m.auc,'Average precision':m.ap,Precision:m.precision,Recall:m.recall,F1:m.f1,'Positive share':m.prevalence}
 $('#report').innerHTML='<h2>'+model.name+' · 11 survey fields</h2><p>State-level split of the complete survey records. Training '+s.train.n.toLocaleString()+' · Validation '+s.validation.n.toLocaleString()+' · Test '+s.test.n.toLocaleString()+'. The threshold is the score where the model switches to Yes. Precision tells you how often Yes was correct. Recall tells you how many reported cases it found. F1 balances both. ROC AUC measures how well the scores rank the two groups. Average precision summarizes performance across thresholds.</p><div class="grid">'+Object.entries(cards).map(([k,v])=>'<div class="metric">'+k+'<b>'+v.toFixed(3)+'</b></div>').join('')+'</div><h3>Test confusion matrix</h3><table><tr><th>Reported</th><th>Predicted no</th><th>Predicted yes</th></tr>'+m.matrix.map((row,i)=>'<tr><th>'+(i?'Yes':'No')+'</th><td>'+row.join('</td><td>')+'</td></tr>').join('')+'</table><p>Held out: '+s.test.states.join(', ')+'.</p><p>Responses were collected together. Associations may reflect events after a heart attack. Scores are unweighted and have no prospective validation.</p>Processed records including automatic examples: '+u.records
}
$('#upload').onsubmit=async e=>{
 e.preventDefault();$('#notice').textContent='';$('#error').textContent=''
 try{
 const url=URL.createObjectURL(await api('batch',{method:'POST',body:$('#upload input').files[0]}))
 const a=document.createElement('a');a.href=url;a.download='results.csv';a.click()
 setTimeout(()=>URL.revokeObjectURL(url),10000)
 $('#notice').textContent='Results ready.'
 }catch(e){fail(e)}
}
$('.wave').innerHTML=Array.from({length:21},(_,i)=>'<path d="M0 85 Q80 '+(50+i*4)+' 125 85 T195 76 L212 90 L235 '+(5+i*2)+' L256 '+(140-i)+' L277 76 Q305 '+(55+i*3)+' 330 84 T450 75" stroke="#bbf997" stroke-width=".8" fill="none"/>').join('')
init().catch(fail)

