const collectionNames={bukhari:'Sahih al-Bukhari',muslim:'Sahih Muslim',abudawud:'Sunan Abu Dawud',tirmidhi:'Jami at-Tirmidhi',nasai:'Sunan an-Nasai',ibnmajah:'Sunan Ibn Majah'};
const form=document.getElementById('searchForm');
const reminder=document.getElementById('reminder');
const results=document.getElementById('results');
form.addEventListener('submit',e=>{e.preventDefault();reminder.showModal();});
document.getElementById('cancelSearch').onclick=()=>reminder.close();
document.getElementById('continueSearch').onclick=()=>{reminder.close();runSearch();};
document.querySelectorAll('[data-book]').forEach(b=>b.onclick=()=>{document.getElementById('collection').value=b.dataset.book;document.getElementById('query').focus();});
function add(parent,tag,value,cls){const el=document.createElement(tag);el.textContent=value;if(cls)el.className=cls;parent.appendChild(el);return el;}
async function runSearch(){
const q=document.getElementById('query').value.trim();
const language=document.getElementById('language').value;
const collection=document.getElementById('collection').value;
if(!q)return;
results.textContent='Searching source records...';
try{
const params=new URLSearchParams({q,language,collection,limit:20});
const response=await fetch('/api/search?'+params.toString());
if(!response.ok)throw new Error('Search request failed');
const data=await response.json();
results.replaceChildren();
const rows=data.results;
if(!Array.isArray(rows))throw new Error('Unexpected search response');
add(results,'h2',rows.length+' search results');
if(!rows.length)add(results,'p','No matching indexed records. This does not establish that a narration does not exist.');
for(const r of rows){
const card=add(results,'article','','result');
add(card,'h3',(collectionNames[r.collection]||r.collection||'Collection')+' | Record '+(r.hadith_number||r.id||'Unknown'));
const text=add(card,'p',r.original_text||'Source text unavailable');text.dir='auto';
add(card,'p','Source: '+(r.relative_path||'Unavailable'),'meta');
add(card,'p','Revision: '+(r.revision||'Unavailable'),'meta');
add(card,'p','Verification: UNVERIFIED - LOCAL RESEARCH ONLY','meta');
}
}catch(error){results.textContent='Search unavailable. Please inspect the local server terminal.';}
}
