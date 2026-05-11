"""历史记录查询与删除"""
import math
import os
import logging
from fastapi import APIRouter, Query, HTTPException

from config import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE, UPLOAD_DIR
from database import get_connection
from models.schemas import HistoryResponse, HistoryItem, RecognizeResponse, DeleteResponse
from services.storage import delete_file
from services.thumbnail import delete_thumbnail

logger = logging.getLogger(__name__)
router = APIRouter(tags=["history"])


def _row_to_history_item(row) -> HistoryItem:
    """将数据库行转为 HistoryItem"""
    return HistoryItem(
        id=row["id"],
        species=row["species"],
        confidence=row["confidence"],
        image_url=row["image_path"],
        thumbnail_url=row["thumbnail_path"],
        created_at=row["created_at"],
    )


def _row_to_recognize_response(row) -> RecognizeResponse:
    """将数据库行转为 RecognizeResponse"""
    return RecognizeResponse(
        id=row["id"],
        species=row["species"],
        confidence=row["confidence"],
        image_url=row["image_path"],
        thumbnail_url=row["thumbnail_path"],
        scientific_name=row["scientific_name"],
        threat_level=row["threat_level"],
        created_at=row["created_at"],
    )


@router.get("/history", response_model=HistoryResponse)
def get_history(
    page: int = Query(default=1, ge=1, description="页码，从 1 开始"),
    page_size: int = Query(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="每页条数，最大 50"),
):
    """获取识别历史记录，按时间倒序排列，支持分页。"""
    conn = get_connection()
    try:
        total = conn.execute("SELECT COUNT(*) FROM recognitions").fetchone()[0]

        offset = (page - 1) * page_size
        rows = conn.execute(
            "SELECT id, species, confidence, image_path, thumbnail_path, scientific_name, threat_level, created_at "
            "FROM recognitions ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (page_size, offset),
        ).fetchall()

        items = [_row_to_history_item(r) for r in rows]
        total_pages = max(1, math.ceil(total / page_size))

        return HistoryResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )
    finally:
        conn.close()


@router.get("/recognize/{record_id}", response_model=RecognizeResponse)
def get_recognize_detail(record_id: int):
    """根据 ID 获取单条识别记录的详细信息。"""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, species, confidence, image_path, thumbnail_path, scientific_name, threat_level, created_at "
            "FROM recognitions WHERE id = ?",
            (record_id,),
        ).fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="识别记录不存在")

        return _row_to_recognize_response(row)
    finally:
        conn.close()


@router.delete("/recognize/{record_id}", response_model=DeleteResponse)
def delete_recognize_record(record_id: int):
    """删除识别记录及其关联的图片文件。"""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT image_path, thumbnail_path FROM recognitions WHERE id = ?",
            (record_id,),
        ).fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="识别记录不存在")

        # 删除关联文件
        delete_file(row["image_path"])
        delete_thumbnail(row["image_path"])

        # 删除数据库记录
        conn.execute("DELETE FROM recognitions WHERE id = ?", (record_id,))
        conn.commit()

        logger.info(f"记录已删除: id={record_id}")

        return DeleteResponse(id=record_id, deleted=True, message="记录已删除")
    finally:
        conn.close()
