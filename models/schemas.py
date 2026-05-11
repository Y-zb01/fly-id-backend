"""Pydantic 请求/响应模型"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class RecognizeResponse(BaseModel):
    """POST /api/v1/recognize 响应"""
    id: int
    species: str
    confidence: float
    image_url: str
    thumbnail_url: Optional[str] = None
    scientific_name: Optional[str] = None
    threat_level: Optional[str] = None
    created_at: str


class HistoryItem(BaseModel):
    """单条历史记录"""
    id: int
    species: str
    confidence: float
    image_url: str
    thumbnail_url: Optional[str] = None
    created_at: str


class HistoryResponse(BaseModel):
    """GET /api/v1/history 响应"""
    items: List[HistoryItem]
    total: int
    page: int
    page_size: int
    total_pages: int


class HealthResponse(BaseModel):
    """GET /api/v1/health 响应"""
    status: str  # "ok" or "degraded"
    model_loaded: bool
    model_name: str


class DeleteResponse(BaseModel):
    """DELETE /api/v1/recognize/{id} 响应"""
    id: int
    deleted: bool
    message: str


# ---- Species Knowledge ----

class SpeciesInfoResponse(BaseModel):
    """物种详细信息"""
    species_name: str
    scientific_name: str
    common_names: List[str] = []
    description: str = ""
    habitat: str = ""
    host_plants: str = ""
    damage_symptoms: str = ""
    control_measures: str = ""
    threat_level: str = "medium"


# ---- Statistics ----

class SpeciesCount(BaseModel):
    species: str
    count: int
    percentage: float
    avg_confidence: float


class DailyCount(BaseModel):
    date: str
    count: int


class ConfidenceDistribution(BaseModel):
    high: int    # >= 0.9
    medium: int  # 0.7-0.9
    low: int     # < 0.7


class StatisticsResponse(BaseModel):
    """GET /api/v1/statistics 响应"""
    total_records: int
    total_species: int
    period_days: int
    species_distribution: List[SpeciesCount]
    daily_counts: List[DailyCount]
    confidence_distribution: ConfidenceDistribution
    top_species: str
    recent_7days_count: int
