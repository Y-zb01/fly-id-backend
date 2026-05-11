"""后端单元测试 & API 集成测试

运行方式：
    cd backend && python3 -m pytest tests/ -v
"""

import os, sys, io, tempfile
import pytest

# 确保 backend 目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx
from fastapi import UploadFile

# ═══════════════════════════════════════════════════════════════
# 纯函数单元测试
# ═══════════════════════════════════════════════════════════════


class TestKnowledgeService:
    """物种知识库查询服务"""

    def test_get_knowledge_by_chinese_name(self):
        from services.knowledge import get_knowledge
        info = get_knowledge("瓜实蝇")
        assert info is not None
        assert info["scientific_name"] == "Bactrocera cucurbitae"
        assert info["threat_level"] == "high"
        assert "瓜实蝇" in info["common_names"] or "葫芦实蝇" in str(info["common_names"])

    def test_get_knowledge_by_scientific_name(self):
        from services.knowledge import get_knowledge
        info = get_knowledge("Bactrocera dorsalis")
        assert info is not None
        assert info["scientific_name"] == "Bactrocera dorsalis"
        assert info["threat_level"] == "high"

    def test_get_knowledge_unknown_species(self):
        from services.knowledge import get_knowledge
        info = get_knowledge("不存在")
        assert info is None

    def test_get_knowledge_unrecognized(self):
        from services.knowledge import get_knowledge
        # "未识别到实蝇" 没有描述信息，get_knowledge 返回 None（设计如此）
        info = get_knowledge("未识别到实蝇")
        assert info is None

    def test_get_all_species(self):
        from services.knowledge import get_all_species
        species = get_all_species()
        assert len(species) >= 6
        assert "瓜实蝇" in species
        assert "橘小实蝇" in species

    def test_search_species(self):
        from services.knowledge import search_species
        results = search_species("瓜")
        assert len(results) > 0
        assert any("瓜实蝇" in r["species_name"] for r in results)

    def test_scientific_to_chinese_mapping(self):
        from data.species_knowledge import SCIENTIFIC_TO_CHINESE
        assert SCIENTIFIC_TO_CHINESE["Bactrocera cucurbitae"] == "瓜实蝇"
        assert SCIENTIFIC_TO_CHINESE["Bactrocera dorsalis"] == "橘小实蝇"
        assert SCIENTIFIC_TO_CHINESE["Bactrocera minax"] == "柑橘大实蝇"
        assert SCIENTIFIC_TO_CHINESE["Dacus trimacula"] == "三点实蝇"
        assert len(SCIENTIFIC_TO_CHINESE) >= 6


class TestStorageValidation:
    """文件上传校验逻辑"""

    def test_allowed_content_types(self):
        from config import ALLOWED_CONTENT_TYPES
        assert "image/jpeg" in ALLOWED_CONTENT_TYPES
        assert "image/png" in ALLOWED_CONTENT_TYPES

    def test_max_upload_size(self):
        from config import MAX_UPLOAD_SIZE
        assert MAX_UPLOAD_SIZE == 10 * 1024 * 1024

    def test_extension_detection_jpg_from_filename(self):
        from services.storage import _get_extension
        assert _get_extension("photo.jpg", "image/jpeg") == "jpg"

    def test_extension_detection_png_from_content_type(self):
        from services.storage import _get_extension
        assert _get_extension(None, "image/png") == "png"

    def test_extension_fallback_to_jpg(self):
        from services.storage import _get_extension
        assert _get_extension("file.xyz", "application/octet-stream") == "jpg"


class TestConfig:
    """配置模块"""

    def test_model_path_exists(self):
        from config import MODEL_PATH
        assert os.path.exists(MODEL_PATH), f"模型文件不存在: {MODEL_PATH}"

    def test_upload_dir_exists(self):
        from config import UPLOAD_DIR
        assert os.path.exists(UPLOAD_DIR)

    def test_default_page_size(self):
        from config import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
        assert DEFAULT_PAGE_SIZE <= MAX_PAGE_SIZE
        assert DEFAULT_PAGE_SIZE == 20


# ═══════════════════════════════════════════════════════════════
# API 集成测试（需要后端已启动在 localhost:8000）
# ═══════════════════════════════════════════════════════════════

BASE_URL = "http://localhost:8000"


def _api_client():
    return httpx.Client(base_url=BASE_URL, timeout=30)


class TestHealthEndpoint:
    """GET /api/v1/health"""

    def test_health_returns_ok(self):
        with _api_client() as client:
            resp = client.get("/api/v1/health")
            assert resp.status_code == 200
            data = resp.json()
            assert data["status"] == "ok"
            assert data["model_loaded"] is True
            assert "best-fly" in data["model_name"]

    def test_health_response_time(self):
        with _api_client() as client:
            import time
            start = time.time()
            resp = client.get("/api/v1/health")
            elapsed = time.time() - start
            assert resp.status_code == 200
            assert elapsed < 3, f"Health check 太慢: {elapsed:.1f}s"


