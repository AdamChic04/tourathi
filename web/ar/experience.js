'use strict';
const translations={
back:'مسافر عبر الزمن',location:'جبل القلعة، عمّان، الأردن',title:'معبد هرقل',
subtitle:'استكشف الماضي الروماني عبر نموذج ثلاثي الأبعاد تفسيري للمعبد الكبير في عمّان، ثم ضع نسخة مصغرة في المكان المحيط بك.',
viewer:'إعادة بناء ثلاثية الأبعاد',prototype:'نموذج بحثي أولي',loading:'جارٍ تحميل النموذج التفاعلي…',
ar:'اعرضه في محيطك',reset:'إعادة ضبط العرض',rotate:'تدوير تلقائي',hint:'اسحب للدوران · قرّب أو أبعد بإصبعين',
arHelp:'على هاتف يدعم الواقع المعزز، اختر «اعرضه في محيطك» لوضع نموذج بمقياس 1:50 على سطح مستوٍ. على الأجهزة الأخرى يمكنك استكشاف النموذج ثلاثي الأبعاد.',
era:'العصر الروماني',facts:'الهيكل الموثق',date:'م · تاريخ البناء وفق النقش',podium:'أبعاد المصطبة',columns:'ارتفاع العمود مع قاعدته',facade:'عدد أعمدة الواجهة',
source:'اقرأ التوثيق الأثري من أكور ↗',source2:'أبحاث ترميم المعبد الكبير ↗',
accuracyTitle:'ما الذي أُعيد بناؤه؟',accuracy:'تستند نسب المصطبة وأعمدة الواجهة إلى القياسات المنشورة. أما السقف والحجرة الداخلية والدرج والزخارف فهي تصورات تفسيرية وليست تفاصيل تاريخية مؤكدة أو نموذجًا مساحيًا دقيقًا. ونسبة المعبد إلى هرقل تسمية شائعة غير مؤكدة قطعًا.',
models:'ملفات النموذج ثلاثي الأبعاد',download:'تنزيل نموذج GLB',foot:'نموذج أولي · وضع نسخة مصغرة فقط. المطابقة التلقائية مع الآثار الفعلية والتعرف على الموقع والمراجعة التاريخية المتخصصة مراحل لاحقة.'
};
Object.assign(translations,{
 back:'→ مسافر عبر الزمن',facts:'التاريخ وتفاصيل إعادة البناء',reset:'إعادة ضبط',rotate:'تدوير',expand:'تكبير',all:'نظرة عامة',front:'المدخل',detail:'الأعمدة',top:'من الأعلى',camera:'قارن بالكاميرا',upload:'اختر صورة',ar:'ضع مجسماً بالواقع المعزز',opacity:'ظهور المعبد',close:'خروج',
 help:'طابق المجسم يدوياً مع الكاميرا أو الصورة. اسحب للتدوير واستخدم إصبعين للتقريب أو التحريك. تبقى الصورة على جهازك.',
 arHelp:'للعرض المصغّر بمقياس ١ إلى ٥٠، اختر سطحاً مستوياً بطول ٩٠ سم تقريباً.'
});
const $=id=>document.getElementById(id);
const model=$('model'),video=document.querySelector('video'),photo=$('photo');
const entries=[...document.querySelectorAll('[data-i]')],english=entries.map(el=>el.textContent);
const buttons=[...document.querySelectorAll('#views button')];
const views=[
 ['32deg 69deg 103%','auto auto auto','34deg','Drag to look around this proposed reconstruction. An inscription dates construction to 161–166 CE.','اسحب لاستكشاف هذا التصوّر للمعبد. يؤرخ نقش بناءه بين عامي ١٦١ و١٦٦ ميلادية.'],
 ['0deg 84deg 88%','0m 0.20m 0.22m','32deg','Six columns framed the entrance. The stairs and triangular roof show one possible design.','تصدّرت المدخل ستة أعمدة. الدرج والسقف المثلث تصوّر محتمل للتصميم.'],
 ['18deg 81deg 57%','0.12m 0.285m 0.235m','21deg','Each column stood 13.5 metres tall including its base. The carved details here are an interpretation.','بلغ ارتفاع العمود مع قاعدته ١٣٫٥ مترًا. تفاصيل النحت هنا اجتهاد فني.'],
 ['0deg 3deg 102%','auto auto auto','34deg','The podium measured 43 by 27 metres. Look for the broad approach along its short side.','بلغت أبعاد المصطبة ٤٣ × ٢٧ مترًا. لاحظ المدخل الواسع على الضلع القصير.']
];
let ar=new URLSearchParams(location.search).get('lang')==='ar',view=0,stream,url,serial=0,ready=false;
let message=['Loading temple…','جارٍ تحميل المعبد…'];
const tr=(en,arabic)=>ar?arabic:en;
function labels(){
 document.documentElement.lang=ar?'ar':'en';document.documentElement.dir=ar?'rtl':'ltr';
 entries.forEach((el,i)=>el.textContent=tr(english[i],translations[el.dataset.i]));
 $('language').textContent=tr('العربية','English');
 model.alt=tr('Proposed reconstruction of the Temple of Hercules','تصوّر لإعادة بناء معبد هرقل');
 $('story').textContent=views[view][ar?4:3];
 $('rotate').textContent=model.autoRotate?tr('Pause','إيقاف'):tr('Rotate','تدوير');
 $('expand').textContent=document.body.classList.contains('expanded')?tr('Collapse','تصغير'):tr('Expand','تكبير');
 $('status').textContent=tr(...message);
}
function say(en='',arabic=''){message=[en,arabic];$('status').textContent=tr(...message)}
$('language').onclick=()=>{ar=!ar;const u=new URL(location.href);u.searchParams.set('lang',ar?'ar':'en');history.replaceState(null,'',u);labels()};
function spin(on){
 model.autoRotate=on;$('rotate').setAttribute('aria-pressed',String(on));labels()
}
function focusView(i){
 view=i;spin(false);model.resetTurntableRotation(0);
 [model.cameraOrbit,model.cameraTarget,model.fieldOfView]=views[i];
 buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));
}
buttons.forEach((b,i)=>b.onclick=()=>focusView(i));
$('reset').onclick=()=>focusView(0);
$('rotate').onclick=()=>spin(!model.autoRotate);
$('expand').onclick=()=>{document.body.classList.toggle('expanded');labels()};
function blend(){
 const value=$('opacity').value;
 model.style.opacity=value/100;document.querySelector('output').textContent=value+'%';
}
$('opacity').oninput=blend;
function exit(){
 serial++;
 stream?.getTracks().forEach(t=>t.stop());stream=null;video.srcObject=null;
 if(url)URL.revokeObjectURL(url);url=null;photo.removeAttribute('src');
 video.hidden=photo.hidden=$('blend').hidden=true;
 model.style.opacity=1;model.shadowIntensity=1.3;
 $('camera').disabled=!ready;$('ar').hidden=$('arHelp').hidden=!ready||!model.canActivateAR;
 if(ready)say()
}
function compare(el){
 el.hidden=$('blend').hidden=false;$('ar').hidden=$('arHelp').hidden=true;
 $('opacity').value=60;blend();model.shadowIntensity=0;focusView(1);say();
 $('studio').scrollIntoView({block:'center'})
}
$('close').onclick=exit;
$('camera').onclick=async()=>{
 exit();const id=serial;$('camera').disabled=true;
 say('Allow camera access to compare.','اسمح باستخدام الكاميرا للمقارنة.');
 try{
 const media=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'}},audio:false});
 if(id!==serial){media.getTracks().forEach(t=>t.stop());return}
 stream=media;video.srcObject=media;video.hidden=false;
 await video.play();if(id!==serial)return;
 compare(video);stream.getVideoTracks()[0].onended=()=>{if(id===serial)exit()}
 }catch{if(id===serial){exit();say('Camera unavailable. Choose a photo instead.','الكاميرا غير متاحة. اختر صورة للمقارنة.')}}
};
$('upload').onclick=()=>$('file').click();
$('file').onchange=async e=>{
 const file=e.target.files[0];if(!file)return;e.target.value='';
 exit();const id=serial;
 try{url=URL.createObjectURL(file);photo.src=url;await photo.decode();if(id===serial)compare(photo)}
 catch{if(id===serial){exit();say('Try a JPEG or PNG photo.','جرّب صورة JPEG أو PNG.')}}
};
window.addEventListener('pagehide',exit);
document.addEventListener('visibilitychange',()=>{if(document.hidden&&(stream||$('camera').disabled&&ready))exit()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(document.body.classList.contains('expanded'))$('expand').click();else if(ready)exit()}});
function arError(){say('AR could not start. You can still compare with a photo.','تعذّر تشغيل الواقع المعزز. يمكنك المقارنة بصورة.')}
$('ar').onclick=async()=>{say();spin(false);try{await model.activateAR()}catch{arError()}};
model.addEventListener('ar-status',e=>{if(e.detail.status==='failed')arError()});
function loaded(){
 ready=true;[...buttons,$('rotate'),$('reset'),$('camera'),$('upload')].forEach(b=>b.disabled=false);
 $('ar').hidden=$('arHelp').hidden=!model.canActivateAR;say()
}
function fail(){if(!ready)say('3D unavailable. Reload to retry or open the model below.','تعذّر العرض. أعد تحميل الصفحة أو نزّل النموذج أدناه.')}
model.addEventListener('load',loaded);model.addEventListener('error',fail);
labels();if(model.loaded)loaded();setTimeout(fail,20000);
