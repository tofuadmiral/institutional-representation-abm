"""Qualification on the privacy-compatible FP8 DeepInfra provider via OpenRouter."""
from collect import execute
from swarm import initials

PRICE={'prompt':'0.0000013','completion':'0.0000026'}
def options(t, effort):
    return dict(t,price_override=PRICE,provider_only='deepinfra/fp8',token_limit=8192 if effort=='low' else 768,timeout=360,effort=effort)
def cohort(trial):
    jobs=[]
    for t in initials(1 if trial else 8,start=56 if trial else 57):
        if not t['model'].startswith('deepseek/'): continue
        for e in (['none'] if trial else ['none','low']):
            stage='site-smoke' if trial else 'site-check'
            jobs.append(options(dict(t,stage=stage,uid=f"{stage}/{e}/{t['world']}/{t['desk']}/{t['model']}"),e))
    return jobs
if __name__=='__main__':
    import sys
    from collect import connect
    trial='--smoke' in sys.argv
    if not trial:
        with connect() as c:
            if c.execute("SELECT count(*) FROM calls WHERE stage='site-smoke' AND state='valid'").fetchone()[0]!=1:
                raise RuntimeError('provider smoke did not deliver a valid final action')
    jobs=cohort(trial)
    execute(jobs[0]['stage'],jobs,3,8192,0.6)
