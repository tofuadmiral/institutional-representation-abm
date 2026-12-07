from collect import execute
from study import manifest, PILOT_MODELS

if __name__ == '__main__':
    tasks=manifest('confirm',1,PILOT_MODELS)
    for t in tasks:
        t['uid']=t['uid'].replace('confirm/','format-pilot/')
        t['stage']='format-pilot'
    execute('format-pilot', tasks, 6, 768, 0.9)
