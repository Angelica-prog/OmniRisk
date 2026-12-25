from fastapi import FastAPI
from app.api.v1.router import router
from app.core.config import DB_PATH
from app.db.state_store import SlidingWindowStore
from app.db.duckdb_client import AnalyticsStore
from app.engine.risk_engine import RiskEngine

state_store = SlidingWindowStore()
analytics_store = AnalyticsStore(DB_PATH)
risk_engine = RiskEngine()

app = FastAPI(
    title="OmniRisk API",
    description="Educational transaction-risk screening and feature-drift monitoring API.",
    version="1.0.0",
)
app.include_router(router)

@app.get("/health")
def health():
    return {"status": "ok", "stored_transactions": analytics_store.count()}
