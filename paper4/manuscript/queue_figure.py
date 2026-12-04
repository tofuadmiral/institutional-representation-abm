"""Draw actual occupancy in the first held-out shift and embed all 32 shifts in the atlas."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from revision_confirmation import EVIDENCE, SEEDS, load_study
from revision_confirmation_readout import score
from swarm_game import CAPACITY, LETTERS, world

FILLED, VACANT, OVER = "#286367", "#718280", "#b95224"
MODELS = ("deepseek", "gemini")


def verified_profiles():
    _, profiles = score(load_study())
    saved = pd.read_csv(EVIDENCE / "profiles.csv")
    pd.testing.assert_frame_equal(saved, profiles, check_dtype=False)
    return profiles.set_index(["seed", "board", "model"])


def draw(profiles):
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.9))
    for ax, model, name in zip(axes, MODELS, ("DeepSeek", "Gemini")):
        row = profiles.loc[SEEDS.start, "own", model]
        ax.set_title(f"{name}  ·  {int(row.excess)} above capacity", loc="left", fontsize=12)
        for depot, cap, y in zip(LETTERS, CAPACITY, [21, 14, 7, 0]):
            n = int(row[depot])
            positions = np.arange(max(n, cap))
            for mask, color, marker, face in [
                (positions < min(n, cap), FILLED, "o", FILLED),
                ((positions >= n) & (positions < cap), VACANT, "o", "none"),
                (positions >= cap, OVER, "D", OVER),
            ]:
                ids = positions[mask]
                ax.scatter(ids//5, y - ids%5, s=13, marker=marker, edgecolor=color,
                           facecolor=face, linewidth=.75)
            ax.text(-1.2, y-2, depot, ha="right", va="center", fontweight="bold")
            ax.text(16.0, y-2, f"{n}/{cap}", va="center", ha="left", fontsize=9)
        ax.set(xlim=(-2.8, 20), ylim=(-5.3, 22.5), aspect="equal")
        ax.axis("off")
    handles = [Line2D([], [], ls="", marker=m, markeredgecolor=c, markerfacecolor=f,
                      label=label, markersize=6) for m,c,f,label in [
        ("o",FILLED,FILLED,"Filled place"), ("o",VACANT,"none","Empty place"),
        ("D",OVER,OVER,"Team above capacity")]]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.subplots_adjust(bottom=.12, top=.88, left=.02, right=.99, wspace=.12)
    for ext in ("pdf","png"):
        fig.savefig(HERE / f"depot-queues.{ext}", dpi=220, bbox_inches="tight", pad_inches=.09)
    plt.close(fig)


def embed(profiles):
    records = []
    for seed in SEEDS:
        w = world(seed)
        inactive = 50 - np.bincount(w.initial[w.shifts[0]], minlength=4)
        boards = {}
        for board in ("own","partner"):
            data = {}
            for model in ("announced", "mixed", *MODELS):
                row = profiles.loc[seed, board, model]
                counts = row[list(LETTERS)].to_numpy(dtype=int)
                assert counts.sum() == 200 and np.maximum(counts-CAPACITY,0).sum() == row.excess
                data[model] = counts.tolist()
            boards[board] = data
        tally = (boards["own"]["announced"] - inactive).tolist()
        assert sum(tally) == 50 and min(tally) >= 0
        records.append(dict(tally=tally, **boards))
    path = HERE / "depot-queues.html"
    start = '<script id="records" type="application/json">'
    text = path.read_text()
    before, payload = text.split(start)
    _, after = payload.split("</script>", 1)
    path.write_text(before + start + json.dumps(records, separators=(",",":")) + "</script>" + after)


if __name__ == "__main__":
    data = verified_profiles()
    draw(data)
    embed(data)
