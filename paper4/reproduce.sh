#!/usr/bin/env bash
# Usage: paper4/reproduce.sh EMPTY_PATH [python]
set -euo pipefail
base=$(cd "$(dirname "$0")" && pwd)
run=${1:?Supply a fresh output directory}
py=${2:-python3}
if [ -e "$run" ]; then echo "Output path already exists: $run" >&2; exit 1; fi
mkdir -p "$run"/{dispatch,dose,evidence,cache}
export MPLCONFIGDIR="$run/cache"
export XDG_CACHE_HOME="$run/cache"
"$py" "$base/dispatch.py" "$run/dispatch/pilot.csv"
"$py" "$base/dispatch.py" "$run/dispatch/validation.csv" --start 1000 --seeds 128
for beta in 0.5 1 2 4; do
  "$py" "$base/dispatch.py" "$run/dispatch/shared-$beta.csv" --start 2000 --seeds 64 --beta "$beta" --reports public private district broadcast --fractions .1 .25 .5 1
done
"$py" "$base/dispatch.py" "$run/dispatch/size80.csv" --agents 80 --start 3000 --seeds 32 --reports public private broadcast --fractions .25 1
"$py" "$base/dispatch.py" "$run/dispatch/size400.csv" --agents 400 --start 4000 --seeds 32 --reports public private broadcast --fractions .25 1
"$py" "$base/dispatch.py" "$run/dispatch/no-shock.csv" --no-shock --start 5000 --seeds 32 --reports public private broadcast --fractions .25 1
for setting in baseline linear friction forecast; do
  opts=()
  case "$setting" in linear) opts=(--power 1);; friction) opts=(--friction .5);; forecast) opts=(--forecast 1);; esac
  "$py" "$base/districts.py" "$run/dispatch/districts-$setting.csv" "${opts[@]}"
done
"$py" "$base/analyze.py" "$run/dispatch" "$run/evidence"
"$py" "$base/overlap.py" "$run/dose/balanced.csv"
"$py" "$base/overlap.py" "$run/dose/stale.csv" --lag 2 --seeds 64
"$py" "$base/overlap.py" "$run/dose/crowded.csv" --crowded --seeds 64
"$py" "$base/overlap.py" "$run/dose/accurate.csv" --survey 100 --seeds 64
"$py" "$base/precision.py" "$run/precision.csv"
"$py" "$base/dose_readout.py" "$run/dose" "$run/precision.csv" "$run/evidence"
"$py" "$base/permission_welfare.py" "$run/evidence/precision-worlds.csv.gz" "$run/evidence"
"$py" "$base/mechanism.py" "$run/evidence/mechanism.csv"
"$py" "$base/learning.py" "$run/learning.csv"
"$py" "$base/learning_readout.py" "$run/learning.csv" "$run/evidence"
"$py" "$base/damping.py" "$run/evidence"
"$py" "$base/spillovers.py" "$run/evidence"
"$py" "$base/spatial.py" "$run/evidence"
"$py" "$base/waves.py" "$run/evidence"
"$py" "$base/dynamics.py" "$run/dispatch/validation.csv" "$run/evidence"
"$py" "$base/transfer.py" "$run/evidence"
"$py" "$base/model_pilot.py" --directory "$run/mock"
"$py" "$base/model_replay.py" "$base/model-evidence/pilot-actions.jsonl.gz" "$base/model-evidence/pilot-outcomes.json" --summary "$run/pilot-summary.csv"
cmp "$base/model-evidence/pilot-summary.csv" "$run/pilot-summary.csv"
mkdir -p "$run/model"
"$py" "$base/model_snapshot_readout.py" "$base/model-evidence/snapshot-actions.jsonl.gz" "$run/model"
"$py" "$base/model_policy_audit.py" "$base/model-evidence" "$run/model"
"$py" "$base/model_spillovers.py" "$base/model-evidence" "$run/model"
"$py" "$base/model_figure.py" "$run/model" "$run/model"
for result in snapshot-worlds.csv snapshot-contrasts.csv calculator-choices.csv greedy-counterfactual.csv spillover-worlds.csv spillover-contrasts.csv; do
  cmp "$base/model-evidence/$result" "$run/model/$result"
done
for csv in "$base"/evidence/*.csv "$base"/evidence/*.csv.gz "$base"/evidence/*.json; do
  cmp "$csv" "$run/evidence/$(basename "$csv")"
done
mkdir -p "$run/audience"
"$py" "$base/audience_readout.py" "$base/audience-evidence" "$run/audience"
"$py" "$base/audience_figure.py" "$run/audience" "$run/audience"
for result in controls.csv opportunity.csv focal.csv worlds.csv estimates.csv model-differences.csv; do
  cmp "$base/audience-evidence/$result" "$run/audience/$result"
done
mkdir -p "$run/swarm"
"$py" "$base/swarm_readout.py" "$base/swarm-evidence" "$run/swarm"
"$py" "$base/swarm_figure.py" "$run/swarm" "$run/swarm"
for result in rounds.csv flows.csv worlds.csv paired-worlds.csv contrasts.csv costs.csv; do
  cmp "$base/swarm-evidence/$result" "$run/swarm/$result"
done
echo 'Verified simulation summaries, model decisions, audience disclosures, swarm paths, paired contrasts and trace hashes.'
