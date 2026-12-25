from collections import defaultdict, deque
from datetime import timedelta

class SlidingWindowStore:
    """Small in-process history store for the demo; it resets when the API restarts."""
    def __init__(self):
        self.by_user = defaultdict(deque)
        self.seen_devices = defaultdict(set)

    def add(self, tx):
        history = self.by_user[tx.user_id]
        history.append(tx)
        self.seen_devices[tx.user_id].add(tx.device_id)
        cutoff = tx.timestamp - timedelta(days=7)
        while history and history[0].timestamp < cutoff:
            history.popleft()

    def features(self, tx):
        history = list(self.by_user[tx.user_id])
        def count_since(minutes):
            start = tx.timestamp - timedelta(minutes=minutes)
            return sum(start <= old.timestamp <= tx.timestamp for old in history)
        prior = [old.amount for old in history if old.timestamp < tx.timestamp]
        user_mean = sum(prior) / len(prior) if prior else tx.amount
        known_devices = self.seen_devices[tx.user_id]
        return {
            "velocity_10m": count_since(10),
            "velocity_1h": count_since(60),
            "velocity_24h": count_since(1440),
            "velocity_7d": count_since(10080),
            "amount_user_mean_ratio": tx.amount / max(user_mean, 1e-9),
            "new_device": int(tx.device_id not in known_devices),
            "cross_border": int(tx.country_code.upper() != "IN"),
        }
