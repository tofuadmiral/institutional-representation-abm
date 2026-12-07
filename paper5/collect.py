"""Resumable OpenRouter runner; journal every admission before dispatch, never repeat unknown calls."""
import argparse
import concurrent.futures
import gzip
import json
import os
import re
import sqlite3
import time
import threading
import urllib.error
import urllib.request
from decimal import Decimal, ROUND_CEILING
from study import ROOT, digest, manifest

E=ROOT/'evidence'
DB=E/'calls.sqlite'
CAP=25_000_000
def connect():
    con=sqlite3.connect(DB,timeout=45,isolation_level=None)
    con.execute("PRAGMA synchronous=FULL")
    return con
def setup():
    archives=list(E.glob('*.jsonl.gz'))
    if not DB.exists() and archives:
        raise RuntimeError('Published study evidence exists but the cumulative budget journal is absent. Restore the original journal before paid collection.')
    with connect() as con:
        con.execute("CREATE TABLE IF NOT EXISTS calls (uid TEXT PRIMARY KEY, stage TEXT, model TEXT, payload TEXT, reserved INTEGER, accounted INTEGER, state TEXT, response TEXT, created REAL)")
        for path in archives:
            stage=path.name.removesuffix('.jsonl.gz')
            journal=dict(con.execute('SELECT uid,accounted FROM calls WHERE stage=?',(stage,)))
            if not journal:
                raise RuntimeError(f'Missing cumulative budget records for archived stage {stage}')
            with gzip.open(path,'rt') as src:
                expected={item['task']['uid']:item['accounted_microusd'] for item in map(json.loads,src)}
            if journal!=expected:
                raise RuntimeError(f'Budget records disagree with archived stage {stage}')
def micros(x):
    return int((Decimal(str(x))*1000000).to_integral_value(rounding=ROUND_CEILING))
def run(t,prices,maxout,stagecap):
    m=t['model']
    maxout=t.get('token_limit',maxout)
    pr=prices[m]
    pr=t.get('price_override',pr)
    p,c=Decimal(pr['prompt']),Decimal(pr['completion'])
    payload={"model":m,"messages":[{"role":"system","content":t['system']},{"role":"user","content":t['user']}],
             "max_tokens":maxout,"provider":{"max_price":{"prompt":float(p*1000000),"completion":float(c*1000000)},
                                             "allow_fallbacks":False},
             "reasoning":{"effort":"low","exclude":True},"stream":False}
    if t['stage']!='pilot':
        payload['provider']['max_price']['request']=0
        payload['response_format']={'type':'json_schema','json_schema':{'name':'commit_format','strict':True,'schema':{
            'type':'object','properties':{'option':{'type':'string','enum':['A','B']}},
            'required':['option'],'additionalProperties':False}}}
        if m.startswith('deepseek/') and t['stage']=='format-pilot': payload['reasoning']={'effort':'none','exclude':True}
    if t.get('provider_only'): payload['provider']['only']=[t['provider_only']]
    if 'effort' in t: payload['reasoning']['effort']=t['effort']
    # Large byte-based prompt envelope includes protocol overhead; no tools, cache writers, or web use.
    bound=micros(p*(sum(len(s['content'].encode()) for s in payload['messages'])+1024)+c*maxout+Decimal("0.0005"))
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        if conn.execute("SELECT 1 FROM calls WHERE uid=?",(t['uid'],)).fetchone():
            conn.execute("ROLLBACK"); return
        total,stage=conn.execute("SELECT COALESCE(sum(accounted),0),COALESCE(sum(CASE WHEN stage=? THEN accounted ELSE 0 END),0) FROM calls",(t['stage'],)).fetchone()
        if total+bound>CAP or stage+bound>micros(stagecap):
            conn.execute("ROLLBACK"); return
        conn.execute("INSERT INTO calls VALUES (?,?,?,?,?,?,?,?,?)",(t['uid'],t['stage'],m,json.dumps(payload),bound,bound,'reserved',None,time.time()))
        conn.execute("COMMIT")
    url='https://openrouter.ai/api/v1/chat/completions'
    req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+os.environ['OPENROUTER_API_KEY'],"Content-Type":"application/json"})
    rec={}
    paid=bound
    try:
        with urllib.request.urlopen(req,timeout=t.get('timeout',110)) as resp: obj=json.load(resp)
        use=obj.get('usage',{})
        reply=obj.get('choices',[{}])[0]
        rec={k:obj.get(k) for k in ['id','model','provider','error']}
        rec.update(usage=use,finish=reply.get('finish_reason'),content=reply.get('message',{}).get('content'))
        if use.get('cost') is not None and float(use['cost'])>=0:
            paid=micros(use['cost'])
        state='valid' if re.fullmatch(r'\s*[AB]\s*[.]?\s*',rec['content'] or '') else 'missing'
        if t['stage']!='pilot':
            try:
                choice=json.loads(rec['content'])
                state='valid' if choice in ({'option':'A'},{'option':'B'}) else 'missing'
            except (ValueError,TypeError): state='missing'
        if t['stage'] not in ('pilot','format-pilot') and state=='missing':
            if (rec.get('content') or '').strip() in ('A','B'): state='valid'
        if t['stage'] not in ('pilot','format-pilot') and (rec.get('model')!=m or not rec.get('id')):
            state='unverified_route'
    except urllib.error.HTTPError as ex:
        rec={"http":ex.code,"reason":ex.read(1100).decode(errors='replace')}
        state='http_error'
    except Exception as ex:
        rec={"error":type(ex).__name__};state='unknown'
    with connect() as conn:
        conn.execute("UPDATE calls SET accounted=?,state=?,response=? WHERE uid=?",(paid,state,json.dumps(rec),t['uid']))
    if paid>bound: raise RuntimeError('provider receipt exceeded conservative admission bound')
