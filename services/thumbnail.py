"""缩略图生成服务"""
import os
import logging
from PIL import Image
from config import UPLOAD_DIR

logger = logging.getLogger(__name__)

THUMBNAIL_DIR = os.path.join(UPLOAD_DIR, "thumbnails")
THUMBNAIL_SIZE = (200, 200)


def generate_thumbnail(abs_image_path: str) -> str:
    """生成缩略图，返回相对路径如 /uploads/thumbnails/xxx_thumb.jpg"""
    os.makedirs(THUMBNAIL_DIR, exist_ok=True)

    base = os.path.basename(abs_image_path)
    name, _ = os.path.splitext(base)
    thumb_name = f"{name}_thumb.jpg"
    thumb_abs = os.path.join(THUMBNAIL_DIR, thumb_name)

    try:
        img = Image.open(abs_image_path)
        img.thumbnail(THUMBNAIL_SIZE, Image.LANCZOS)
        img.convert("RGB").save(thumb_abs, "JPEG", quality=80)
        logger.debug(f"缩略图已生成: {thumb_name}")
        return f"/uploads/thumbnails/{thumb_name}"
    except Exception as e:
        logger.warning(f"缩略图生成失败: {e}")
        return ""


def delete_thumbnail(image_url: str) -> None:
    """根据 image_url 删除对应的缩略图文件"""
    if not image_url:
        return
    filename = os.path.basename(image_url)
    name, _ = os.path.splitext(filename)
    thumb_name = f"{name}_thumb.jpg"
    thumb_abs = os.path.join(THUMBNAIL_DIR, thumb_name)
    if os.path.exists(thumb_abs):
        os.remove(thumb_abs)
        logger.debug(f"缩略图已删除: {thumb_name}")
