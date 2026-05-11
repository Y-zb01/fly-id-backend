"""POST /api/v1/recognize — 图片上传与识别"""
import os
import logging
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException

from config import ALLOWED_CONTENT_TYPES, MAX_UPLOAD_SIZE
from database import get_connection
from models.schemas import RecognizeResponse
from services.classifier import predict
from services.storage import validate_upload, save_upload
from services.thumbnail import generate_thumbnail
from services.knowledge import get_knowledge, SCIENTIFIC_TO_CHINESE

logger = logging.getLogger(__name__)
router = APIRouter(tags=["recognize"])


@router.post("/recognize", response_model=RecognizeResponse)
async def recognize_image(image: UploadFile = File(...)):
    """上传实蝇图片，返回识别结果。支持 JPEG 和 PNG，最大 10MB。"""

    # 1. 校验文件类型
    try:
        validate_upload(image)
    except ValueError as e:
        raise HTTPException(status_code=415, detail=str(e))

    # 2. 校验并保存文件
    try:
        image_url, abs_path = save_upload(image)
    except ValueError as e:
        msg = str(e)
        if "10MB" in msg:
            raise HTTPException(status_code=413, detail=msg)
        raise HTTPException(status_code=415, detail=msg)

    # 3. 生成缩略图
    thumbnail_url = generate_thumbnail(abs_path) or None

    # 4. 执行推理
    try:
        result = predict(abs_path)
        species = result["species"]
        confidence = result["confidence"]
    except RuntimeError:
        if os.path.exists(abs_path):
            os.remove(abs_path)
        raise HTTPException(status_code=500, detail="模型推理失败，请稍后重试")

    # 5. 查询物种知识（模型输出英文名，需转中文名匹配知识库）
    scientific_name = None
    threat_level = None
    if species != "未识别到实蝇":
        chinese_name = SCIENTIFIC_TO_CHINESE.get(species, species)
        info = get_knowledge(chinese_name)
        if info:
            scientific_name = info.get("scientific_name")
            threat_level = info.get("threat_level")

    # 6. 写入数据库
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO recognitions (species, confidence, image_path, thumbnail_path, scientific_name, threat_level) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (species, confidence, image_url, thumbnail_url, scientific_name, threat_level),
        )
        record_id = cursor.lastrowid
        conn.commit()

        row = conn.execute(
            "SELECT id, species, confidence, image_path, thumbnail_path, scientific_name, threat_level, created_at "
            "FROM recognitions WHERE id = ?",
            (record_id,),
        ).fetchone()
    finally:
        conn.close()

    logger.info(f"识别完成: id={record_id}, species={species}, confidence={confidence:.4f}")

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