def freeze(path, data):
    b=json.dumps(data,sort_keys=True,indent=1)
    if path.exists():
        if path.read_text()!=b: raise ValueError('frozen manifest mismatch')
    else:
        with path.open('x') as f: f.write(b)
def execute(stage,tasks,workers,maxout,stagecap):
    setup()
    prices={m['id']:m['pricing'] for m in json.loads((E/'catalog.json').read_text())}
    freeze(E/(stage+'.json'),dict(tasks=tasks,maxout=maxout,stagecap=stagecap,
                                 prices={t['model']:prices[t['model']] for t in tasks},digest=digest(tasks)))
    limits={m:threading.BoundedSemaphore(2 if m.startswith('deepseek/') else 5) for m in {t['model'] for t in tasks}}
    def dispatch(t):
        with limits[t['model']]:
            if stage in {'display','mixed-roster','mixed-revision','matched','reasoning','composition','private-modes','fixed-risk'} or stage.startswith('forecast-'):
                with connect() as db:
                    recent=db.execute("SELECT state FROM calls WHERE stage=? AND model=? AND state!='reserved' AND created>? ORDER BY created DESC LIMIT 3",
                                      (stage,t['model'],time.time()-300)).fetchall()
                if recent==[('http_error',)]*3: return
            run(t,prices,maxout,stagecap)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(dispatch,tasks))
    with connect() as conn:
        print(conn.execute('SELECT stage,state,count(*),round(sum(accounted)*1e-6,5) FROM calls GROUP BY stage,state').fetchall(),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('stage', choices=['pilot','discovery','confirm']);a.add_argument('worlds',type=int)
    a.add_argument('--workers',type=int,default=6);a.add_argument('--tokens',type=int,default=384)
    a.add_argument('--stagecap',type=float,required=True)
    q=a.parse_args()
    execute(q.stage,manifest(q.stage,q.worlds),q.workers,q.tokens,q.stagecap)
