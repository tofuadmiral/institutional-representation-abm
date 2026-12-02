"""Collect the prespecified swarm decisions, or replay a deterministic fixture."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from decimal import Decimal
import fcntl
import json
import os
from pathlib import Path

import numpy as np

from audience_study import ROUTES, body_for, preflight
from model_pilot import Journal
from swarm_game import FAMILIES, LAYOUTS, POPULATIONS, SEEDS, play

# Per-world budgets sum to $1.50, independently enforced across eight worlds.
BUDGET = dict(claude="1.00", deepseek=".10", gemini=".10", **{"openai-mini":".30"})
PACING = dict(claude=.28, deepseek=.55, gemini=.28, **{"openai-mini":.28})


def fixture(jobs):
    out = []
    for _, _, info in jobs:
        counts=np.array(info["observed_sample_counts"])*10
        counts+=np.arange(4)!="ABCD".index(info["current_depot"])
        scores=info["your_bonus"]-10*(counts/np.array(info["capacity"]))**2
        out.append(int(np.argmax(scores)))
    return out


def run(root, live):
    root.mkdir(parents=True, exist_ok=True)
    mode = "live" if live else "fixture"
    with (root / f"{mode}.lock").open("a") as lock, ExitStack() as stack:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if live:
            key = os.environ["OPENROUTER_API_KEY"]
            for f in FAMILIES:
                preflight(ROUTES[f], key)
            pools={f:stack.enter_context(ThreadPoolExecutor(max_workers=6)) for f in FAMILIES}
        for seed in SEEDS:
            with ExitStack() as scope:
                journals={}
                if live:
                    for f in FAMILIES:
                        r=ROUTES[f]
                        j=Journal(root / f"{seed}-{f}.sqlite",key,settled_budget=Decimal(BUDGET[f]),
                                  body_factory=lambda info,f=f:body_for(f,info),
                                  accepted_models={r.slug,r.canonical},start_interval=PACING[f])
                        journals[f]=j
                        scope.callback(j.conn.close)
                def dispatch(jobs):
                    if not live:
                        return fixture(jobs)
                    futures=[pools[f].submit(journals[f].choose,ident,info) for f,ident,info in jobs]
                    return [future.result() for future in futures]

                def scenario(pair):
                    population,layout=pair
                    rows=play(seed,population,layout,dispatch)
                    path=root/f"{mode}-{seed}-{population}-{layout}.json"
                    if path.exists() and json.loads(path.read_text())!=rows:
                        raise ValueError(f"Changed replay for {path}")
                    tmp=path.with_suffix(".tmp")
                    tmp.write_text(json.dumps(rows,separators=(",",":"))+"\n")
                    tmp.replace(path)
                scenarios=[(p,l) for p in POPULATIONS for l in LAYOUTS]
                np.random.default_rng(seed).shuffle(scenarios)
                with ThreadPoolExecutor(max_workers=10) as scenarios_pool:
                    list(scenarios_pool.map(scenario,scenarios))
                if live:
                    for j in journals.values():
                        assert j.conn.execute("select count(response) from calls").fetchone()[0]==1500
                print(f"{mode} {seed} complete",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--live",action="store_true")
    args=parser.parse_args()
    run(args.directory,args.live)
