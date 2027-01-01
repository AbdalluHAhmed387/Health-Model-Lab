const brandName='Health Model Lab'
document.title=brandName+' · '+(location.pathname.endsWith('heart.html')?'Heart survey':'Simulator')
document.querySelector('#brand').innerHTML='<svg width="34" height="36" viewBox="0 0 34 36" fill="none" stroke-width="4.8" stroke-linecap="round"><path stroke="#1760dc" d="M3 16v5m7-11v16m7-21v26"/><path stroke="#009d9c" d="M24 11v14m7-10v6"/></svg>'+brandName
const wave=document.querySelector('.wave')
if(wave){
 wave.setAttribute('viewBox','0 0 520 240')
 wave.innerHTML=Array.from({length:43},(_,i)=>'<path d="M-10 '+(150+i*2.4)+' C145 '+(90+i*4)+' 148 '+(332-i*6)+' 279 '+(125+i*2)+' S410 '+(8+i*2)+' 540 '+(110-i*2.8)+'" fill="none" stroke="'+(i<21?'#84bfff':'#40d9e8')+'" stroke-width="0.85"/>').join('')
}
