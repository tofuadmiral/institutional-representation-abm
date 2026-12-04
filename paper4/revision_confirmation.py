"""Collect or verify paired revisers taking over identical announced plans."""
import argparse
from pathlib import Path

from intention_study import HERE, initial_jobs, load, revision_jobs, run_study, verify_jobs
from swarm_run import swarm_body

SEEDS = range(44000, 44032)
MODELS = ("deepseek", "gemini")
EVIDENCE = HERE / "revision-confirmation-evidence"
BUDGET = {"claude": "1.25", "openai-mini": ".65", "deepseek": ".70", "gemini": ".65"}


def final_jobs(initial, records):
    jobs = {}
    for ident, (original_family, template) in revision_jobs(initial, records, SEEDS).items():
        families = dict.fromkeys((*MODELS, original_family))
        for family in families:
            body = swarm_body(family, ident, {})
            body["messages"] = template["messages"]
            if family == original_family:
                assert body == template
            jobs[f"{ident}/{family}"] = family, body
    return jobs


def verify(records):
    initial = initial_jobs(SEEDS)
    revisions = final_jobs(initial, records)
    verify_jobs({**initial, **revisions}, records)
    assert len(initial) == 1600
    for ident in initial:
        team = ident.removesuffix("/announce")
        for board in ("own", "partner"):
            deep, gem = (records[f"{team}/{board}/{m}"] for m in MODELS)
            assert deep["request"]["messages"] == gem["request"]["messages"]


def load_study():
    return load(EVIDENCE, verify)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", type=Path, metavar="JOURNAL_DIRECTORY")
    args = parser.parse_args()
    if args.live:
        run_study(args.live, EVIDENCE, BUDGET, initial_jobs(SEEDS), final_jobs, verify,
                  44101, start_interval=.07, workers=14)
    else:
        print(f"Verified {len(load_study())} archived decisions.")
