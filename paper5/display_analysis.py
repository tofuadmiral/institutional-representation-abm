"""Replay the prospectively specified Gemini/Sol numerical display comparison."""
import numpy as np
from analyze import read,letter
from study import MODELS,values
from swarm_analysis import mean_ci

def report():
    rows=read('display');data={};lines=['# Displaying the handover consequences','',
        'Sixty-four fresh worlds cross the model and display conditions. For a given model and world, the totals display adds one verified two-shift return per option. The original table remains visible. Accuracy is the number of team-optimal decisions divided by valid answers.','',
        '| Model | Optimal retention, original table | Optimal retention, totals added | Optimal handover, original table | Optimal handover, totals added | Valid / assigned |','|---|---:|---:|---:|---:|---:|']
    for r in rows:
        t=r['task'];g=t['game'];ans=letter(r);v=values(g);best=max(v,key=v.get)
        data[t['world'],t['model'],t['role']]=(best,None if ans is None else int(g['order']['AB'.index(ans)]==best))
    assert len(data)==512
    for m in MODELS:
        counts=[]
        for sign in ['local','portable']:
            for style in ['table','totals']:
                xs=[y for (w,model,s),(b,y) in data.items() if m==model and b==sign and style==s and y is not None]
                counts.append(f'{sum(xs)}/{len(xs)}')
        valid=sum(y is not None for (w,model,s),(b,y) in data.items() if m==model)
        lines.append('| '+' | '.join([m,*counts,f'{valid}/128'])+' |')
    gem=MODELS[2]; sol=MODELS[0];worlds=[w for w in range(64) if data[w,gem,'table'][0]=='local']
    xs=[];lo=[];hi=[]
    for w in worlds:
        v=[data[w,m,s][1] for m,s in [(gem,'totals'),(gem,'table'),(sol,'totals'),(sol,'table')]]
        sg=[1,-1,-1,1]
        if all(x is not None for x in v): xs.append(sum(a*b for a,b in zip(v,sg)))
        lo.append(sum(a*b if a is not None else min(b,0) for a,b in zip(v,sg)))
        hi.append(sum(a*b if a is not None else max(b,0) for a,b in zip(v,sg)))
    lines+=['',f'The prespecified contrast is Gemini’s display gain in beneficial retention minus Sol’s gain. On {len(xs)}/32 fully observed paired worlds the mean interaction is {mean_ci(xs) if xs else "undefined"} on the probability scale, with a marginal world-bootstrap interval. Across all 32 assigned worlds the exactly identified missingness bounds are [{np.mean(lo):+.3f}, {np.mean(hi):+.3f}]. A positive difference indicates a larger improvement on Gemini. Interpretation is conditional on these models, response settings and constructed problems.']
    return '\n'.join(lines)+'\n'
if __name__=='__main__': print(report(),end='')
