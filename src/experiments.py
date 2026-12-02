"""Run the locked CPU experiment and retain per-trial evidence for each condition."""
import argparse
import csv
import json
import platform
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from sklearn.decomposition import PCA
from threadpoolctl import threadpool_limits

from .data import ROOT, SHA256, BINS_SHA256, load, load_bins
from .metrics import angles, metrics, targets
from .models import fit_network, fit_ridge
from .preprocessing import neuron_order, partitions, bin_partitions, standardise


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def run(c, out):
    dataset = c.get("dataset", "gt3")
    if dataset == "neuromatch":
        x, y = load_bins()
        train, val, test = bin_partitions(c["split_seed"])
        period, unit, digest = 360, "angle_bin", BINS_SHA256
    elif dataset == "gt3":
        x, y = load()
        train, val, test = partitions(len(y), c)
        period, unit, digest = 180, "trial", SHA256
    else:
        raise ValueError(f"Unknown dataset: {dataset}")
    previous = out / "run.json"
    if previous.exists() and json.loads(previous.read_text())["dataset_sha256"] != digest:
        raise ValueError("This output directory already holds a different recording")
    out.mkdir(parents=True, exist_ok=True)
    if c["comparison_size"] not in c["sizes"] or max(c["sizes"]) > x.shape[1]:
        raise ValueError("Invalid population sizes")
    np.savez(out / "indices.npz", train=train, validation=val, test=test,
             **{f"cells_{s}": neuron_order(x.shape[1], s)[:max(c["sizes"])]
                for s in c["subset_seeds"]})
    scores, validation, predictions = [], [], {}

    def record(name, seed, size, k, choice, fit_time, predict_angles, variance=None):
        start = perf_counter()
        pred = predict_angles()
        elapsed = perf_counter() - start
        key = f"{name}_{seed}_{size}_{k}"
        if pred.shape != y[test].shape or not np.isfinite(pred).all():
            raise ValueError(f"Invalid predictions for {key}")
        predictions[key] = pred
        scores.append(dict(key=key, model=name, seed=seed, neurons=size, pcs=k,
                           choice=choice, explained=variance, fit_seconds=fit_time,
                           infer_seconds=elapsed, **metrics(pred, y[test], period)))

    def tune(name, seed, size, k, a, b, d, variance=None):
        start = perf_counter()
        if name == "mlp":
            pred, chosen, grid = fit_network(a, y[train], b, y[val], c, period)
        else:
            pred, chosen, grid = fit_ridge(a, y[train], b, y[val], c["alphas"], period)
        elapsed = perf_counter() - start
        validation.extend(dict(model=name, seed=seed, neurons=size, pcs=k,
                               candidate=param, val_mae=score)
                          for param, score in grid)
        record(name, seed, size, k, chosen, elapsed, lambda: angles(pred(d), period=period), variance)
        return min(score for _, score in grid)

    start = perf_counter()
    mean_angle = angles(targets(y[train], period).mean(axis=0), period=period)
    record("constant", -1, 0, 0, float(mean_angle), perf_counter() - start,
           lambda: np.full(len(test), mean_angle))
    selected_pcs = {}
    for seed in c["subset_seeds"]:
        cols = neuron_order(x.shape[1], seed)
        for size in c["sizes"]:
            a, (b, d) = standardise(x[:, cols[:size]], train, [val, test])
            tune("ridge", seed, size, 0, a, b, d)
            if size <= c.get("mlp_max_size", max(c["sizes"])):
                tune("mlp", seed, size, 0, a, b, d)
            if size == c["comparison_size"]:
                decomp = PCA(svd_solver="full").fit(a)
                cutoff = max(a.shape) * np.finfo(a.dtype).eps * decomp.singular_values_[0]
                rank = np.count_nonzero(decomp.singular_values_ > cutoff)
                ks = [k for k in c["components"] if k <= rank]
                if not ks:
                    raise ValueError("No requested PCA dimension within training rank")
                basis = decomp.components_[:max(ks)].T
                pa, pb, pd = [(arr - decomp.mean_) @ basis for arr in (a, b, d)]
                cumulative = decomp.explained_variance_ratio_.cumsum()
                losses = {k: tune("pca_ridge", seed, size, k, pa[:, :k], pb[:, :k],
                                  pd[:, :k], float(cumulative[k-1])) for k in ks}
                selected_pcs[seed] = min(losses, key=losses.get)
        print(f"Completed subset seed {seed}", flush=True)
    np.savez_compressed(out / "predictions.npz", **{unit: test}, actual_deg=y[test], **predictions)
    write_csv(out / "metrics.csv", scores)
    write_csv(out / "validation.csv", validation)
    manifest = dict(config=c, dataset_sha256=digest, selected_pcs=selected_pcs,
                    period_deg=period, observation=unit,
                    python=platform.python_version(), platform=platform.platform(),
                    device="cpu", packages={p: version(p) for p in
                    ("numpy", "scipy", "torch", "scikit-learn", "matplotlib", "threadpoolctl")})
    (out / "run.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "configs/default.json")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    torch.set_num_threads(config["threads"])
    torch.use_deterministic_algorithms(True)
    with threadpool_limits(config["threads"]):
        default_out = ROOT / "results"
        if config.get("dataset") == "neuromatch":
            default_out = default_out / "neuromatch"
        run(config, args.out or default_out)
