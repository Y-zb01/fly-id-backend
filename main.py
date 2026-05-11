"""FastAPI 应用入口"""
import os
import sys
import time
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import UPLOAD_DIR

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动时加载模型、初始化日志和数据库，关闭时释放资源"""
    from logging_config import setup_logging
    setup_logging()
    logger.info("=== 实蝇识别系统启动 ===")

    from services.classifier import get_classifier
    get_classifier()

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # 初始化数据库
    from init_db import init_db
    init_db()

    yield
    logger.info("=== 实蝇识别系统关闭 ===")


app = FastAPI(
    title="实蝇图片识别系统",
    description="上传实蝇图片，返回识别结果（种类、置信度、物种信息）",
    version="1.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# HTTP 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = (time.time() - start) * 1000
    logger.info(f"{request.method} {request.url.path} -> {response.status_code} ({duration:.0f}ms)")
    return response

# 静态文件
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# 注册路由
from routes.health import router as health_router
from routes.recognize import router as recognize_router
from routes.history import router as history_router
from routes.statistics import router as statistics_router
from routes.knowledge import router as knowledge_router

app.include_router(health_router, prefix="/api/v1")
app.include_router(recognize_router, prefix="/api/v1")
app.include_router(history_router, prefix="/api/v1")
app.include_router(statistics_router, prefix="/api/v1")
app.include_router(knowledge_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
