from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd

def generate_transactions(n=5000, seed=42, shifted=False):
    rng = np.random.default_rng(seed)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    amounts = rng.lognormal(mean=5.0, sigma=0.8, size=n)
    if shifted:
        amounts *= 2.2
    frame = pd.DataFrame({
        "transaction_id": [f"TX{i:06d}" for i in range(n)],
        "user_id": [f"U{v:04d}" for v in rng.integers(0, 500, n)],
        "timestamp": [start + timedelta(minutes=int(v)) for v in rng.integers(0, 100000, n)],
        "amount": amounts.round(2),
        "currency": "INR",
        "mcc": rng.choice(["5411", "5812", "5999", "4111", "5311"], n),
        "card_present": rng.choice([True, False], n),
        "ip": "192.0.2.10",
        "device_id": [f"D{v:04d}" for v in rng.integers(0, 800, n)],
        "country_code": rng.choice(["IN", "IN", "IN", "US", "GB"], n),
    })
    return frame
