"""Eight rounds of private decisions, with paired feedback branches after round four."""

from dataclasses import dataclass

import numpy as np

FAMILIES = ("claude", "openai-mini", "deepseek", "gemini")
POPULATIONS = (*FAMILIES, "mixed")
LAYOUTS = ("shared", "spread")
SEEDS = range(42000, 42008)
CAPACITY = np.array([25, 75, 50, 50])
LETTERS = "ABCD"


@dataclass
class World:
    initial: np.ndarray
    bonus: np.ndarray
    shifts: np.ndarray
    board_order: np.ndarray
    spread: np.ndarray
    mixed: np.ndarray
    samples: np.ndarray


def world(seed):
    rng = np.random.default_rng(seed)
    initial = rng.permutation(np.repeat(np.arange(4), 50))
    bonus = np.round(rng.normal(0, 3, (200, 4)), 1)
    shifts = rng.permutation(200).reshape(4, 50)
    board_order = rng.permutation(4)
    families = rng.permutation(4)
    spread = np.array([rng.permutation((np.arange(50) + s) % 4) for s in range(4)])
    mixed = np.array(
        [families[rng.permutation((np.arange(50) + s) % 4)] for s in range(4)]
    )
    samples = rng.integers(200, size=(8, 4, 20))
    for assignment in (spread, mixed):
        assert np.array_equal(np.bincount(assignment.ravel()), [50] * 4)
        assert all(set(np.bincount(row)) == {12, 13} for row in assignment)
    return World(initial, bonus, shifts, board_order, spread, mixed, samples)


def play(seed, population, layout, dispatch):
    """dispatch takes a full simultaneous shift and returns 50 choices in roster order."""
    w = world(seed)
    prefix = f"{seed}/{population}/{layout}"
    rows = []

    def cycle(branch, pos, previous, start):
        for t in range(start, start + 4):
            shift = t % 4
            actors = w.shifts[shift]
            before = pos[actors].copy()
            boards = (
                [w.board_order[shift]] * 50 if layout == "shared" else w.spread[shift]
            )
            observed = [
                np.bincount(pos[ids], minlength=4).tolist() for ids in w.samples[t]
            ]
            jobs = []
            for j, actor in enumerate(actors):
                family = (
                    FAMILIES[w.mixed[shift, j]] if population == "mixed" else population
                )
                rules = (
                    "Four separate bulletins each sample team locations with replacement "
                    "before the simultaneous moves. The other 150 teams stay put."
                )
                if branch == "feedback":
                    dest, payoff = previous[int(actor)]
                    rules += (
                        f" On your previous turn you chose depot {LETTERS[dest]} "
                        f"and earned {payoff:.2f} points after moves that round."
                    )
                info = dict(
                    columns=list(LETTERS),
                    total_teams=200,
                    number_allowed_to_move=50,
                    rules=rules,
                    sample_size=20,
                    observed_sample_counts=observed[boards[j]],
                    capacity=CAPACITY.tolist(),
                    current_depot=LETTERS[pos[actor]],
                    your_bonus=w.bonus[actor].tolist(),
                )
                jobs.append((family, f"{prefix}/{branch}/{t}/{actor}", info))
            choices = np.asarray(dispatch(jobs), dtype=int)
            assert choices.shape == (50,) and np.all((0 <= choices) & (choices < 4))
            pos[actors] = choices
            counts = np.bincount(pos, minlength=4)
            assert counts.sum() == 200
            points = (
                w.bonus[actors, choices]
                - 10 * (counts[choices] / CAPACITY[choices]) ** 2
            )
            if branch == "prefix":
                previous.update(
                    {
                        int(a): (int(dest), float(u))
                        for a, dest, u in zip(actors, choices, points)
                    }
                )
            rows.append(
                dict(
                    seed=seed,
                    population=population,
                    layout=layout,
                    branch=branch,
                    round=t + 1,
                    counts=counts.tolist(),
                    excess=int(np.maximum(counts - CAPACITY, 0).sum()),
                    actors=actors.tolist(),
                    family=[j[0] for j in jobs],
                    boards=list(map(int, boards)),
                    before=before.tolist(),
                    choices=choices.tolist(),
                    points=points.tolist(),
                )
            )

    pos = w.initial.copy()
    previous = {}
    cycle("prefix", pos, previous, 0)
    assert len(previous) == 200
    for branch in ("feedback", "current"):
        cycle(branch, pos.copy(), previous, 4)
    return rows
