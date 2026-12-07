const languageNames={ara:'Arabic',eng:'English',urd:'Urdu',hin:'Hindi',fas:'Persian',rus:'Russian',fra:'French',deu:'German',ita:'Italian',spa:'Spanish',tur:'Turkish',ind:'Indonesian',msa:'Malay',ben:'Bengali',swa:'Swahili'};
const collectionNames={bukhari:'Sahih al-Bukhari',muslim:'Sahih Muslim',abudawud:'Sunan Abu Dawud',tirmidhi:'Jami at-Tirmidhi',nasai:'Sunan an-Nasai',ibnmajah:'Sunan Ibn Majah'};
const form=document.getElementById('searchForm');
const reminder=document.getElementById('reminder');
const results=document.getElementById('results');
form.addEventListener('submit',e=>{e.preventDefault();reminder.showModal();});
document.getElementById('cancelSearch').onclick=()=>reminder.close();
let searchInProgress=false;
document.getElementById('continueSearch').onclick=async()=>{reminder.close();if(searchInProgress)return;searchInProgress=true;const button=form.querySelector('button[type=submit]');button.disabled=true;button.textContent='Searching...';results.setAttribute('aria-busy','true');try{await runSearch();}finally{searchInProgress=false;button.disabled=false;button.textContent='Search';results.setAttribute('aria-busy','false');}};
document.querySelectorAll('[data-book]').forEach(b=>b.onclick=()=>{document.getElementById('collection').value=b.dataset.book;document.getElementById('query').focus();});
function add(parent,tag,value,cls){const el=document.createElement(tag);el.textContent=value;if(cls)el.className=cls;parent.appendChild(el);return el;}
async function loadEvidence(card,r){
const details=add(card,'details','','evidence');
add(details,'summary','Scholarly grading and source references');
const content=add(details,'div','','evidence-content');
details.addEventListener('toggle',async()=>{
if(!details.open||details.dataset.loaded)return;
if(details.dataset.loading)return;
details.dataset.loading='true';
content.textContent='Loading source evidence...';
try{
const response=await fetch('/api/evidence/'+encodeURIComponent(r.id));
if(!response.ok)throw new Error('Evidence unavailable');
const e=await response.json();
content.replaceChildren();
add(content,'h4','Attributed scholarly grading');
const grades=e.scholarly_grades||[];
if(!grades.length)add(content,'p','No grading supplied for this source record.','meta');
for(const g of grades){add(content,'p',(g.scholar||'Scholar not specified')+' - '+(g.grade||'Grade not specified'),'grade');}
add(content,'p','Grading attribution has not been independently verified.','meta');
add(content,'h4','Source provenance');
add(content,'p','Dataset: '+(e.source_name||'Unavailable'),'meta');
add(content,'p','Reference: '+JSON.stringify(e.original_reference),'meta');
add(content,'p','Source file: '+e.relative_path,'meta');
add(content,'p','Revision: '+e.revision,'meta');
add(content,'p','Record fingerprint: '+e.record_sha256,'meta');
add(content,'p','Licence status: '+e.licence_status,'meta');
details.dataset.loaded='true';
}catch(error){content.textContent='Source evidence unavailable. Close and reopen to retry.';}finally{delete details.dataset.loading;}
});
}
async function runSearch(){
const q=document.getElementById('query').value.trim();
const language=document.getElementById('language').value;
const collection=document.getElementById('collection').value;
if(!q)return;
if(newLanguages.includes(language)){await runTranslationSearch(q,language);return;}
results.textContent='Searching source records...';
results.scrollIntoView({behavior:'smooth',block:'start'});
try{
const params=new URLSearchParams({q,language,collection,limit:20});
const mode=document.getElementById('searchMode').value;
const endpoint=mode==='hybrid'?'/api/hybrid-search?':'/api/search?';
if(mode==='hybrid')results.textContent='AI-assisted ranking in progress...';
const response=await fetch(endpoint+params.toString());
if(!response.ok)throw new Error('Search failed');
const data=await response.json();
results.replaceChildren();
if(mode==='hybrid'){add(results,'p','AI-assisted ranking of keyword candidates. Not an AI-generated religious answer.','meta');add(results,'p','Retrieval status: '+(data.status||'UNKNOWN'),'meta');if(data.errors&&data.errors.length)add(results,'p','Some semantic comparisons failed. Results may be incomplete.','meta');}
add(results,'h2',data.results.length+' search results');
if(!data.results.length)add(results,'p','No matching indexed records. This does not establish that a narration does not exist.');
for(const r of data.results){
const card=add(results,'article','','result');
add(card,'h3',(collectionNames[r.collection]||r.collection)+' | Hadith '+(r.hadith_number??'Unknown'));
add(card,'span','Independent review pending','review-label');
const text=add(card,'p',r.original_text||'Source text unavailable','hadith-text');text.dir='auto';
if(r.language==='ara'){text.lang='ar';text.dir='rtl';}
const heading=document.createElement('h4');heading.textContent=r.language==='ara'?'Arabic source text':(languageNames[r.language]||r.language)+' translation';text.before(heading);
add(card,'p','UNVERIFIED - LOCAL RESEARCH ONLY','meta');
loadEvidence(card,r);
loadArabicPair(card,r);
loadEnglishPair(card,r);
}
}catch(error){console.error(error);results.textContent='Search unavailable: '+error.message;}
}

