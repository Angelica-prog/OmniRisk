import pandas as pd

NUMERIC_FEATURES = [
    "amount", "velocity_10m", "velocity_1h", "velocity_24h",
    "velocity_7d", "amount_user_mean_ratio", "new_device", "cross_border",
]

def build_feature_frame(rows):
    """Keep the model input order in one place so training and scoring agree."""
    frame = pd.DataFrame(rows)
    for column in NUMERIC_FEATURES:
        if column not in frame:
            frame[column] = 0
    return frame[NUMERIC_FEATURES].astype(float)
