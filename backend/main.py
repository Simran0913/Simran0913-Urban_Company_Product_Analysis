import csv, io, json, os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, Response
from pydantic import BaseModel, Field, ConfigDict, StrictInt
from engine import Engine, BASE, classify, gemini_extract, sanitize
from pm import enrich
app=FastAPI(title='Discovery Engine API',version='1.0.0')
origins=[x.strip() for x in os.environ.get('CORS_ORIGINS','http://localhost:5500,http://127.0.0.1:5500').split(',') if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=['GET','POST'],allow_headers=['Content-Type'],allow_credentials=False)
engine=Engine(os.environ.get('DATA_PATH',str(BASE/'data'/'processed.json')))
class Question(BaseModel):
    model_config=ConfigDict(str_strip_whitespace=True)
    question:str=Field(min_length=2,max_length=1000)
class Review(BaseModel):
    model_config=ConfigDict(str_strip_whitespace=True)
    text:str=Field(min_length=5,max_length=5000)
    rating:StrictInt|None=Field(default=None,ge=1,le=5)
@app.get('/')
@app.get('/health')
def health():return {'status':'ok','reviews':len(engine.rows),'demo':engine.data['demo']}
@app.get('/api/stats')
def stats():return engine.stats()
def select_reviews(q:str='',source:str='',cluster:str='',severity:int|None=Query(None,ge=1,le=3),
                   hypothesis:str='',repeat_90:str='',household:str='',signal:str='',barrier:bool=False):
    query=q.strip().casefold()
    def matches(r):
        if severity and r['severity']!=severity:return False
        if source and r['source']!=source:return False
        if cluster and r['cluster']!=cluster:return False
        if signal and signal not in engine.business.by_id[r['id']]:return False
        if repeat_90 and r.get('repeat_90')!=repeat_90:return False
        if household and r.get('household')!=household:return False
        matches=r.get('barrier_hypotheses' if barrier else 'hypotheses',[])
        if barrier and not matches:return False
        if hypothesis and hypothesis not in matches:return False
        return not query or query in ' '.join([r['id'],r['text'],r['intent'],r['cluster']]).casefold()
    return [r for r in engine.rows if matches(r)]

@app.get('/api/reviews')
def reviews(found=Depends(select_reviews),page:int=Query(1,ge=1),size:int=Query(20,ge=1,le=100)):
    return {'total':len(found),'page':page,'size':size,'items':found[(page-1)*size:page*size]}
@app.get('/api/reviews/{review_id}')
def review(review_id:str):
    if review_id not in engine.by_id:raise HTTPException(404,'Review not found')
    return engine.by_id[review_id]
@app.post('/api/ask')
def ask(body:Question):return engine.answer(body.question)
@app.post('/api/chat')
def chat(body:Question):
    ans=engine.answer(body.question)
    def stream():
        for chunk in ans['text'].splitlines(keepends=True):yield 'data: '+json.dumps({'type':'text','text':chunk},ensure_ascii=False)+'\n\n'
        yield 'data: '+json.dumps({'type':'evidence','items':ans['evidence']},ensure_ascii=False)+'\n\n'
        yield 'data: {"type":"done"}\n\n'
    return StreamingResponse(stream(),media_type='text/event-stream',headers={'Cache-Control':'no-cache','X-Accel-Buffering':'no'})
@app.post('/api/analyze')
def analyze(body:Review):
    text=sanitize(body.text);a=classify(text,body.rating)
    from business import signals,NOTES
    meta=enrich(text)
    return {**a,**meta,'barrier_hypotheses':meta['hypotheses'] if body.rating is not None and body.rating<=2 else [],'business_signals':[NOTES[k][0] for k in signals(text)]}
@app.get('/api/audit')
def audit():return {'metrics':engine.data['audit'],'judgments':engine.data['judgments']}
def csv_response(rows,fields,filename):
    out=io.StringIO();writer=csv.DictWriter(out,fieldnames=fields,extrasaction='ignore');writer.writeheader()
    for r in rows:
        safe={k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in r.items()};writer.writerow(safe)
    return Response('\ufeff'+out.getvalue(),media_type='text/csv',headers={'Content-Disposition':f'attachment; filename="{filename}"'})
@app.get('/api/export/reviews.csv')
def export(found=Depends(select_reviews)):return csv_response(found,['id','source','date','rating','text','intent','cluster','severity','resolved','categories','workarounds','quote','method','hypotheses','barrier_hypotheses','journey','household','city','acquisition','repeat_90','evidence_direction','source_url','correction'],'reviews.csv')
@app.get('/api/export/audit.csv')
def export_audit():return csv_response(engine.data['judgments'],['id','expected','predicted','human_cluster','ai_cluster','correction'],'audit.csv')

@app.get('/api/datasets')
def datasets():
    return {'total':engine.stats()['raw'],'uc_raw':engine.stats()['raw'],'uc_analyzed':len(engine.rows)}

# Distinct raw review rows remain available even when excluded from the qualitative index.
import sqlite3
from contextlib import closing
RAW_FIELDS=['id','source','date','rating','text','status','analysis_id','source_url','app_version','helpful_count']
def raw_query(q='',rating=None,source='',status=''):
    clauses=[];values=[]
    if q:clauses.append('instr(lower(text || " " || id), lower(?)) > 0');values.append(q)
    if rating is not None:clauses.append('rating=?');values.append(rating)
    if source:clauses.append('source=?');values.append(source)
    if status:clauses.append('status=?');values.append(status)
    return (' WHERE '+' AND '.join(clauses) if clauses else ''),values
def raw_connection():
    con=sqlite3.connect((BASE/'data/uc_raw.sqlite').as_uri()+'?mode=ro',uri=True);con.row_factory=sqlite3.Row;return con
@app.get('/api/uc-raw')
def uc_raw(q:str='',rating:int|None=Query(None,ge=1,le=5),source:str='',status:str='',page:int=Query(1,ge=1),size:int=Query(20,ge=1,le=100)):
    where,values=raw_query(q,rating,source,status)
    with closing(raw_connection()) as c:
        total=c.execute('SELECT count(*) FROM reviews'+where,values).fetchone()[0]
        items=[dict(r) for r in c.execute('SELECT * FROM reviews'+where+' ORDER BY rowid LIMIT ? OFFSET ?',values+[size,(page-1)*size])]
    return {'total':total,'items':items}
@app.get('/api/export/uc-raw.csv')
def uc_raw_export(q:str='',rating:int|None=Query(None,ge=1,le=5),source:str='',status:str=''):
    where,values=raw_query(q,rating,source,status)
    def stream():
        out=io.StringIO();writer=csv.DictWriter(out,fieldnames=RAW_FIELDS);writer.writeheader();yield '\ufeff'+out.getvalue();out.seek(0);out.truncate(0)
        with closing(raw_connection()) as c:
            for r in c.execute('SELECT * FROM reviews'+where+' ORDER BY rowid',values):
                writer.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in dict(r).items()});yield out.getvalue();out.seek(0);out.truncate(0)
    return StreamingResponse(stream(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="uc_raw_reviews.csv"'})

@app.get("/api/business-summary")
def business_summary():return engine.business.report
