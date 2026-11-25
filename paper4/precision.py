"""Fresh paired precision sweep. Zero denotes a complete census."""

import csv
from argparse import ArgumentParser
from pathlib import Path
from overlap import run, DOSES


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "draws seed largest round excess agreement utility worst_shift".split()
        )
        for seed in range(10000, 10128):
            for draws in (5, 20, 100, 400, 0):
                rows = run(seed, draws, draw_budget=400, doses=[DOSES[0], DOSES[-1]])
                if not draws:
                    assert all(a[2:] == b[2:] for a, b in zip(rows[::2], rows[1::2]))
                w.writerows((draws, *r) for r in rows)
