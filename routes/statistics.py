"""GET /api/v1/statistics — 统计面板"""
import logging
from fastapi import APIRouter, Query
from database import get_connection
from models.schemas import (
    StatisticsResponse,
    SpeciesCount,
    DailyCount,
    ConfidenceDistribution,
)

logger = logging.getLogger(__name__)
router = APIRouter(tags=["statistics"])


@router.get("/statistics", response_model=StatisticsResponse)
def get_statistics(
    days: int = Query(default=30, ge=1, le=365, description="统计最近 N 天"),
):
    """返回仪表盘统计数据：物种分布、每日趋势、置信度分布。"""
    conn = get_connection()
    try:
        # 总数
        total = conn.execute("SELECT COUNT(*) FROM recognitions").fetchone()[0]

        # 种类数
        total_species = conn.execute(
            "SELECT COUNT(DISTINCT species) FROM recognitions"
        ).fetchone()[0]

        # 近 7 天
        recent_7 = conn.execute(
            "SELECT COUNT(*) FROM recognitions WHERE created_at >= datetime('now', '-7 days')"
        ).fetchone()[0]

        # 物种分布
        dist_rows = conn.execute(
            "SELECT species, COUNT(*) as cnt, AVG(confidence) as avg_conf "
            "FROM recognitions GROUP BY species ORDER BY cnt DESC"
        ).fetchall()

        total_count = sum(r["cnt"] for r in dist_rows) or 1
        species_dist = [
            SpeciesCount(
                species=r["species"],
                count=r["cnt"],
                percentage=round(r["cnt"] / total_count * 100, 1),
                avg_confidence=round(r["avg_conf"], 4) if r["avg_conf"] else 0,
            )
            for r in dist_rows
        ]

        # 每日趋势
        daily_rows = conn.execute(
            "SELECT DATE(created_at) as d, COUNT(*) as cnt "
            "FROM recognitions WHERE created_at >= datetime('now', ?) "
            "GROUP BY d ORDER BY d",
            (f"-{days} days",),
        ).fetchall()
        daily_counts = [DailyCount(date=r["d"], count=r["cnt"]) for r in daily_rows]

        # 置信度分布
        conf_high = conn.execute(
            "SELECT COUNT(*) FROM recognitions WHERE confidence >= 0.9"
        ).fetchone()[0]
        conf_medium = conn.execute(
            "SELECT COUNT(*) FROM recognitions WHERE confidence >= 0.7 AND confidence < 0.9"
        ).fetchone()[0]
        conf_low = conn.execute(
            "SELECT COUNT(*) FROM recognitions WHERE confidence < 0.7"
        ).fetchone()[0]

        conf_dist = ConfidenceDistribution(
            high=conf_high, medium=conf_medium, low=conf_low
        )

        # 最常见种类
        top = species_dist[0].species if species_dist else "—"

        return StatisticsResponse(
            total_records=total,
            total_species=total_species,
            period_days=days,
            species_distribution=species_dist,
            daily_counts=daily_counts,
            confidence_distribution=conf_dist,
            top_species=top,
            recent_7days_count=recent_7,
        )
    finally:
        conn.close()
