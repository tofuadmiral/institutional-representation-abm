"""Fresh cohorts; selects the DeepSeek configuration only by technical delivery."""
import argparse
import json
import random
from collect import connect, execute
from provider_check import options
from study import MODELS, SYS, game, prompt, values
from swarm import initials, revisions

def selected_effort():
    with connect() as c: rows=c.execute("SELECT uid,state FROM calls WHERE stage='site-check'").fetchall()
    if len(rows)!=16: raise RuntimeError('provider qualification incomplete')
    for e in ('low','none'):
        states=[s for uid,s in rows if uid.split('/')[1]==e]
        if states.count('valid')>=7: return e
        if states.count('valid')+states.count('reserved')>=7:
            raise RuntimeError('provider qualification incomplete')
    raise RuntimeError('DeepInfra route did not qualify')
def configure(tasks,effort):
    for t in tasks:
        if t['model'].startswith('deepseek/'):
            t.update(options(t,effort))
    return tasks
def display():
    tasks=[]
    for i in range(64):
        g=game(1000+i,'confirm');v=values(g)
        for m in MODELS:
            for style in ('table','totals'):
                user=prompt(g,'self')
                if style=='totals':
                    a,b=(v[x] for x in g['order'])
                    user=user.replace('Commit one North format',f'Verified two-shift totals across all four desks after the scheduler acts: A = {a}, B = {b}.\nCommit one North format')
                tasks.append(dict(uid=f'display/{i}/{style}/{m}',stage='display',world=i,model=m,role=style,game=g,system=SYS,user=user))
    random.Random(8113).shuffle(tasks);return tasks
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['display','mixed-roster','mixed-revision'])
    q=p.parse_args()
    e=selected_effort()
    if q.stage=='display': tasks=display();cap=5.3
    elif q.stage=='mixed-roster': tasks=initials(32,start=100,stage='mixed-roster');cap=2.0
    else: tasks=revisions(32,start=100,stage='mixed-revision',roster='mixed-roster');cap=10.0
    execute(q.stage,configure(tasks,e),10,3072,cap)
