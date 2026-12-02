# Visual Cortex Neural Decoding: Effects of Neural Population Size and Dimensionality

| Investigation | Held-out observation | Target | Experimental report |
|---|---|---|---|
| Neuromatch teaching archive | One averaged angle bin | Stored stimulus rotation, 360° period | [Averaged-bin results](docs/neuromatch.md) |
| Original GT3 recording | One later stimulus presentation | Grating axis, 180° period | [Trial-level results](docs/results.md) |

How much of a grating's orientation can we recover from one stimulus presentation, and how does that depend on the number of recorded cells and the number of decoder inputs? This undergraduate-scale investigation uses one biological two-photon recording from the Stringer et al. study. At 1,000 random neurons, ridge and a shallow network both achieved about 4.34° mean absolute circular error on 662 later trials. Five principal components preserved much of that performance. [Experimental report](docs/results.md) · [Study](https://doi.org/10.1016/j.cell.2021.03.042)

### Reproduce on Windows

Use PowerShell in this directory with 64-bit Python 3.12. The recorded run used 3.12.2, CPU and two numerical threads. Allow several GB of disk space for PyTorch, its environment and the 489 MB original file. Direct invocation works without activating the environment.

```powershell
py -3.12 -m venv .venv-neuro
.\.venv-neuro\Scripts\python -m pip install -r requirements.txt
.\.venv-neuro\Scripts\python -m src.data download --bins
.\.venv-neuro\Scripts\python -m src.data download
.\.venv-neuro\Scripts\python -m unittest discover -s tests -v
.\.venv-neuro\Scripts\python -m src.experiments --config configs/neuromatch.json --out results-neuromatch-reproduction
.\.venv-neuro\Scripts\python -m src.plotting --out results-neuromatch-reproduction
.\.venv-neuro\Scripts\python -m src.baseline
.\.venv-neuro\Scripts\python -m src.experiments --out results-reproduction
.\.venv-neuro\Scripts\python -m src.plotting --out results-reproduction
```

Each download command verifies an existing local file and can be run again. The Neuromatch run needs the 65 MB OSF file. The GT3 run needs the 489 MB Figshare file. For manual download locations see the [data notes](data/README.md). If a checksum fails, move the damaged file aside and retry. For the exact installed package set on Windows, use `-r requirements-windows-lock.txt` in the install command.

### Study the project in order

1. Read the [recording audit](data/README.md), then trace a single presentation through [the circular target and metrics](src/metrics.py).
2. Run the validation-only baseline and explain its two safeguards against leakage. Read the [fixed protocol](docs/protocol.md) before inspecting the curves.
3. Inspect the [experiment code](src/experiments.py) and [configuration](configs/default.json). Pass an alternative JSON file with `--config` and a fresh output directory for a new exploratory run.
4. Compare your outputs with [the report](docs/results.md). The tests exercise measurement integrity, circular calculations and training-only scaling.
5. Complete the [learning exercises](docs/learning.md) and record what you did in the [assistance log](docs/ai_assistance.md).

### Experimental record

The [results directory](results/) contains one row per fitted condition in `metrics.csv`, candidate validation MAEs in `validation.csv`, the config and validation-selected PCA counts in `run.json`, original trial and neuron indices in `indices.npz`, and degree predictions keyed by the metrics table in `predictions.npz`. The eight [figures](results/figures/) are saved as 300 dpi PNGs and vector PDFs. The selection criterion is validation MAE. Timings cover model search and prediction on prepared features and vary by machine. All output commands are local.
