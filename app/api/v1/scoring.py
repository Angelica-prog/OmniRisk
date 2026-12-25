from fastapi import APIRouter
from app.schemas.transaction import ScoreRequest

router = APIRouter()

@router.post("/risk/score")
def score(request: ScoreRequest):
    from app.main import state_store, risk_engine
    tx = request.transaction
    features = state_store.features(tx)
    result = risk_engine.score(tx, features)
    state_store.add(tx)
    return {"transaction_id": tx.transaction_id, "features": features, **result}
