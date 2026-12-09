"""Verify or refresh numerical reports from the public evidence, entirely offline."""
import argparse
from functools import partial

import accounting
import analyze
import assignment_stake_analysis
import benchmark
import composition
import composition_flags
import display_analysis
import forecast
import fixed_risk_analysis
import matched
import peer_beliefs
import private_modes
import reasoning
import revealed
import swarm_analysis
import unfinished_work_analysis
from study import ROOT


def reports():
    yield 'benchmark.md', benchmark.report
    yield 'discovery.md', analyze.md
    yield 'display-results.md', display_analysis.report
    yield 'swarm-results.md', swarm_analysis.report
    yield 'matched-results.md', matched.results
    yield 'composition-exploration.md', composition.report
    yield 'composition-flags.md', composition_flags.report
    yield 'composition-holdout.md', partial(composition.report, 'composition')
    yield 'composition-holdout-flags.md', partial(composition_flags.report, 'composition')
    yield 'revealed.md', revealed.report
    yield 'peer-beliefs.md', peer_beliefs.report
    yield 'reasoning-results.md', reasoning.report
    yield 'accounting.md', accounting.report
    yield 'manuscript/archived-cohorts.tex', accounting.manuscript_table
    evidence = ROOT / 'evidence'
    if (evidence / 'unfinished-work.jsonl.gz').is_file() or (ROOT / 'unfinished-work-results.md').exists():
        yield 'unfinished-work-results.md', unfinished_work_analysis.report
    if (evidence / 'stake-holdout.jsonl.gz').is_file() or (ROOT / 'assignment-stake-replication.md').exists():
        yield 'assignment-stake-replication.md', assignment_stake_analysis.holdout_report
    if (evidence / 'stake-cost.jsonl.gz').is_file() or (ROOT / 'assignment-stake-results.md').exists():
        yield 'assignment-stake-results.md', assignment_stake_analysis.report
    if (evidence / 'fixed-risk.jsonl.gz').is_file() or (ROOT / 'fixed-risk-results.md').exists():
        yield 'fixed-risk-results.md', fixed_risk_analysis.report
        yield 'manuscript/fixed-risk-outcomes.tex', fixed_risk_analysis.manuscript_results
    if (evidence / 'private-modes.jsonl.gz').is_file() or (ROOT / 'private-mode-results.md').exists():
        yield 'private-mode-results.md', private_modes.report
    if any(evidence.glob('forecast-*.jsonl.gz')) or (ROOT / 'forecast-results.md').exists():
        yield 'forecast-results.md', forecast.report
        yield 'manuscript/forecast-outcomes.tex', forecast.manuscript_results


def replay(refresh=False):
    mismatches = []
    checked = 0
    for filename, render in reports():
        path = ROOT / filename
        expected = render()
        checked += 1
        if path.is_file() and path.read_text() == expected:
            continue
        if refresh:
            path.write_text(expected)
            print('Updated', filename)
        else:
            mismatches.append(filename)
    if mismatches:
        raise SystemExit('Reports differ from public evidence: ' + ', '.join(mismatches))
    if refresh and any((ROOT / 'evidence').glob('forecast-*.jsonl.gz')):
        from forecast_figure import build
        build()
    if refresh and (ROOT / 'evidence/fixed-risk.jsonl.gz').is_file():
        from fixed_risk_figure import build
        build()
    print(f'{checked} numerical outputs replayed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', action='store_true', help='write changed numerical reports to the checkout')
    replay(parser.parse_args().refresh)
