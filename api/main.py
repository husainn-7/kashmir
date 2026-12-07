from pathlib import Path
from fastapi import FastAPI, Request, Query
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from retrieval.keyword_search import search

ROOT=Path(__file__).resolve().parents[1]
app=FastAPI(title='KASHMIR - Global Islamic Knowledge Hub',version='0.1.0')
app.mount('/static',StaticFiles(directory=ROOT / 'frontend/static'),name='static')
templates=Jinja2Templates(directory=ROOT / 'frontend/templates')

@app.get('/')
def home(request: Request):
    return templates.TemplateResponse(request=request,name='index.html')

@app.get('/api/health')
def health():
    return dict(project='KASHMIR',status='operational',mode='LOCAL_RESEARCH_ONLY',public_release='BLOCKED')

@app.get('/api/search')
def search_hadith(q: str=Query(min_length=1,max_length=500),language: str='eng',collection: str='all',limit: int=Query(default=10,ge=1,le=50)):
    results=search(q,language=language,collection=None if collection=='all' else collection,limit=limit)
    return dict(query=q,results=results,verification_status='UNVERIFIED',usage='LOCAL_RESEARCH_ONLY')


from retrieval.evidence import get_evidence
from fastapi import HTTPException

@app.get('/api/evidence/{record_id}')
def evidence(record_id: int):
    try:
        result=get_evidence(record_id)
    except (KeyError,ValueError,LookupError):
        raise HTTPException(status_code=404,detail='Record not found')
    if result is None:
        raise HTTPException(status_code=404,detail='Record not found')
    return result


from retrieval.hybrid_search import hybrid_search

@app.get('/api/hybrid-search')
def search_hybrid(q: str=Query(min_length=1,max_length=500),language: str='eng',collection: str='all'):
    return hybrid_search(q,language=language,collection=None if collection=='all' else collection,candidate_limit=5,limit=3)


from retrieval.arabic_pairing import find_arabic_pair

@app.get('/api/arabic-pair/{record_id}')
def arabic_pair(record_id: int):
    return find_arabic_pair(record_id)


from retrieval.hadeethenc_search import search_translations, LANGUAGES

@app.get('/api/translation-search')
def translation_search(q: str=Query(min_length=1,max_length=500),language: str='msa',limit: int=Query(default=20,ge=1,le=50)):
    if language not in LANGUAGES:
        raise HTTPException(status_code=400,detail='Unsupported language')
    return dict(query=q,results=search_translations(q,language,limit),source='HadeethEnc',coverage='PARTIAL_SELECTED_NARRATIONS',verification_status='UNVERIFIED',usage='LOCAL_RESEARCH_ONLY')


from retrieval.english_pairing import find_english_pair

@app.get('/api/english-pair/{record_id}')
def english_pair(record_id: int):
    return find_english_pair(record_id)


from fastapi.responses import JSONResponse
from safeguards.release_guard import require_local_access, ReleaseBlockedError

@app.middleware('http')
async def enforce_local_research(request: Request,call_next):
    try:
        require_local_access(request.client.host if request.client else None,request.headers.get('host',''))
    except ReleaseBlockedError as e:
        return JSONResponse(status_code=403,content=dict(detail=str(e),public_release='BLOCKED'))
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Cache-Control']='no-store'
    return response
