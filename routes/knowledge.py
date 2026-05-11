"""GET /api/v1/species — 物种知识查询"""
import json
import logging
from fastapi import APIRouter, HTTPException
from database import get_connection
from models.schemas import SpeciesInfoResponse
from services.knowledge import get_knowledge as get_knowledge_from_memory
from services.knowledge import get_all_species, search_species

logger = logging.getLogger(__name__)
router = APIRouter(tags=["species"])


@router.get("/species")
def list_species():
    """列出所有已知实蝇种类名称"""
    return get_all_species()


@router.get("/species/{species_name}", response_model=SpeciesInfoResponse)
def get_species_info(species_name: str):
    """获取指定实蝇种类的详细信息"""
    # 优先从数据库查询，fallback 到代码知识库
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM species_info WHERE species_name = ?",
            (species_name,),
        ).fetchone()

        if row:
            return SpeciesInfoResponse(
                species_name=row["species_name"],
                scientific_name=row["scientific_name"],
                common_names=json.loads(row["common_names"]) if row["common_names"] else [],
                description=row["description"] or "",
                habitat=row["habitat"] or "",
                host_plants=row["host_plants"] or "",
                damage_symptoms=row["damage_symptoms"] or "",
                control_measures=row["control_measures"] or "",
                threat_level=row["threat_level"] or "medium",
            )
    finally:
        conn.close()

    # Fallback 到内存知识库
    info = get_knowledge_from_memory(species_name)
    if info is None:
        raise HTTPException(status_code=404, detail=f"未找到物种信息：{species_name}")

    return SpeciesInfoResponse(
        species_name=species_name,
        scientific_name=info.get("scientific_name", ""),
        common_names=info.get("common_names", []),
        description=info.get("description", ""),
        habitat=info.get("habitat", ""),
        host_plants=info.get("host_plants", ""),
        damage_symptoms=info.get("damage_symptoms", ""),
        control_measures=info.get("control_measures", ""),
        threat_level=info.get("threat_level", "medium"),
    )


@router.get("/species/search/{query}")
def search_species_by_name(query: str):
    """模糊搜索物种信息"""
    return search_species(query)
