const colors=['#52e5dc','#a5abff','#f7c775','#ef9adb','#94cdff','#fc9f86','#b7e396']
const $=s=>document.querySelector(s),pct=n=>(100*n).toFixed(1)+'%',num=n=>n.toFixed(3)
let data,output,example=0,revision=0
const presets=[[48,174,126,28,97,210,225,8,0,0,4,5,1,6,7],[29,90,118,23,98,172,127,5.1,0,0,7,7,0,4,8],[69,114,159,29,96,232,180,5.8,1,0,3,4,1,7,6]]
const line=(k,v)=>'<div class="line"><span>'+k+'</span><b>'+v+'</b></div>'
function bars(obj,format,top=20){
 const pairs=Object.entries(obj).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]))
 return pairs.slice(0,top).map(([k,v])=>line(k,format(v))+'<div class="bar"><div style="background:'+(v<0?'#cd6345':'#2464cb')+';width:'+pct(Math.abs(v/(pairs[0][1]||1)))+'"></div></div>').join('')
}
document.querySelectorAll('nav button').forEach((b,i)=>b.onclick=()=>{
 document.querySelector('.active').classList.remove('active');b.classList.add('active')
 if(i===3)monitor()
 document.querySelectorAll('section').forEach((s,j)=>s.hidden=i!==j)
})
function reset(){
 revision++;output=null;$('#error').textContent='';$('#pred').textContent=say('Run the simulation to see the new result.','شغّل المحاكاة عشان تشوف النتيجة الجديدة.')
 $('#importance').textContent='';$('#unit').textContent=''
}
async function run(demo=false){
 reset();const id=revision
 const body=Object.fromEntries(data.fields.map((k,i)=>[k,Number($('#f'+i).value)]))
 $('#pred').textContent='Running…'
 try{
 const r=await fetch('/api/lab'+(demo?'?demo=true':''),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
 const result=await r.json()
 if(id!==revision)return
 if(!r.ok)throw Error(result.detail)
 output=result
 renderOutput(result)
 }catch(e){if(id===revision){reset();$('#error').textContent=e.message}}
}
function load(){
 presets[example].forEach((v,i)=>$('#f'+i).value=v)
 return run(true)
}
function table(headers,rows){
 return '<table><tr>'+headers.map(x=>'<th>'+x+'</th>').join('')+'</tr>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</table>'
}
function analytics(){
 const c=data.condition,s=data.stay
 $('#variable').innerHTML=['Count',...Object.keys(data.means)].map(k=>'<option value="'+k+'">'+(k==='LengthOfStay'?'Days in hospital':simple(k))+'</option>').join('')
 $('#variable').onchange=()=>$('#bars').innerHTML=bars(data.means[$('#variable').value]||data.counts,v=>v.toLocaleString())
 $('#variable').onchange()
 $('#missing').innerHTML=bars(Object.fromEntries(Object.entries(data.missing).filter(([k,v])=>v)),v=>v.toLocaleString()+' · '+pct(v/30000))
 $('#comparison').innerHTML=table(['Candidate','Macro F1','MAE (days)'],Object.keys(c.validation).map(k=>[k,num(c.validation[k].macroF1)+(k===c.selected?' ✓':''),num(s.validation[k].MAE)+(k===s.selected?' ✓':'')]))
 $('#stress').innerHTML=table(['Sample','Accuracy','Macro F1','MAE (days)'],['test','fresh','shift'].map(k=>[k,pct(c[k].accuracy),num(c[k].macroF1),num(s[k].MAE)]))+'<p>Share of variation in stay length explained (R²) '+num(s.test.R2)+' · Average error if everyone gets the same estimate '+num(s.baselineMAE)+' days.</p>'
 $('#actual').innerHTML=c.classes.map(k=>'<option>'+k+'</option>').join('')
 $('#actual').onchange=()=>{
 const i=$('#actual').selectedIndex,row=c.matrix[i],n=row.reduce((a,b)=>a+b)
 $('#confusion').textContent='Predicted labels for '+n+' test records generated as '+c.classes[i]+'. Share found correctly '+pct(row[i]/n)+'.'
 $('#errors').innerHTML=bars(Object.fromEntries(c.classes.map((k,j)=>[k,row[j]])),x=>x)
 }
 $('#actual').value='Cancer';$('#actual').onchange()
}
async function init(){
 data=await (await fetch('/api/lab')).json()
 let html=''
 data.fields.forEach((k,i)=>{
 if([0,8].includes(i))html+=(i?'</div>':'')+'<h3>'+(i?'Lifestyle & history':'Measurements')+'</h3><div class="grid">'
 const [a,b]=data.limits[k]
 html+='<div><div class="caption"><label for="f'+i+'" id="caption'+i+'"></label><span></span></div>'+(b===1?'<select id="f'+i+'"><option value="0">No</option><option value="1">Yes</option></select>':'<input required type="number" id="f'+i+'" min="'+a+'" max="'+b+'" step="'+(i?'any':'1')+'">')+'</div>'
 })
 $('#entry').innerHTML=html+'</div>'
 $('#next').onclick=()=>{example=(example+1)%presets.length;load()}
 $('#task').onchange=explain
 $('#sim').oninput=reset
 $('#sim').onsubmit=async e=>{e.preventDefault();await run();if(innerWidth<781)$('aside').scrollIntoView()}
 $('#language').onclick=()=>{arabic=!arabic;localStorage.setItem('explain-ar',arabic?'yes':'no');language()}
 $('#technical').onchange=explain
 language();analytics();await load()
}
init().catch(e=>$('#error').textContent=e.message)
async function monitor(){
 try{
 const {n,psi}=await (await fetch('/api/lab/monitor')).json()
 $('#drift').innerHTML='<h3>'+n+' manually submitted profiles</h3>'+(n<100?'<progress max="100" value="'+n+'"></progress><p>Waiting for '+(100-n)+' more profiles before comparing distributions.</p>':'<p>Population stability index (PSI) since setup. Values at or above 0.20 are flagged for review. This measures input changes, not prediction accuracy.</p>'+bars(psi,v=>num(v)+(v>=.2?' · Review':'')))
 }catch(e){$('#drift').textContent='Monitoring unavailable. Try refreshing.'}
}
$('#refresh').onclick=monitor

function renderOutput(result){
 const c=result.condition
 const ranking=Object.entries(c.scores).sort((a,b)=>b[1]-a[1])
 $('#pred').innerHTML='<div class="estimate"><div><small>'+say('Closest match','أقرب حالة في المحاكاة')+'</small><h2>'+translated(c.label)+'</h2><b>'+pct(c.value)+'</b> '+say('model score','درجة النموذج')+'</div><div><small>'+say('Estimated stay','الإقامة المتوقعة')+'</small><h2>'+result.stay.value.toFixed(1)+' '+say('days','يوم')+'</h2>'+say('Average error ','متوسط الخطأ ') +data.stay.test.MAE.toFixed(2)+' '+say('days','يوم')+'</div></div><div id="spectrum">'+ranking.map(([k,v],i)=>'<button type="button" aria-label="'+k+' '+pct(v)+'" style="flex:'+v+';background:'+colors[i]+'"></button>').join('')+'</div><div id="legend">'+ranking.map(([k,v],i)=>'<button type="button"><i style="background:'+colors[i]+'"></i>'+translated(k)+' <b>'+pct(v)+'</b></button>').join('')+'</div>'
 $('#pred').insertAdjacentHTML('beforeend','<div class="note">'+say('Scores compare seven simulated labels. They do not measure your chance of illness.','الدرجات بتقارن بين ٧ حالات افتراضية، مش احتمال إصابتك بمرض.')+'</div>')
 const seg=[...document.querySelectorAll('#spectrum button')],leg=[...document.querySelectorAll('#legend button')]
 ;[...seg,...leg].forEach((el,i)=>{
    const focus=()=>[...seg,...leg].forEach((b,j)=>b.style.opacity=i%7===j%7?1:.38)
    el.onfocus=el.onpointerenter=el.onclick=focus
    el.onblur=el.onpointerleave=()=>[...seg,...leg].forEach(b=>b.style.opacity=1)
 })
 explain()
}
