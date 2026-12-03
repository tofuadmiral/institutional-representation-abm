"""Build the paired first-round print figure and embed the mixed-swarm replay data."""

import gzip
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from swarm_game import CAPACITY, FAMILIES, LAYOUTS, LETTERS, SEEDS, world

COLORS = ["#276d9c", "#b94c25", "#55805b", "#8562a5"]


def replays():
    archive = HERE.parent / "swarm-evidence"
    saved = (
        pd.read_csv(archive / "rounds.csv")
        .query("population=='mixed' and history=='feedback'")
        .set_index(["seed", "layout", "round"])
    )
    data = []
    for seed in SEEDS:
        w = world(seed)
        actions = {}
        for family in FAMILIES:
            with gzip.open(archive / f"{seed}-{family}.jsonl.gz", "rt") as stream:
                for r in map(json.loads, stream):
                    if "/mixed/" in r["id"] and "/current/" not in r["id"]:
                        actions[r["id"]] = LETTERS.index(
                            json.loads(
                                r["response"]["choices"][0]["message"]["content"]
                            )["depot"]
                        )
        model = np.empty(200, dtype=int)
        model[w.shifts] = w.mixed
        item = dict(
            seed=seed,
            initial=w.initial.tolist(),
            bonus=w.bonus.tolist(),
            models=model.tolist(),
            shifts=w.shifts.tolist(),
            layouts={},
        )
        for layout in LAYOUTS:
            pos = w.initial.copy()
            rounds = []
            for t in range(8):
                k = t % 4
                actors = w.shifts[k]
                stage = "prefix" if t < 4 else "feedback"
                choices = [
                    actions[f"{seed}/mixed/{layout}/{stage}/{t}/{a}"] for a in actors
                ]
                reports = [
                    np.bincount(pos[ids], minlength=4).tolist() for ids in w.samples[t]
                ]
                boards = (
                    [int(w.board_order[k])] * 50
                    if layout == "shared"
                    else w.spread[k].tolist()
                )
                pos[actors] = choices
                counts = np.bincount(pos, minlength=4)
                np.testing.assert_array_equal(
                    counts, saved.loc[(seed, layout, t + 1), list(LETTERS)]
                )
                rounds.append(dict(choices=choices, boards=boards, reports=reports))
            item["layouts"][layout] = rounds
        data.append(item)
    return data


def matrix(item):
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 4))
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.19, top=0.82, wspace=0.26)
    for ax, layout, title in zip(
        axes, LAYOUTS, ["One bulletin for the shift", "Four bulletins across the shift"]
    ):
        r = item["layouts"][layout][0]
        start = np.array(item["initial"])
        after = start.copy()
        actors = np.array(item["shifts"][0])
        after[actors] = r["choices"]
        for origin in range(4):
            for dest in range(4):
                group = [
                    (a, b)
                    for a, b, d in zip(actors, r["boards"], r["choices"])
                    if start[a] == origin and d == dest
                ]
                for j, (actor, board) in enumerate(group):
                    x = dest + 0.15 + (j % 5) * 0.165
                    y = origin + 0.23 + (j // 5) * 0.18
                    ax.scatter(x, y, s=22, c=COLORS[board], edgecolors="none")
                    if actor == 110:
                        ax.scatter(
                            x,
                            y,
                            s=56,
                            facecolors="none",
                            edgecolors="#172525",
                            linewidths=1.1,
                        )
        ax.set_xlim(0, 4)
        ax.set_ylim(4, 0)
        ax.set_aspect("equal")
        ax.set_xticks(np.arange(4) + 0.5, list(LETTERS))
        ax.xaxis.tick_top()
        ax.set_yticks(np.arange(4) + 0.5, [f"From {x}" for x in LETTERS])
        ax.tick_params(length=0, labelsize=9)
        for i in range(5):
            ax.axvline(i, color="#ccceca", lw=0.65)
            ax.axhline(i, color="#ccceca", lw=0.65)
        ax.spines[:].set_visible(False)
        ax.set_title(title, fontsize=12, fontweight="bold", pad=12)
        for j, count in enumerate(np.bincount(after, minlength=4)):
            ax.text(
                j + 0.5,
                4.28,
                f"{count}/{CAPACITY[j]}",
                ha="center",
                va="center",
                fontsize=9,
                color="#923d24" if count > CAPACITY[j] else "#233535",
            )
    fig.text(
        0.5,
        0.055,
        "Columns give destinations and final teams / places. The ring marks team 110.",
        ha="center",
        fontsize=9,
    )
    for ext in ("pdf", "png"):
        fig.savefig(
            HERE / f"first-shift.{ext}", dpi=200, bbox_inches="tight", pad_inches=0.12
        )
    plt.close(fig)


if __name__ == "__main__":
    data = replays()
    matrix(data[0])
    p = HERE / "swarm.html"
    head, delim, rest = p.read_text().partition(
        '<script type="application/json" id="worlds">'
    )
    _, end, tail = rest.partition("</script>")
    assert delim and end
    p.write_text(head + delim + json.dumps(data, separators=(",", ":")) + end + tail)
