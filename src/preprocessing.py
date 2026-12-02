import numpy as np
from sklearn.preprocessing import StandardScaler


def partitions(n, config):
    a, b = int(n * config["train_end"]), int(n * config["validation_end"])
    gap = config["gap"]
    if not (gap >= 0 and 0 < a < a + gap + 1 <= b < b + gap + 1 <= n):
        raise ValueError("Invalid partition boundaries or gap")
    return np.arange(a), np.arange(a + gap, b), np.arange(b + gap, n)


def neuron_order(n, seed):
    return np.random.default_rng(seed).permutation(n)


def bin_partitions(seed):
    """Within each 10-degree sector assign 6/2/2 axes with their antipodes."""
    rng = np.random.default_rng(seed)
    sectors = np.stack([rng.permutation(np.arange(i, i + 10)) for i in range(0, 180, 10)])
    groups = np.split(sectors, [6, 8], axis=1)
    return tuple(np.sort(np.concatenate((g.ravel(), g.ravel() + 180))) for g in groups)


def standardise(x, train, others):
    scaler = StandardScaler().fit(x[train])
    return scaler.transform(x[train]), [scaler.transform(x[i]) for i in others]
