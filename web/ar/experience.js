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
const entries=[...document.querySelectorAll('[data-i]')];
const english=Object.fromEntries(entries.map(e=>[e.dataset.i,e.textContent]));
const model=document.getElementById('model');
const status=document.getElementById('status'),reset=document.getElementById('reset'),rotate=document.getElementById('rotate');
let arabic=new URLSearchParams(location.search).get('lang')==='ar';
let state='loading',loaded=false,rotating=false,timer;
const statusText={
 loading:['Loading interactive model…','جارٍ تحميل النموذج التفاعلي…'],
 ready:['',''],failed:['Interactive model unavailable. The static preview and downloads are still available.','العرض التفاعلي غير متاح. يمكنك مشاهدة الصورة أو تنزيل النموذج.'],
 arFailed:['AR is not available on this device or permission was denied. You can still explore the 3D model.','الواقع المعزز غير متاح على جهازك أو لم تُمنح الأذونات. يمكنك استكشاف النموذج ثلاثي الأبعاد.']
};
function renderStatus(){status.textContent=statusText[state][arabic?1:0]}
function language(){
 document.documentElement.lang=arabic?'ar':'en';document.documentElement.dir=arabic?'rtl':'ltr';
 for(const e of entries){if(e!==status)e.textContent=(arabic?translations:english)[e.dataset.i]||english[e.dataset.i]}
 document.getElementById('language').textContent=arabic?'English':'العربية';
 document.getElementById('language').setAttribute('aria-label',arabic?'Switch to English':'التبديل إلى العربية');
 model.setAttribute('alt',arabic?'نموذج ثلاثي الأبعاد تفسيري مصغر للمعبد الكبير في عمّان بستة أعمدة أمامية وسقف مُعاد بناؤه': 'Interpretive 3D miniature of the Great Temple of Amman, with six front columns and a reconstructed roof');
 renderStatus();
}
document.getElementById('language').addEventListener('click',()=>{
 arabic=!arabic;const q=new URL(location.href); q.searchParams.set('lang',arabic?'ar':'en');history.replaceState(null,'',q);language();
});
function fail(){if(!loaded){state='failed';model.parentElement.dataset.failed='true';renderStatus()}}
model.addEventListener('load',()=>{
 loaded=true;state='ready';delete model.parentElement.dataset.failed;clearTimeout(timer);renderStatus();reset.disabled=false;rotate.disabled=false;
});
model.addEventListener('error',fail);
model.addEventListener('ar-status',e=>{
 if(e.detail?.status==='failed'){state='arFailed';renderStatus()}
 else if(e.detail?.status==='session-started'||e.detail?.status==='object-placed'||e.detail?.status==='not-presenting'){
  state=loaded?'ready':'loading';renderStatus();
 }
});
reset.addEventListener('click',()=>{if(!loaded)return;model.cameraOrbit='35deg 65deg 110%';model.cameraTarget='auto auto auto';model.fieldOfView='34deg';model.jumpCameraToGoal()});
rotate.addEventListener('click',()=>{if(!loaded)return;rotating=!rotating;model.autoRotate=rotating;rotate.setAttribute('aria-pressed',String(rotating))});
timer=setTimeout(fail,18000);
language();
