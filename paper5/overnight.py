"""Drive registered cohorts and offline reports against one persistent journal."""
import fcntl
import json
import os
import sys
import time
from pathlib import Path

from archive import archive
from collect import E,connect,setup
from followup import selected_effort, configure, display, execute
from swarm import initials,revisions
from study import ROOT
from display_analysis import report as display_report
from swarm_analysis import report as swarm_report

def progress(stage):
    with connect() as db:
        return db.execute("SELECT count(*),coalesce(sum(state='reserved'),0),coalesce(sum(accounted),0) FROM calls WHERE stage=?",(stage,)).fetchone()
class IncompleteCohort(RuntimeError):
    pass

def do(stage,tasks,cap,effort,workers=12):
    setup()
    jobs=configure(tasks,effort) if effort is not None else tasks
    for attempt in range(4):
        before=progress(stage)[0]
        execute(stage,jobs,workers,3072,cap)
        n,pending,cost=progress(stage)
        if n==len(jobs) and pending==0:
            archive(stage); print(stage,'complete',n,'accounted USD',cost/1e6,flush=True);return
        print(stage,'partial',n,'of',len(jobs),'pending',pending,'accounted USD',cost/1e6,flush=True)
        if n==len(jobs) or attempt==3:
            break
        # A request skipped under a temporary in-flight reservation can fit once
        # its peers settle. Retry the unissued IDs against the actual ledger.
        with connect() as db:
            last_error=db.execute("SELECT max(created) FROM calls WHERE stage=? AND state='http_error'",(stage,)).fetchone()[0]
            inflight=db.execute("SELECT count(*) FROM calls WHERE state='reserved'").fetchone()[0]
        cooldown=max(0,(last_error or 0)+301-time.time())
        if cooldown:
            until=time.monotonic()+cooldown
            while time.monotonic()<until:
                time.sleep(min(45,max(0,until-time.monotonic())))
        elif n==before:
            if not inflight:
                break
            time.sleep(10)
    raise IncompleteCohort(f'{stage} incomplete; {n}/{len(jobs)} admitted, {pending} outstanding and USD {cost/1e6:.6f} accounted')
def main():
    with (E/'overnight.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        # Wait for the already issued route qualification; never send a second copy.
        for _ in range(90):
            try:
                selected_effort();break
            except RuntimeError as ex:
                if 'incomplete' not in str(ex): raise
            time.sleep(10)
        e=selected_effort()
        print('Qualified DeepSeek effort:',e,flush=True)
        for stage in ['site-smoke','site-check']:
            if progress(stage)[1]==0:archive(stage)
        do('mixed-roster',initials(32,start=100,stage='mixed-roster'),2,e)
        do('display',display(),5.3,e)
        (ROOT/'display-results.md').write_text(display_report())
        do('mixed-revision',revisions(32,start=100,stage='mixed-revision',roster='mixed-roster'),10,e)
        (ROOT/'swarm-results.md').write_text(swarm_report())
        if progress('site-check')[1]==0:archive('site-check')
if __name__=='__main__':main()
