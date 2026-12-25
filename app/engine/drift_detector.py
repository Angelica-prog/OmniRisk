import numpy as np
from scipy.stats import ks_2samp

def population_stability_index(reference, current, bins=10):
    ref = np.asarray(reference, dtype=float)
    cur = np.asarray(current, dtype=float)
    if len(ref) < 5 or len(cur) < 5:
        raise ValueError("PSI needs at least five observations in each sample.")
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    if len(edges) < 2:
        return 0.0
    edges[0], edges[-1] = -np.inf, np.inf
    ref_counts, _ = np.histogram(ref, bins=edges)
    cur_counts, _ = np.histogram(cur, bins=edges)
    ref_pct = np.clip(ref_counts / len(ref), 1e-6, None)
    cur_pct = np.clip(cur_counts / len(cur), 1e-6, None)
    return float(np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct)))

def compare_distributions(reference, current):
    psi = population_stability_index(reference, current)
    ks = ks_2samp(reference, current)
    if psi < 0.10:
        level = "stable"
    elif psi < 0.25:
        level = "moderate"
    else:
        level = "significant"
    return {
        "psi": psi,
        "psi_interpretation": level,
        "ks_statistic": float(ks.statistic),
        "ks_p_value": float(ks.pvalue),
        "ks_significant_at_0_05": bool(ks.pvalue < 0.05),
        "note": "These tests compare feature distributions; without outcome labels they do not establish concept drift."
    }
