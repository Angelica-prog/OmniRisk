from fastapi import APIRouter
from app.api.v1 import ingestion, scoring, monitoring

router = APIRouter()
router.include_router(ingestion.router, prefix="/api/v1", tags=["ingestion"])
router.include_router(scoring.router, prefix="/api/v1", tags=["risk scoring"])
router.include_router(monitoring.router, prefix="/api/v1", tags=["monitoring"])
