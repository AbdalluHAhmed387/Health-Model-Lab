let arabic=localStorage.getItem('explain-ar')==='yes'
const say=(en,ar)=>arabic?ar:en
const glossary=[
['Age in years','العمر بالسنين','Age of the fictional person.','عمر الشخص في المثال.'],
['Blood sugar','سكر الدم الحالي','A single sugar reading in the simulation.','قراءة واحدة لسكر الدم وقت القياس.'],
['Blood pressure','ضغط الدم','One generated reading. This dataset does not include the usual pair of numbers.','المحاكاة فيها رقم واحد للضغط، مش قراءتين زي جهاز الضغط.'],
['Body mass index','مؤشر كتلة الجسم','A number calculated from weight and height. Use the example if you do not know it.','رقم بيجمع بين الوزن والطول. لو مش عارفه جرّب المثال الجاهز.'],
['Blood oxygen (%)','نسبة الأكسجين في الدم','The simulated oxygen saturation percentage.','نسبة تشبع الدم بالأكسجين في المثال.'],
['Cholesterol','الكوليسترول','A simulated measurement of a fatty substance in blood.','قياس افتراضي لمادة دهنية موجودة في الدم.'],
['Blood fats','الدهون الثلاثية','Triglycerides are one type of fat in the blood.','نوع من الدهون الموجودة في الدم.'],
['Average blood sugar','السكر التراكمي','A1C is a percentage reflecting average blood sugar over about three months. It is not the same scale as a single reading.','نسبة بتعكس متوسط سكر الدم خلال حوالي ٣ شهور. متكتبش هنا رقم قراءة السكر الحالية.'],
['Smokes','بيدخّن','Does this fictional person smoke?','هل الشخص في المثال بيدخّن؟'],
['Drinks alcohol','بيشرب كحول','Yes or no. The dataset does not record quantity.','اختار نعم أو لا. الكمية مش مسجلة.'],
['Activity level','مستوى النشاط','A simulation score. A higher number means more activity, not hours.','رقم للمحاكاة، كل ما يزيد معناه نشاط أكتر. مش عدد ساعات.'],
['Diet score','درجة النظام الغذائي','An invented score in the generator, with no clinical scale.','درجة افتراضية من مولّد الداتا. ملهاش مقياس طبي.'],
['Family history','تاريخ مرضي في العيلة','The generator uses a single yes or no flag. No specific illness is recorded.','هل فيه تاريخ مرضي في العيلة؟ الداتا ما بتحددش مرض معين.'],
['Stress level','مستوى التوتر','A higher simulation score means more stress.','كل ما الرقم يزيد بيمثّل توتر أكتر في المحاكاة.'],
['Hours of sleep','ساعات النوم','Number of hours slept in the example.','عدد ساعات النوم في المثال.'],
['Current and average sugar together','تأثير السكر الحالي والتراكمي مع بعض','Calculated automatically by multiplying the two readings. The model also uses each reading separately.','التطبيق بيضرب قراءة السكر الحالي في التراكمي تلقائيًا. ده مش تحليل تالت ومش مطلوب منك تحسبه.'],
['Blood fats compared with cholesterol','الدهون الثلاثية مقارنة بالكوليسترول','Automatically calculated by dividing triglycerides by cholesterol.','التطبيق بيقسم الدهون الثلاثية على الكوليسترول تلقائيًا. مش مطلوب منك تدخل قيمة إضافية.']]
const diagnoses={Arthritis:'التهاب المفاصل',Asthma:'الربو',Healthy:'بدون حالة مسجّلة',Obesity:'السمنة',Hypertension:'ارتفاع ضغط الدم',Diabetes:'السكري',Cancer:'السرطان'}
const translated=k=>arabic?diagnoses[k]||k:k
const keyList=()=>[...data.fields,'Glucose × HbA1c','Triglycerides / cholesterol']
const simple=k=>glossary[keyList().indexOf(k)]?.[+arabic]||translated(k)
function help(i){
 const g=glossary[i]
 $('#guide').innerHTML='<h2>'+g[+arabic]+'</h2><p>'+g[2+Number(arabic)]+'</p><bdi>'+keyList()[i]+'</bdi><button class="primary" onclick="this.parentElement.close()">'+say('Got it','تمام')+'</button>'
 $('#guide').showModal()
}
const hint=i=>'<button type="button" class="hint" aria-label="'+say('Explain ','شرح ')+glossary[i][+arabic]+'" onclick="help('+i+')">?</button>'
function language(){
 const ar=arabic
 $('.layout').dir=$('#guide').dir=ar?'rtl':'ltr'
 $('.layout').lang=ar?'ar':'en'
 $('#language').textContent=say('شرح بالعربي','English')
 $('#sim h2').textContent=say('Profile inputs','بيانات المثال')
 $('#next').textContent=say('↻ Next profile','مثال تاني ↻')
 $('#sim .primary').textContent=say('Run simulation','شغّل المحاكاة')
 $('#sim h3').textContent=say('Measurements','القياسات')
 $('#sim h3:nth-of-type(2)').textContent=say('Lifestyle & history','العادات والتاريخ العائلي')
 $('#simNote').textContent=say('Use the example values or change a few. Tap ? for help.','جرّب القيم الجاهزة أو عدّل أي رقم. اضغط على ؟ عشان تفهم معناه.')
 $('#task').options[0].text=say('Condition','الحالة')
 $('#task').options[1].text=say('Stay','الإقامة')
 $('#technicalLabel').textContent=say('Technical details','التفاصيل الفنية')
 $('aside article h2').textContent=say('What mattered most?','إيه اللي أثّر في النتيجة؟')
 data.fields.forEach((k,i)=>{
   $('#caption'+i).textContent=simple(k)
   $('#caption'+i).nextElementSibling.innerHTML=hint(i)
   if(data.limits[k][1]===1){$('#f'+i).options[0].text=say('No','لا');$('#f'+i).options[1].text=say('Yes','نعم')}
 })
 if(output)renderOutput(output);else reset()
}
function explain(){
 if(!output)return
 const k=$('#task').value,r=output[k],tech=$('#technical').checked
 const target=k==='stay'?say('the estimated stay','مدة الإقامة'):say('the score for ','درجة ')+translated(output.condition.label)
 $('#unit').textContent=tech?'TreeSHAP · '+(k==='stay'?'days':'raw class score')+' · baseline '+num(r.base):say('Longer bars mean a stronger effect on '+target+'. They show how the model scored this example, not medical causes.','الشريط الأطول معناه تأثير أكبر على '+target+' في المثال ده. ده تفسير لحساب النموذج، مش سبب طبي.')
 const list=Object.entries(r.effects).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1])).slice(0,5)
 $('#importance').innerHTML=list.map(([field,x])=>{
 const direction= x>=0?say('Raised','رفع'):say('Lowered','خفّض')
 return line('<span>'+(tech?field:simple(field))+'</span>'+hint(keyList().indexOf(field)),'<bdi>'+(tech?(x>0?'+':'')+num(x):direction+(x>=0?' ↑':' ↓'))+'</bdi>')+'<div class="bar"><div style="width:'+pct(Math.abs(x/(list[0][1]||1)))+';background:'+(x>=0?'#2464cb':'#cd6345')+'"></div></div>'
 }).join('')
}
