import numpy as np
from app.engine.statistical import modified_z_score
from app.engine.drift_detector import compare_distributions

def test_modified_z_score_detects_extreme_value():
    assert abs(modified_z_score([10, 11, 9, 10, 12, 11], 100)) > 3.5

def test_drift_is_low_for_similar_samples():
    rng = np.random.default_rng(4)
    result = compare_distributions(rng.normal(size=1000), rng.normal(size=1000))
    assert result["psi"] < 0.25
