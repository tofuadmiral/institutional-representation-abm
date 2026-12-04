"""Regression checks for changing the focal response while keeping its 49 peers fixed."""
import json
import numpy as np
import pytest

import revision_confirmation_readout as readout
from swarm_game import CAPACITY, FAMILIES, LETTERS, world


def test_remove_team_from_mixed_destination_before_scoring_alternative(monkeypatch):
    seed = 44000
    monkeypatch.setattr(readout, "SEEDS", range(seed, seed+1))
    w = world(seed)
    actors = w.shifts[0]
    focal = actors[next(j for j, m in enumerate(w.mixed[0]) if FAMILIES[m] == "gemini")]
    records = {}

    def save(ident, depot):
        records[ident] = {"response": {"choices": [{"message": {"content": json.dumps({"depot": depot})}}]}}

    for actor, original in zip(actors, w.mixed[0]):
        save(f"{seed}/{actor}/announce", "B")
        for arm in readout.ARMS:
            for model in {*readout.MODELS, FAMILIES[original]}:
                depot = "C" if model == "deepseek" and actor == focal and arm == "own" else "B"
                save(f"{seed}/{actor}/{arm}/{model}", depot)

    decisions, profiles = readout.score(records)
    changed = decisions.loc[decisions.revise == 1]
    assert len(changed) == 1
    staying = w.initial.copy()
    staying[actors] = LETTERS.index("B")
    moving = staying.copy()
    moving[focal] = LETTERS.index("C")

    def payoff(positions):
        depot = positions[focal]
        load = (positions == depot).sum()
        return w.bonus[focal, depot] - 10 * (load / CAPACITY[depot])**2

    assert changed.iloc[0].gain == pytest.approx(payoff(moving) - payoff(staying))
    assert np.all(decisions.loc[decisions.revise == 0, "gain"] == 0)
    profile = profiles.query("board == 'own' and model == 'deepseek'").iloc[0]
    assert profile.excess == np.maximum(np.bincount(moving, minlength=4) - CAPACITY, 0).sum()
