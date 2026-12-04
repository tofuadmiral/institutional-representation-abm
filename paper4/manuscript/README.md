# Paper 4 drafts

[Paper (PDF)](main.pdf) · [LaTeX source](main.tex) · [Companion blog](blog.md) · [Interactive replay](swarm.html)

Download the HTML replay and open it in a browser. It contains all eight mixed-model worlds under both bulletin rules with personal payoff feedback. Round zero shows the shared starting positions. The replay opens on the first shift of world 1 with team 110 selected. The colored dots are the 50 teams eligible to act, including those that stayed. Gray teams had to wait. Dot positions inside a depot have no bearing on payoffs.

The five-population experiment and its three primary comparisons were specified before collection. The manuscript adds exploratory analyses of excess at A versus B–D, returns to an observed switch versus staying, and first-round teams that received identical messages and made the same switch in both versions. The highest-displayed-payoff benchmark updates all positions and surveys over eight rounds. Two additional experiments paired a shift’s own tally of provisional plans with a partner shift’s tally. The first exposed a model difference after collection. The second tested revision and payoff contrasts specified before any fresh calls. All readouts are offline.

From the repository root, with the project’s Python dependencies installed:

```sh
python paper4/manuscript/readout.py
python paper4/manuscript/visuals.py
python paper4/intention_readout.py
python paper4/revision_confirmation_readout.py
python paper4/manuscript/revision_figure.py
cd paper4/manuscript
pdflatex main.tex
pdflatex main.tex
```

The figure builder reads the archived depot choices, verifies the population counts at every displayed round, redraws the print figure and refreshes the data embedded in the HTML. The paper and the blog are drafts. [Study protocol](../swarm-protocol.md) · [Prespecified results and full-study replay](../swarm-results.md)

[First public-tally experiment](../intention-results.md) · [Held-out confirmation protocol](../revision-confirmation-protocol.md) · [Identical-input results and records](../revision-confirmation-results.md)
