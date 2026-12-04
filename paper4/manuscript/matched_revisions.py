"""Compare revision responses within shifts and announced destinations. Pass the repo root."""
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import t

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "paper4"))
from intention_study import SEEDS, destination, load
from swarm_game import world

records = load()
rows = []
for seed in SEEDS:
    w = world(seed)
    for actor in w.shifts[0]:
        prefix = f"{seed}/{actor}/"
        initial = records[prefix + "announce"]
        family = initial["family"]
        if family not in ("deepseek", "gemini"):
            continue
        announced = destination(initial)
        own = int(destination(records[prefix + "own"]) != announced)
        partner = int(destination(records[prefix + "partner"]) != announced)
        rows.append(dict(seed=seed, family=family, announced=announced, origin=w.initial[actor],
                         change=own-partner))
data = pd.DataFrame(rows)
for strata in (["seed", "announced"], ["seed", "announced", "origin"]):
    groups = data.groupby([*strata, "family"]).change
    counts = groups.size().unstack("family").dropna()
    means = groups.mean().unstack("family").loc[counts.index]
    weight = counts.min(axis=1)
    delta = means.deepseek - means.gemini
    block = (weight.index.get_level_values("seed") - SEEDS.start) // 2
    effects = (weight * delta).groupby(block).sum() / weight.groupby(block).sum()
    assert len(effects) == 16
    margin = t.ppf(.975, 15) * effects.sem()
    print(strata, "common cells:", len(weight), "teams:", counts.sum().to_dict(), "weight per family:", weight.sum(),
          "mean, 95% interval:", 100*effects.mean(), 100*(effects.mean()-margin), 100*(effects.mean()+margin),
          "positive blocks:", (effects > 0).sum())
