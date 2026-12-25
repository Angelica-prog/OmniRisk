from fastapi import APIRouter
from app.schemas.transaction import TransactionBatch

router = APIRouter()

@router.post("/transactions/ingest")
def ingest(batch: TransactionBatch):
    from app.main import state_store, analytics_store
    rows = []
    for tx in batch.transactions:
        state_store.add(tx)
        rows.append(tx.model_dump(mode="json"))
    saved = analytics_store.save_transactions(rows)
    return {"accepted": len(batch.transactions), "stored": saved}
