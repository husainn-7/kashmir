const collectionNames={bukhari:'Sahih al-Bukhari',muslim:'Sahih Muslim',abudawud:'Sunan Abu Dawud',tirmidhi:'Jami at-Tirmidhi',nasai:'Sunan an-Nasai',ibnmajah:'Sunan Ibn Majah'};
const form=document.getElementById('searchForm');
const reminder=document.getElementById('reminder');
const results=document.getElementById('results');
form.addEventListener('submit',e=>{e.preventDefault();reminder.showModal();});
document.getElementById('cancelSearch').onclick=()=>reminder.close();
document.getElementById('continueSearch').onclick=()=>{reminder.close();runSearch();};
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
add(card,'p','UNVERIFIED - LOCAL RESEARCH ONLY','meta');
loadEvidence(card,r);
loadArabicPair(card,r);
}
}catch(error){console.error(error);results.textContent='Search unavailable: '+error.message;}
}

async function loadArabicPair(card,r){
if(r.language==='ara')return;
const section=document.createElement('section');section.className='arabic-pair';
card.insertBefore(section,card.querySelector('.hadith-text'));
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