async function loadArabicPair(card,r){
if(r.language==='ara')return;
const section=document.createElement('section');section.className='arabic-pair';
const anchor=card.querySelector('.hadith-text');card.insertBefore(section,anchor.previousElementSibling);
add(section,'h4','Arabic source text');
const content=add(section,'p','Loading Arabic counterpart...');
try{
const response=await fetch('/api/arabic-pair/'+encodeURIComponent(r.id));
if(!response.ok)throw new Error('Pair unavailable');
const data=await response.json();
if(data.status!=='SOURCE_METADATA_MATCH'||!data.arabic){content.textContent='No unambiguous Arabic counterpart available.';return;}
content.textContent=data.arabic.original_text;content.dir='rtl';content.lang='ar';content.className='arabic-text';
add(section,'p','Source metadata association - independent verification pending.','meta');
add(section,'p','Arabic source: '+data.arabic.relative_path,'meta');
}catch(error){content.textContent='Arabic counterpart unavailable.';}
}

const newLanguages=['hin','fas','deu','ita','spa','msa','swa'];
async function runTranslationSearch(q,language){
results.textContent='Searching available translations...';
results.scrollIntoView({behavior:'smooth'});
try{
const params=new URLSearchParams({q,language,limit:20});
const response=await fetch('/api/translation-search?'+params.toString());
if(!response.ok)throw new Error('Translation search failed');
const data=await response.json();
results.replaceChildren();
add(results,'h2',data.results.length+' translation results');
add(results,'p','HadeethEnc - selected narrations, partial coverage. Independent verification pending.','meta');
if(!data.results.length)add(results,'p','No matching translations in this dataset. This does not mean the narration does not exist.');
for(const r of data.results){
const card=add(results,'article','','result');
add(card,'h3',r.title);
add(card,'span','HadeethEnc | Partial coverage','review-label');
const section=add(card,'section','','arabic-pair');
add(section,'h4','Arabic source text');
const ar=add(section,'p',r.hadeeth_ar,'arabic-text');ar.dir='rtl';ar.lang='ar';
renderEnglish(card,r.english_text,r.english_text ? 'HadeethEnc - matching Arabic version' : '');
add(card,'h4',(languageNames[language]||language)+' translation');
const tr=add(card,'p',r.hadeeth,'hadith-text');tr.dir='auto';
const details=add(card,'details','','evidence');
add(details,'summary','Source explanation, grading and attribution');
const ex=add(details,'p',r.explanation);ex.dir='auto';
add(details,'h4','Additional source information');
let hints;try{hints=JSON.parse(r.hints);}catch(e){hints=r.hints;}
if(Array.isArray(hints)){for(const hint of hints){add(details,'p',hint).dir='auto';}}else if(hints){add(details,'p',hints).dir='auto';}
add(details,'p','Source grading: '+r.grade);
add(details,'p','Attribution: '+r.attribution);
add(details,'p','Arabic version: '+r.ar_version,'meta');
add(details,'p','Provider record ID: '+r.id,'meta');
const link=add(details,'a','Original HadeethEnc record');link.href=r.source_url;link.target='_blank';link.rel='noopener noreferrer';
add(card,'p','UNVERIFIED - LOCAL RESEARCH ONLY','meta');
}
}catch(error){results.textContent='Translation search unavailable: '+error.message;}
}

function syncLanguageControls(){
const partial=newLanguages.includes(document.getElementById('language').value);
const collection=document.getElementById('collection');
const mode=document.getElementById('searchMode');
if(partial){collection.value='all';mode.value='keyword';}
collection.disabled=partial;mode.disabled=partial;
document.querySelectorAll('[data-book]').forEach(b=>b.disabled=partial);
}
document.getElementById('language').addEventListener('change',syncLanguageControls);
syncLanguageControls();

function renderEnglish(parent,value,source){
const section=add(parent,'section','','english-pair');
add(section,'h4','English translation');
add(section,'p',value||'Compatible English translation unavailable.','hadith-text');
if(source)add(section,'p',source+' - independent verification pending.','meta');
return section;
}
async function loadEnglishPair(card,r){
if(r.language==='eng')return;
const section=renderEnglish(card,'Loading English translation...','');
const original=card.querySelector('.hadith-text');
if(r.language==='ara'){original.after(section);}else{card.insertBefore(section,original.previousElementSibling);}
try{
const response=await fetch('/api/english-pair/'+encodeURIComponent(r.id));
if(!response.ok)throw new Error('Unavailable');
const data=await response.json();
section.replaceChildren();
add(section,'h4','English translation');
add(section,'p',data.english ? data.english.original_text : 'Compatible English translation unavailable.','hadith-text');
if(data.english){add(section,'p','Source metadata association - independent verification pending.','meta');add(section,'p','English source: '+data.english.relative_path,'meta');}
}catch(error){section.querySelector('.hadith-text').textContent='English translation unavailable.';}
}
