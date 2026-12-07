"""Rebuild the mathematical and fixed-peer diagnostic figure from public evidence."""
from collections import Counter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from analyze import read,sel
from study import MODELS,ROOT,values

def build():
    rr=read('discovery')
    fig,(a,b)=plt.subplots(1,2,figsize=(10,4.1),gridspec_kw={'width_ratios':[1,1.25]})
    ratios=np.geomspace(.05,80,300)
    a.plot(ratios,ratios/(ratios+2),color='#176364',lw=2.2)
    a.scatter([1],[1/3],s=42,color='#176364')
    a.annotate('equal gain and loss\none third flagged',(1,1/3),(.10,.56),fontsize=9,arrowprops={'arrowstyle':'-','color':'#526264'})
    a.set(xscale='log',ylim=(0,1.05),xlabel='Gain from specializing / loss if displaced',ylabel='Fraction of retained decisions flagged')
    a.set_title('A   Team-optimal private decisions',loc='left',fontsize=11)
    colors=['#286a91','#bb631c']
    names=['GPT-5.6 Sol','Claude Opus 5.5','Gemini 4 Argon','DeepSeek V4 Pro']
    for j,m in enumerate(MODELS):
        for k,opt in enumerate(('local','portable')):
            group=[r for r in rr if r['task']['model']==m and max(values(r['task']['game']),key=values(r['task']['game']).get)==opt]
            count=sum(sel(r)=='local' for r in group);missing=sum(sel(r) is None for r in group)
            low=count/len(group);high=(count+missing)/len(group)
            y=3-j+(0.14 if k==0 else -0.14)
            b.plot([low,high],[y,y],lw=3,color=colors[k],alpha=.6,solid_capstyle='round')
            b.plot([low],[y],marker='o',color=colors[k],markersize=6,label=(['Retention helps','Retention hurts'][k] if j==0 else None))
            if missing:b.plot([high],[y],marker='|',color=colors[k],markersize=9)
    b.set(yticks=range(4),yticklabels=names[::-1],xlabel='Fraction choosing the incumbent-retaining format',xlim=(-.04,1.04),ylim=(-.6,3.6))
    b.set_title('B   Fixed-peer decisions by model',loc='left',fontsize=11)
    b.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,1.01),ncol=2,fontsize=8)
    for ax in (a,b):
        ax.spines[['right','top']].set_visible(False);ax.grid(axis='y',alpha=.16)
    fig.subplots_adjust(wspace=.48,bottom=.2,top=.80,left=.085,right=.98)
    for ext in ('png','pdf'):fig.savefig(ROOT/f'handover-diagnostic.{ext}',dpi=200,bbox_inches='tight')
if __name__=='__main__':build()
