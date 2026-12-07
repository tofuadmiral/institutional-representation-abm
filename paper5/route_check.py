"""Check delivery of final actions without using accuracy to select a route."""
from collect import execute
from swarm import initials

def jobs():
    tasks=[]
    # Separate worlds, never used for the primary study.
    for t in initials(48):
        if t['world'] not in range(40,48) or not t['model'].startswith('deepseek/'): continue
        for effort,limit in [('none',768),('low',8192)]:
            new=dict(t,stage='format-check',uid=t['uid'].replace('roster/',f'format-check/{effort}/'),
                     effort=effort,token_limit=limit,timeout=360)
            tasks.append(new)
    return tasks
NATIVE_PRICE={"prompt":"0.00000132","completion":"0.00000396"}
def native_jobs():
    tasks=[]
    for t in initials(56):
        if t['world'] not in range(48,56) or not t['model'].startswith('deepseek/'): continue
        for effort,limit in [('none',768),('low',8192)]:
            tasks.append(dict(t,stage='native-check',uid=t['uid'].replace('roster/',f'native-check/{effort}/'),
                              provider_only='deepseek',price_override=NATIVE_PRICE,effort=effort,token_limit=limit,timeout=360))
    return tasks
if __name__=='__main__':
    import sys
    if '--native' in sys.argv: execute('native-check',native_jobs(),3,8192,0.7)
    else: execute('format-check',jobs(),8,8192,0.6)
