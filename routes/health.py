"""GET /api/v1/health — 健康检查"""

from fastapi import APIRouter

from models.schemas import HealthResponse
from services.classifier import is_model_loaded
from config import MODEL_NAME

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check():
    """检查服务是否正常运行，模型是否已加载就绪。"""
    loaded = is_model_loaded()
    return HealthResponse(
        status="ok" if loaded else "degraded",
        model_loaded=loaded,
        model_name=MODEL_NAME,
    )