class TestRecognizeEndpoint:
    """POST /api/v1/recognize"""

    def _get_test_image(self, species_key="cucurbitae"):
        """从自有测试数据集中找一张图片"""
        base = "/Users/yin/Desktop/shiying/test-dataset"
        mapping = {
            "cucurbitae": "Bactrocera cucurbitae（瓜实蝇）",
            "dorsalis": "Bactrocera dorsalis（橘小实蝇）",
            "minax": "Bactrocera minax（柑橘大实蝇）",
            "tau": "Bactrocera tau（南亚实蝇）",
        }
        folder = mapping.get(species_key, mapping["cucurbitae"])
        folder_path = os.path.join(base, folder)
        files = os.listdir(folder_path)
        return os.path.join(folder_path, files[0]), files[0]

    def test_recognize_cucurbitae(self):
        img_path, fname = self._get_test_image("cucurbitae")
        with _api_client() as client:
            with open(img_path, "rb") as f:
                resp = client.post(
                    "/api/v1/recognize",
                    files={"image": (fname, f, "image/jpeg")},
                )
            assert resp.status_code == 200, resp.text
            data = resp.json()
            assert data["species"] == "Bactrocera cucurbitae"
            assert data["confidence"] > 0.5
            # Fixed: knowledge base lookup now works
            assert data["scientific_name"] == "Bactrocera cucurbitae"
            assert data["threat_level"] == "high"

    def test_recognize_dorsalis(self):
        img_path, fname = self._get_test_image("dorsalis")
        with _api_client() as client:
            with open(img_path, "rb") as f:
                resp = client.post(
                    "/api/v1/recognize",
                    files={"image": (fname, f, "image/jpeg")},
                )
            assert resp.status_code == 200, resp.text
            data = resp.json()
            assert data["species"] == "Bactrocera dorsalis"
            assert data["scientific_name"] == "Bactrocera dorsalis"
            assert data["threat_level"] == "high"

    def test_recognize_returns_id_and_created_at(self):
        img_path, fname = self._get_test_image("cucurbitae")
        with _api_client() as client:
            with open(img_path, "rb") as f:
                resp = client.post(
                    "/api/v1/recognize",
                    files={"image": (fname, f, "image/jpeg")},
                )
            data = resp.json()
            assert "id" in data
            assert data["id"] > 0
            assert "created_at" in data

    def test_recognize_rejects_invalid_file_type(self):
        with _api_client() as client:
            fake = io.BytesIO(b"not an image")
            resp = client.post(
                "/api/v1/recognize",
                files={"image": ("test.txt", fake, "text/plain")},
            )
            assert resp.status_code == 415

    def test_recognize_missing_image_field(self):
        with _api_client() as client:
            resp = client.post("/api/v1/recognize")
            assert resp.status_code == 422  # FastAPI 参数校验：缺少必填字段


class TestHistoryEndpoint:
    """GET /api/v1/history"""

    def test_history_returns_paginated_dict(self):
        with _api_client() as client:
            resp = client.get("/api/v1/history")
            assert resp.status_code == 200
            data = resp.json()
            assert isinstance(data, dict)
            assert "items" in data
            assert "total" in data
            assert "page" in data
            assert isinstance(data["items"], list)

    def test_history_pagination(self):
        with _api_client() as client:
            resp = client.get("/api/v1/history", params={"page_size": 3})
            assert resp.status_code == 200
            data = resp.json()
            assert len(data["items"]) <= 3


class TestStatisticsEndpoint:
    """GET /api/v1/statistics"""

    def test_statistics_returns_counts(self):
        with _api_client() as client:
            resp = client.get("/api/v1/statistics")
            assert resp.status_code == 200
            data = resp.json()
            assert "total_records" in data
            assert "species_distribution" in data


class TestKnowledgeEndpoint:
    """GET /api/v1/species"""

    def test_species_list(self):
        with _api_client() as client:
            resp = client.get("/api/v1/species")
            assert resp.status_code == 200
            data = resp.json()
            assert isinstance(data, list)
            assert len(data) >= 6
            assert "瓜实蝇" in data

    def test_species_detail(self):
        with _api_client() as client:
            resp = client.get("/api/v1/species/瓜实蝇")
            assert resp.status_code == 200
            data = resp.json()
            assert data["scientific_name"] == "Bactrocera cucurbitae"
            assert data["threat_level"] == "high"
