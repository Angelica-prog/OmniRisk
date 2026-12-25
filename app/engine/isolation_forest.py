from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from app.engine.features import build_feature_frame

class AnomalyModel:
    def __init__(self, random_state=42, contamination=0.03):
        self.pipeline = make_pipeline(
            StandardScaler(),
            IsolationForest(
                n_estimators=200, contamination=contamination,
                random_state=random_state
            )
        )
        self.is_fitted = False

    def fit(self, rows):
        self.pipeline.fit(build_feature_frame(rows))
        self.is_fitted = True
        return self

    def score(self, rows):
        if not self.is_fitted:
            return [0.0] * len(rows)
        model = self.pipeline[-1]
        values = self.pipeline[:-1].transform(build_feature_frame(rows))
        # Isolation Forest's decision_function is higher for more normal rows.
        raw = -model.decision_function(values)
        low, high = float(raw.min()), float(raw.max())
        if high == low:
            return [0.0] * len(raw)
        return ((raw - low) / (high - low)).tolist()
