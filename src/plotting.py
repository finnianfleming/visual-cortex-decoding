"""Build the eight figures from saved predictions, selections and training data."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .data import ROOT, load, load_bins
from .metrics import signed_error


def build(out):
    figdir = out / "figures"
    figdir.mkdir(exist_ok=True)
    manifest = json.loads((out / "run.json").read_text())
    c = manifest["config"]
    averaged = c.get("dataset") == "neuromatch"
    period = manifest.get("period_deg", 180)
    angle_label = "Rotation" if averaged else "Grating axis"
    unit = "bins" if averaged else "trials"
    ref = c["comparison_size"]
    seeds = c["subset_seeds"]
    with (out / "metrics.csv").open() as f:
        rows = list(csv.DictReader(f))
    table = {r["key"]: r for r in rows}
    names = ["constant", "ridge", "pca_ridge", "mlp"]
    labels = ["Constant", "Ridge", "PCA + ridge", "MLP"]
    colors = ["#666666", "#00659a", "#187d64", "#aa4616"]

    def row(name, seed, size, k=0):
        return table[f"{name}_{seed}_{size}_{k}"]

    def headline(name, seed):
        if name == "constant":
            return row(name, -1, 0)
        k = manifest["selected_pcs"][str(seed)] if name == "pca_ridge" else 0
        return row(name, seed, ref, k)

    def save(fig, name):
        for ext in ("png", "pdf"):
            fig.savefig(figdir / f"{name}.{ext}", dpi=300, bbox_inches="tight")
        plt.close(fig)

    def line(ax, xx, yy, label, color):
        yy = np.asarray(yy, dtype=float)
        avg, sd = yy.mean(axis=0), yy.std(axis=0, ddof=1)
        ax.plot(xx, avg, "o-", label=label, color=color, markersize=4)
        ax.fill_between(xx, avg-sd, avg+sd, color=color, alpha=.17)

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "figure.figsize": (6.4, 4)})
    with np.load(out / "indices.npz") as indices:
        train = indices["train"]
        cells = indices[f"cells_{seeds[0]}"][:48]
    x, y = load_bins() if averaged else load()
    # Ten-degree means are for display only.
    activity = x[np.ix_(train, cells)]
    bins = (y[train] // 10).astype(int)
    means = np.vstack([activity[bins == i].mean(0) for i in range(period // 10)])
    centres = np.arange(5, period, 10)
    fig, ax = plt.subplots()
    for j in range(3):
        ax.plot(centres, means[:, j], "o-", markersize=3, label=f"Cell {cells[j]}")
    ylabel = "Mean source-normalised response" if averaged else "Mean inferred activity (a.u.)"
    ax.set(xlabel=f"{angle_label} (degrees, 10° bins)", ylabel=ylabel,
           title=f"Tuning of three prespecified cells · training {unit}")
    ax.legend()
    save(fig, "tuning")

    fig, ax = plt.subplots()
    z = (means - activity.mean(0)) / np.maximum(activity.std(0), 1e-8)
    im = ax.imshow(z.T, aspect="auto", extent=(0, period, len(cells)-.5, -.5),
                   interpolation="nearest", cmap="coolwarm", vmin=-1.5, vmax=1.5)
    ax.set(xlabel=f"{angle_label} (degrees, 10° bins)", ylabel="Cell index in random subset",
           title=f"Population tuning · training {unit}")
    fig.colorbar(im, ax=ax, label="Mean activity (training SD)", extend="both")
    save(fig, "activity")

    with np.load(out / "predictions.npz") as p:
        obs = p["actual_deg"]
        fig, axs = plt.subplots(1, 3, figsize=(10, 3.4), sharex=True, sharey=True)
        for ax, name, label, color in zip(axs, names[1:], labels[1:], colors[1:]):
            pred = p[headline(name, seeds[0])["key"]]
            ax.scatter(obs, pred, s=5, alpha=.45, color=color)
            ticks = [0, period // 2, period]
            ax.plot([0, period], [0, period], color="0.4", lw=1, ls="--")
            ax.set(title=label, aspect="equal", xticks=ticks, yticks=ticks)
        axs[0].set_ylabel(f"Predicted {angle_label.lower()} (degrees)")
        fig.supxlabel(f"Presented {angle_label.lower()} (degrees)")
        fig.suptitle(f"Held-out {unit} · {ref:,} cells · subset seed {seeds[0]}")
        save(fig, "predictions")

        fig, ax = plt.subplots()
        for name, lab, color in zip(names, labels, colors):
            e = np.abs(signed_error(p[headline(name, seeds[0])["key"]], obs, period))
            ax.step(np.sort(e), np.arange(1, len(e)+1)/len(e), where="post",
                    color=color, label=lab)
        ax.set(xlabel="Absolute circular error (degrees)", ylabel=f"Cumulative proportion of {unit}",
               xlim=(0, period/2), ylim=(0, 1.02), title=f"Error distribution · subset seed {seeds[0]}")
        ax.legend()
        save(fig, "errors")

    fig, ax = plt.subplots()
    for i, (name, color) in enumerate(zip(names, colors)):
        group = [seeds[0]] if name == "constant" else seeds
        values = [float(headline(name, s)["mae_deg"]) for s in group]
        ax.bar(i, np.mean(values), color=color, width=.64)
        if len(group) > 1:
            ax.errorbar(i, np.mean(values), yerr=np.std(values, ddof=1), fmt="none",
                        capsize=4, color="black")
        ax.text(i, np.mean(values)+1.1, f"{np.mean(values):.1f}°", ha="center")
    ax.set(xticks=range(4), xticklabels=labels, ylabel="Test mean absolute error (degrees)",
           title=f"{ref:,}-cell comparison · mean ± subset SD")
    ax.margins(y=.13)
    save(fig, "comparison")

    fig, ax = plt.subplots()
    for name, label, color in [("ridge", "Ridge", colors[1]), ("mlp", "MLP", colors[3])]:
        sizes = sorted({int(r["neurons"]) for r in rows if r["model"] == name})
        yy = [[row(name, s, n)["mae_deg"] for n in sizes] for s in seeds]
        line(ax, sizes, yy, label, color)
    ax.set(xscale="log", xlabel="Number of sampled neurons", ylabel="Test mean absolute error (degrees)",
           title="Nested populations · mean ± subset SD")
    ax.set_xticks(c["sizes"], labels=[str(n) for n in c["sizes"]])
    ax.legend()
    save(fig, "population")
    ks = sorted({int(r["pcs"]) for r in rows if r["model"] == "pca_ridge"})
    for field, xlabel, filename in [("mae_deg", "Test mean absolute error (degrees)", "dimensions"),
                                    ("explained", "Cumulative training variance (%)", "variance")]:
        fig, ax = plt.subplots()
        scale = 100 if field == "explained" else 1
        yy = [[scale*float(row("pca_ridge", s, ref, k)[field]) for k in ks] for s in seeds]
        line(ax, ks, yy, "PCA + ridge" if scale == 1 else "PCA", colors[2])
        if field == "mae_deg":
            ax.axhline(np.mean([float(headline("ridge", s)["mae_deg"]) for s in seeds]),
                       ls="--", color=colors[1], label="Ridge on all inputs")
            ax.legend()
        ax.set(xscale="log", xlabel="Retained principal components", ylabel=xlabel,
               title=f"{ref:,} neurons · mean ± subset SD")
        ax.set_xticks(ks, labels=[str(k) for k in ks])
        save(fig, filename)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    build(parser.parse_args().out)
