"""Export replayable benchmark evidence, excluding credentials and private receipt IDs."""
import gzip
import json
import os
import tempfile
from pathlib import Path
from collect import E, connect

def archive(stage, *, final_partial=False):
    meta=json.loads((E/f'{stage}.json').read_text())
    tasks={t['uid']:t for t in meta['tasks']}
    with connect() as db:
        rows=db.execute('SELECT uid,state,payload,reserved,accounted,response FROM calls WHERE stage=? ORDER BY uid',(stage,)).fetchall()
    incomplete = len(rows) != len(tasks) and not (final_partial and 0 < len(rows) < len(tasks))
    if incomplete or any(row[1]=='reserved' for row in rows):
        raise ValueError(f'incomplete {stage}: {len(rows)}/{len(tasks)}')
    out=[]
    for uid,state,body,bound,paid,response in rows:
        rec=json.loads(response or '{}')
        out.append(dict(task=tasks[uid],request=json.loads(body),state=state,
                        model=rec.get('model'),provider=rec.get('provider'),finish=rec.get('finish'),answer=rec.get('content'),
                        usage={k:rec.get('usage',{}).get(k) for k in ('prompt_tokens','completion_tokens','total_tokens','cost')},
                        http=rec.get('http'),bound_microusd=bound,accounted_microusd=paid))
    dst=E/(stage+'.jsonl.gz')
    data=gzip.compress(('\n'.join(json.dumps(x,sort_keys=True) for x in out)+'\n').encode(),mtime=0)
    with tempfile.NamedTemporaryFile(dir=E, prefix='.pending-archive-', delete=False) as temp:
        temporary=Path(temp.name)
        try:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
            try:
                os.link(temporary,dst)
            except FileExistsError:
                if dst.read_bytes()!=data:
                    raise ValueError('refusing to replace different archive')
        finally:
            temporary.unlink(missing_ok=True)
    return out
if __name__=='__main__':
    import sys
    for stage in sys.argv[1:]:
        out=archive(stage)
        print(stage,len(out),sum(r['state']=='valid' for r in out),sum(r['accounted_microusd'] for r in out)/1e6)
