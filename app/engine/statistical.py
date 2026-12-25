import numpy as np

def modified_z_score(values, value):
    values = np.asarray(values, dtype=float)
    median = float(np.median(values))
    mad = float(np.median(np.abs(values - median)))
    if mad == 0:
        return 0.0 if value == median else float("inf")
    return 0.6745 * (float(value) - median) / mad

def rolling_iqr_flag(values, value, multiplier=1.5):
    values = np.asarray(values, dtype=float)
    if len(values) < 4:
        return False
    q1, q3 = np.percentile(values, [25, 75])
    spread = q3 - q1
    if spread == 0:
        return value != q1
    return value < q1 - multiplier * spread or value > q3 + multiplier * spread
