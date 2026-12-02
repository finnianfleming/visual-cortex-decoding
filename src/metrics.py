"""Angles in degrees. Use period=180 for axes or 360 for full rotations."""
import numpy as np


def targets(degrees, period=180):
    phase = np.deg2rad((360 / period) * np.asarray(degrees))
    return np.column_stack((np.cos(phase), np.sin(phase)))


def angles(vectors, fallback=0.0, *, period=180):
    vectors = np.asarray(vectors)
    result = np.rad2deg(np.arctan2(vectors[..., 1], vectors[..., 0])) / (360 / period)
    return np.where(np.linalg.norm(vectors, axis=-1) < 1e-12, fallback, result % period) % period


def signed_error(predicted, observed, period=180):
    predicted, observed = np.asarray(predicted), np.asarray(observed)
    if predicted.shape != observed.shape:
        raise ValueError("Prediction and observed angles must have matching shapes")
    return (predicted - observed + period / 2) % period - period / 2


def mae(predicted, observed, period=180):
    return float(np.abs(signed_error(predicted, observed, period)).mean())


def metrics(predicted, observed, period=180):
    e = np.abs(signed_error(predicted, observed, period))
    return dict(mae_deg=float(e.mean()), median_deg=float(np.median(e)),
                rmse_deg=float(np.sqrt(np.mean(e**2))), within_5=float(np.mean(e <= 5)),
                within_15=float(np.mean(e <= 15)))
