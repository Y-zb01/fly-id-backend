"""图片文件保存服务"""

import os
import secrets
import string
import logging
from datetime import datetime
from typing import Optional

from fastapi import UploadFile

from config import UPLOAD_DIR, ALLOWED_CONTENT_TYPES, MAX_UPLOAD_SIZE

logger = logging.getLogger(__name__)


def _random_suffix(length: int = 6) -> str:
    """生成随机字符串作为文件名后缀"""
    return "".join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(length))


def validate_upload(file: UploadFile) -> None:
    """
    校验上传文件的类型和大小。

    Raises:
        ValueError: 文件类型不支持或大小超限。
    """
    # 校验 Content-Type
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise ValueError("不支持的文件格式，仅允许 JPEG 和 PNG 图片")

    # 校验文件大小（需先读取内容判断实际大小）
    # 文件大小校验放到 save_upload 中处理（FastAPI UploadFile 的 size 属性）


def save_upload(file: UploadFile) -> tuple[str, str]:
    """
    保存上传文件到 uploads/ 目录。

    Args:
        file: FastAPI 上传文件对象。

    Returns:
        (image_url, absolute_path): 相对访问路径和绝对存储路径。

    Raises:
        ValueError: 文件格式不支持或大小超限。
    """
    # 校验大小
    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > MAX_UPLOAD_SIZE:
        raise ValueError("文件大小超过 10MB 限制")

    # 生成目标文件名：YYYYMMDD_HHMMSS_随机6位.扩展名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ext = _get_extension(file.filename, file.content_type)
    filename = f"{timestamp}_{_random_suffix()}.{ext}"

    # 确保 uploads 目录存在
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # 写入文件
    abs_path = os.path.join(UPLOAD_DIR, filename)
    with open(abs_path, "wb") as f:
        f.write(file.file.read())

    image_url = f"/uploads/{filename}"
    return image_url, abs_path


def delete_file(image_url: str) -> None:
    """根据 image_url 删除对应的上传文件"""
    if not image_url:
        return
    filename = os.path.basename(image_url)
    abs_path = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(abs_path):
        os.remove(abs_path)
        logger.debug(f"文件已删除: {filename}")


def _get_extension(filename: Optional[str], content_type: str) -> str:
    """从文件名或 Content-Type 推断文件扩展名"""
    if filename and "." in filename:
        ext = filename.rsplit(".", 1)[-1].lower()
        if ext in ("jpg", "jpeg", "png"):
            return ext
    if content_type == "image/jpeg":
        return "jpg"
    if content_type == "image/png":
        return "png"
    return "jpg"
