from app.engine.statistical import modified_z_score
from app.engine.features import build_feature_frame

class RiskEngine:
    def __init__(self, model=None):
        self.model = model

    def score(self, tx, features, amount_history=None):
        amount_history = amount_history or []
        z = modified_z_score(amount_history, tx.amount) if len(amount_history) >= 5 else 0.0
        row = {"amount": tx.amount, **features}
        anomaly = self.model.score([row])[0] if self.model and self.model.is_fitted else 0.0
        # This is a transparent demo score, not a calibrated probability of fraud.
        risk = min(100.0, max(0.0, 35 * min(abs(z) / 3.5, 1) + 65 * anomaly))
        reasons = []
        if abs(z) >= 3.5:
            reasons.append("amount_is_unusual_for_user_history")
        if features.get("new_device"):
            reasons.append("new_device")
        if features.get("cross_border"):
            reasons.append("cross_border")
        if features.get("velocity_10m", 0) >= 3:
            reasons.append("high_recent_transaction_velocity")
        return {
            "risk_score": round(risk, 2),
            "risk_band": "high" if risk >= 70 else "medium" if risk >= 35 else "low",
            "modified_z_score": z,
            "anomaly_score": round(float(anomaly), 4),
            "reason_codes": reasons,
            "disclaimer": "A screening score for this educational project; not a confirmed fraud label or payment decision."
        }
