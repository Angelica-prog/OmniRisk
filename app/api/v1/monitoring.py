from fastapi import APIRouter
from app.schemas.drift import DriftRequest
from app.engine.drift_detector import compare_distributions

router = APIRouter()

@router.post("/monitoring/drift")
def drift(request: DriftRequest):
    return {"feature_name": request.feature_name, **compare_distributions(request.reference, request.current)}
