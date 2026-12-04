# Everybody had the same bright idea: Shared information and congestion in language-model swarms

[Paper (PDF)](main.pdf) · [LaTeX source](main.tex) · [Companion blog](blog.md) · [Interactive replay](swarm.html)

For arXiv, upload the [source archive](arxiv-submission.tar.gz), select `main.tex` with pdfLaTeX, and paste the title, author and abstract from the [metadata file](arxiv-metadata.txt). The archive includes the three figure PDFs. The references are in `main.tex`. The [compiled paper](main.pdf) is the eight-page preview to compare with arXiv's rendering.

The [depot atlas](depot-queues.html) shows all 32 held-out shifts under either tally. Switch between the provisional plans and each model’s final choices to see every occupied place, empty place and excess team. Both HTML files are self-contained. On GitHub, download the HTML file and open it locally.

The original survey replay contains all eight mixed-model worlds under both bulletin rules with personal payoff feedback. Round zero shows the shared starting positions. The replay opens on the first shift of world 1 with team 110 selected. The colored dots are the 50 teams eligible to act, including those that stayed. Gray teams had to wait. Dot positions inside a depot have no bearing on payoffs.

The five-population experiment and its three primary comparisons were specified before collection. The manuscript adds exploratory analyses of excess at A versus B–D, returns to an observed switch versus staying, and first-round teams that received identical messages and made the same switch in both versions. The highest-displayed-payoff benchmark updates all positions and surveys over eight rounds. Two additional experiments paired a shift’s own tally of provisional plans with a partner shift’s tally. The first exposed a model difference after collection. The second tested revision and payoff contrasts specified before any fresh calls. All readouts are offline.

From the repository root, with the project’s Python dependencies installed:

```sh
python paper4/manuscript/readout.py
python paper4/manuscript/visuals.py
python paper4/intention_readout.py
python paper4/revision_confirmation_readout.py
python paper4/manuscript/revision_figure.py
python paper4/manuscript/queue_figure.py
cd paper4/manuscript
pdflatex main.tex
pdflatex main.tex
```

The figure builder reads the archived depot choices, verifies the population counts at every displayed round, redraws the print figure and refreshes the data embedded in the HTML. The paper and the blog are drafts. [Study protocol](../swarm-protocol.md) · [Prespecified results and full-study replay](../swarm-results.md)

[First public-tally experiment](../intention-results.md) · [Held-out confirmation protocol](../revision-confirmation-protocol.md) · [Identical-input results and records](../revision-confirmation-results.md)

[Download the animated swarm for X](swarm-promo.gif) · [Suggested posts, alt text and study-launch reference](promo.md). The 7.29-second loop shows the first held-out shift under its own tally. Each colored dot follows the recorded announced and final depot of one eligible team. The paths between endpoints illustrate revisions. The 150 gray teams stay fixed. The checked-in rendering uses the portfolio’s light palette, Commit Mono and Spectral. To regenerate it, run `python paper4/manuscript/promo_swarm.py --mono PATH_TO_COMMIT_MONO --serif PATH_TO_SPECTRAL`; the default uses locally installed DejaVu fonts.

Two exploratory checks from before the final confirmation can also be replayed from the repository root: `python paper4/manuscript/profitable_switches.py .` and `python paper4/manuscript/matched_revisions.py .`. The first suppresses switches that would fail even in isolation. The second compares the two revisers within shifts and common announced destinations in the initial public-tally study.
