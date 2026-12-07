# Institutional Representation Research

*How institutions translate represented objectives into binding collective decisions.*

[![CI](https://github.com/tofuadmiral/institutional-representation-abm/actions/workflows/ci.yml/badge.svg)](https://github.com/tofuadmiral/institutional-representation-abm/actions/workflows/ci.yml)
[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Paper 1](https://img.shields.io/badge/arXiv-2608.24554-b31b1b.svg)](https://arxiv.org/abs/2608.24554)
[![Paper 2](https://img.shields.io/badge/arXiv-2611.05390-b31b1b.svg)](https://arxiv.org/abs/2611.05390)
[![Paper 1 archive](https://zenodo.org/badge/DOI/10.5281/zenodo.22119501.svg)](https://doi.org/10.5281/zenodo.22119501)
[![Paper 2 archive](https://zenodo.org/badge/DOI/10.5281/zenodo.23984193.svg)](https://doi.org/10.5281/zenodo.23984193)

This repository contains three papers and exploratory work on a fourth. Paper 1 uses a
rule-based agent-based model of democratic legislative institutions. Paper 2
uses open-weight language models in a proposer-reviewer decision pipeline. The
shared question is how institutional rules shape the translation from represented
preferences or duties to final outcomes.

## Papers

### Paper 1: **Why fragmented parliaments stop passing legislation: Opposition discipline and representation across four democratic institutions**

- [arXiv:2608.24554](https://arxiv.org/abs/2608.24554)
- [Manuscript PDF](paper/main.pdf)
- [Conference poster](paper/poster.pdf)
- [Interactive model](https://institutional-representation-abm.streamlit.app/)
- Canonical reproducibility snapshot: [`v1.0.2`](https://github.com/tofuadmiral/institutional-representation-abm/releases/tag/v1.0.2)
- Archived software DOI: [10.5281/zenodo.22119501](https://doi.org/10.5281/zenodo.22119501)

Paper 1 compares parliamentary, presidential/republican,
premier-presidential, and president-parliamentary systems. Across simulation,
sensitivity analysis, and mechanism ablations, it finds that fragmentation
alone does not stop legislation: collapse requires cohesive opposition
discipline. It also identifies a passage-representation tradeoff between
legislative throughput and the distance of enacted policy from constituency
preferences.

Paper 1's metadata remains frozen at `v1.0.2`, including its version DOI.
The root `CITATION.cff` and `.zenodo.json` now describe the Paper 2 release.
Later commits on `main` are not the tree analyzed by either published paper.

### Paper 2: **Who May Overrule the Agent? Evidence-Gated Authority in LLM Review Institutions**

- [arXiv:2611.05390](https://arxiv.org/abs/2611.05390) (cs.AI; cross-listed cs.MA)
- Paper DOI: [10.48550/arXiv.2611.05390](https://doi.org/10.48550/arXiv.2611.05390)
- Code and frozen evidence: [`v2.0.0`](https://github.com/tofuadmiral/institutional-representation-abm/releases/tag/v2.0.0)
- Archived software DOI: [10.5281/zenodo.23984193](https://doi.org/10.5281/zenodo.23984193)
- Exact submission tree: [`paper2-arxiv-v1`](https://github.com/tofuadmiral/institutional-representation-abm/tree/paper2-arxiv-v1) (`63cbef41`)
- [Companion blog](https://www.fuadali.com/blog/who-gets-to-overrule-an-ai-agent.html)
- [Manuscript PDF](paper2/main.pdf)
- [Paper 2 source and reproduction guide](paper2/README.md)
- [Frozen processed results and raw model outputs](paper2/data/README.md)

Paper 2 studies a two-agent decision institution. An upstream language-model
agent proposes a binding action, and a second language-model agent reviews it.
The primary treatment changes only the reviewer's jurisdiction:

- **Broad override:** any parseable recommendation can replace the proposal.
- **Evidence gate:** replacement requires a mechanically valid record of a
  binding-constraint violation and a compliant repair.

Across Qwen3-8B and Mistral-Small-24B, the gate protects correct and compliant
proposals while retaining most repairs of violations. It also prevents reviewers
from improving compliant but suboptimal proposals. The resulting finding is a
correction-corruption frontier: the exact-welfare winner depends on the upstream
mix of proposal states and the reviewer's state-conditional competence. A
prospectively frozen validation also gives the reviewer explicit retain,
replace, and escalate actions. This removes correct-proposal corruption for
Qwen but not for Mistral, while making Qwen decline every welfare-only repair.
Reviewer interface and binding jurisdiction are therefore separate,
interacting institutional choices.

<p align="center">
  <img src="paper2/figures/state_conditional_effects.png" width="88%" alt="State-conditional effects of evidence-gated versus broad review authority">
</p>

### Paper 3: **Vetoes and missed agreements in language-model bargaining**

Paper 3 asks how voting rules change the deals AI representatives make for their constituencies. In three-party bargaining games, GPT-4.1 representatives passed 15 deals in 24 conflict branches under majority rule. Every deal left one party worse off. With unanimity, only two passed, although every game had a compromise that benefited all three parties.

In 60 new games with Qwen, the party at risk had already asked for a mutually beneficial deal in every game. Showing the proposer how many parties gained from each plan raised the number of such deals enacted from 6 to 31. Both versions saw the same request, payoffs and voting-rule reminder. [arXiv:2611.30950](https://arxiv.org/abs/2611.30950) · [Manuscript PDF](paper3/manuscript/main.pdf) · [Blog draft](paper3/manuscript/blog.md) · [Data and analysis](paper3/manuscript/README.md)

### Paper 4 draft: Everybody had the same bright idea: Shared information and congestion in language-model swarms

In 200-team depot simulations, each of the 50 teams allowed to move saw one survey. When all 50 read the same survey, an average of 28.8 teams per round were above capacity. When four surveys were spread across the movers, that fell to 18.0. Standing still would have left 25 above capacity. All four single-model swarms and an equal mix of Claude, GPT, DeepSeek and Gemini followed this pattern on average across eight worlds with payoff feedback. [Study overview and offline reproduction](paper4/README.md) · [Five-swarm results](paper4/swarm-results.md)

[Paper PDF](paper4/manuscript/main.pdf) · [Companion blog draft](paper4/manuscript/blog.md) · [Animated swarm](paper4/manuscript/swarm-promo.gif) · [Held-out revision experiment](paper4/revision-confirmation-results.md)

### Paper 5 working draft · When team-optimal agents look self-preserving

Can a team’s roster make agents look self-preserving? In an exactly solved four-desk game, 14.8% of retained operators could have improved realized team output by stepping aside, even though every desk followed the unique team-optimal private policy. In a held-out comparison across 14 worlds, changing how Sol and DeepSeek were allocated among desks preserved every desk’s marginal choices yet moved the share of apparently costly retentions from 75.8% to 15.7%. Assigning two desks to specialize by public lottery earned more than either model arrangement. The study also compares Claude and Gemini and asks each model to choose for itself and as an outside coordinator. [Working manuscript](paper5/manuscript/main.pdf) · [Study overview](paper5/README.md) · [Held-out team scores](paper5/composition-holdout.md)

## Quick start

Create the shared analysis environment and run the tests:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest tests/ -ra
```

Historical tests that require local research archives are explicitly skipped when
those inputs are unavailable. See the [test guide](tests/README.md) for strict
historical validation and the distinction from public CI.

### Reproduce Paper 1

For exact Paper 1 reproduction, check out tag `v1.0.2`. On the current tree,
the original commands remain available:

```bash
# Four institutions × four scenarios, N=200 seeds
python -m experiments.multiseed_comparison --scenarios all --seeds 200 --output results/main/

# Hung-parliament decomposition
python -m experiments.hung_parliament --seeds 200 --output results/phase_h/

# Sensitivity analysis and mechanism ablations
python -m experiments.sensitivity --output results/main/
python -m experiments.ablation --scenarios baseline fragmented polarized --seeds 200 --output results/main/

# Interactive UI
streamlit run streamlit_app/app.py
```

Build the Paper 1 PDF with `make -C paper`.

### Reproduce Paper 2 without model calls

All reported model outputs are frozen in `paper2/data/`. Regenerate the figures,
tables, and PDF without downloading a model:

```bash
MPLBACKEND=Agg python paper2/scripts/build_artifacts.py
make -C paper2

# Build the minimal arXiv source upload after compiling the manuscript
make -C paper2 arxiv-package
```

The arXiv target creates `paper2/arxiv-submission.tar.gz`; it excludes model
outputs and code that are useful for repository reproducibility but unnecessary
for the arXiv compiler.

### Rerun the Paper 2 model experiments

The original runs used a local OpenAI-compatible MLX server and the model IDs
`mlx-community/Qwen3-8B-4bit` and
`mlx-community/Mistral-Small-24B-Instruct-2501-4bit`. After starting one model
at `http://127.0.0.1:8000/v1`, the frozen experiments can be rerun as follows.
Qwen must be served in answer-only mode with
`--chat-template-args '{"enable_thinking":false}'`, matching the retained Paper
2 outputs and preventing hidden reasoning from consuming the response budget.
For the 24B Mistral model, bound the server's decode concurrency, prompt
concurrency, and prompt-cache size to the client worker count to avoid retaining
inactive KV caches alongside four long requests:

```bash
# Controlled spatial-policy states
python -m experiments.prospective_certificate_gate \
  --model mlx-community/Qwen3-8B-4bit \
  --mandate-design multi_eligible --tasks-per-scenario 32 \
  --base-seed 95000 --agents 7 --output results/paper2/spatial_qwen

# Naturally generated upstream proposals
python -m experiments.natural_proposer_validation \
  --model mlx-community/Qwen3-8B-4bit \
  --tasks-per-scenario 32 --base-seed 95000 --agents 7 \
  --output results/paper2/natural_qwen

# Portfolio-transfer benchmark
python -m experiments.portfolio_certificate_gate \
  --model mlx-community/Qwen3-8B-4bit \
  --tasks-per-stratum 32 --base-seed 120000 \
  --output results/paper2/portfolio_qwen

# Explicit retain/replace/escalate reviewer validation
python -m experiments.action_aware_reviewer_validation \
  --model mlx-community/Qwen3-8B-4bit --workers 8 \
  --output results/paper2/action_aware_qwen
```

Repeat with the Mistral model ID for the cross-model replication. The command
line accepts a different `--base-url`, so a compatible hosted endpoint can be
used, but that would be a new replication rather than the frozen local run.

## Repository map

| Path | Purpose |
|---|---|
| `paper/` | Paper 1 manuscript, bibliography, poster, and PDF |
| `institutions/`, `agents/`, `bills/`, `config/` | Paper 1 Mesa model |
| `analysis/` | Paper 1 statistical and plotting code |
| `streamlit_app/` | Paper 1 interactive interface |
| `agent_exploration/` | Paper 2 preferences, mandates, authority rules, metrics, and local-model interface |
| `experiments/` | Runners and analyses for both papers |
| `paper2/` | Paper 2 manuscript, frozen data, figures, tables, and artifact builder |
| `tests/` | Regression and unit tests for both research programs |
| `docs/` | Paper 1 ODD protocol, metadata, figures, and implementation notes |

## Reproducibility boundaries

Paper 1's exact published tree is release tag `v1.0.2`; its deterministic
seed-42 fixture is enforced by CI. Paper 2 uses deterministic task generators,
fixed task streams, temperature-zero decoding, task-clustered bootstrap
intervals, and a checked-in archive of every prompt and raw response. Exact
language-model generations can still depend on model revisions and inference
software, so the frozen outputs—not a newly downloaded checkpoint—are the source
for the manuscript's reported numbers.

## Citation

For Paper 1:

```text
Ali, F. (2026). Why fragmented parliaments stop passing legislation:
  Opposition discipline and representation across four democratic institutions.
  arXiv:2608.24554. https://arxiv.org/abs/2608.24554
```

For Paper 2:

```text
Ali, F. (2026). Who May Overrule the Agent? Evidence-Gated Authority in
  LLM Review Institutions. arXiv:2611.05390.
  https://doi.org/10.48550/arXiv.2611.05390
```

Paper 2's `v2.0.0` release is based on September submission commit
`63cbef41bfe2fa3150d06c47e622faa826880ab3`. Its executable code, manuscript,
and frozen results are unchanged; only README and citation/archive metadata
were updated for publication. The exact submission tree is tagged
`paper2-arxiv-v1`. Paper 1's software DOI is specific to Paper 1.

## License

[MIT](LICENSE). Copyright 2025–2026 Fuad Ali.
