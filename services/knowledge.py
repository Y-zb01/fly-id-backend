"""物种知识查询服务"""
import logging
from typing import Optional, List
from data.species_knowledge import SPECIES_KNOWLEDGE, SCIENTIFIC_TO_CHINESE, get_all_species as list_all

logger = logging.getLogger(__name__)


def get_knowledge(species_name: str) -> Optional[dict]:
    """查询指定物种的知识信息。支持中文名和学名。"""
    # 直接中文名查找
    info = SPECIES_KNOWLEDGE.get(species_name)
    if info is not None and info.get("description"):
        return info

    # 学名 → 中文名转换查找
    chinese_name = SCIENTIFIC_TO_CHINESE.get(species_name)
    if chinese_name:
        info = SPECIES_KNOWLEDGE.get(chinese_name)
        if info is not None and info.get("description"):
            return info

    logger.debug(f"未找到物种知识: {species_name}")
    return None


def get_all_species() -> List[str]:
    """返回所有已知物种名称列表（学名）"""
    return list_all()


def search_species(query: str) -> List[dict]:
    """模糊搜索物种（匹配中文名、学名、别名）"""
    results = []
    q = query.lower().strip()
    for name, info in SPECIES_KNOWLEDGE.items():
        if name == "未识别到实蝇":
            continue
        if q in name.lower() or q in info["scientific_name"].lower():
            results.append({"species_name": name, **info})
            continue
        for alias in info.get("common_names", []):
            if q in alias.lower():
                results.append({"species_name": name, **info})
                break
    return results
