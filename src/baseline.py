"""Development gate. This command never scores the test block."""
import json
from threadpoolctl import threadpool_limits
import numpy as np

from .data import ROOT, load
from .metrics import angles, mae, targets
from .models import fit_ridge
from .preprocessing import neuron_order, partitions, standardise


if __name__ == "__main__":
    c = json.loads((ROOT / "configs/default.json").read_text())
    x, y = load()
    train, val, _ = partitions(len(y), c)
    cols = neuron_order(x.shape[1], c["subset_seeds"][0])[:c["comparison_size"]]
    a, (b,) = standardise(x[:, cols], train, [val])
    constant = angles(targets(y[train]).mean(axis=0))
    with threadpool_limits(c["threads"]):
        predict, alpha, scores = fit_ridge(a, y[train], b, y[val], c["alphas"])
    print("Validation MAE (degrees)")
    print("Constant", mae(np.full(len(val), constant), y[val]))
    print("Ridge", scores, "selected alpha", alpha)
