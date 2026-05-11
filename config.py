"""全局配置"""

import os

# 项目根目录（backend/ 目录）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 模型文件绝对路径
MODEL_PATH = os.environ.get("MODEL_PATH", os.path.join(BASE_DIR, "best-fly.pt"))
MODEL_NAME = os.path.basename(MODEL_PATH)

# SQLite 数据库路径
DATABASE_PATH = os.path.join(BASE_DIR, "fly.db")

# 上传文件存储目录
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

# 允许的图片类型
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}

# 上传文件大小限制（字节）
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10MB

# 分页默认值
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 50

# 缩略图配置
THUMBNAIL_DIR = "thumbnails"
THUMBNAIL_SIZE = (200, 200)

# 日志级别
LOG_LEVEL = "INFO"

# 模型置信度阈值
CONFIDENCE_THRESHOLD = 0.5
