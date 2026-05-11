"""PyTorch 模型加载与推理逻辑"""
import logging
from typing import Optional, List
from ultralytics import YOLO

from config import MODEL_PATH, MODEL_NAME

logger = logging.getLogger(__name__)

_classifier: Optional[YOLO] = None
_load_error: Optional[str] = None


def _load_model() -> Optional[YOLO]:
    """加载 YOLO 模型，返回模型对象或 None"""
    try:
        logger.info(f"正在加载模型：{MODEL_PATH}")
        model = YOLO(MODEL_PATH)
        logger.info("模型加载成功")
        return model
    except FileNotFoundError:
        logger.error(f"模型文件不存在：{MODEL_PATH}")
        return None
    except Exception as e:
        logger.error(f"模型加载异常：{e}")
        return None


def get_classifier() -> Optional[YOLO]:
    """获取全局模型实例（首次调用时自动加载）"""
    global _classifier, _load_error
    if _classifier is None and _load_error is None:
        _classifier = _load_model()
        if _classifier is None:
            _load_error = "模型加载失败，检查 best8.pt 文件路径是否正确"
    return _classifier


def is_model_loaded() -> bool:
    """返回模型是否加载成功"""
    return get_classifier() is not None


def predict(image_path: str) -> dict:
    """对指定图片路径执行推理，返回 Top-1 结果"""
    model = get_classifier()
    if model is None:
        raise RuntimeError("模型未加载，无法执行推理")

    try:
        import time
        start = time.time()
        results = model.predict(image_path, verbose=False)
        elapsed = (time.time() - start) * 1000

        if not results or len(results) == 0:
            return {"species": "未识别到实蝇", "confidence": 0.0}

        result = results[0]

        # 分类模型：取最高置信度的类别
        if hasattr(result, "probs") and result.probs is not None:
            top1_idx = result.probs.top1
            confidence = float(result.probs.top1conf)
            species = result.names[top1_idx] if result.names else f"class_{top1_idx}"
            logger.info(f"推理完成: {species} ({confidence:.4f}), {elapsed:.0f}ms")
            return {"species": species, "confidence": round(confidence, 4)}

        # 检测模型：取置信度最高的检测框
        if hasattr(result, "boxes") and result.boxes is not None and len(result.boxes) > 0:
            best_idx = result.boxes.conf.argmax().item()
            confidence = float(result.boxes.conf[best_idx])
            cls_id = int(result.boxes.cls[best_idx])
            species = result.names[cls_id] if result.names else f"class_{cls_id}"
            logger.info(f"推理完成: {species} ({confidence:.4f}), {elapsed:.0f}ms")
            return {"species": species, "confidence": round(confidence, 4)}

        return {"species": "未识别到实蝇", "confidence": 0.0}

    except RuntimeError:
        raise
    except Exception as e:
        logger.error(f"推理过程异常：{e}")
        raise RuntimeError(f"模型推理失败: {str(e)}")


def predict_top_k(image_path: str, k: int = 3) -> List[dict]:
    """返回 Top-K 预测结果"""
    model = get_classifier()
    if model is None:
        raise RuntimeError("模型未加载，无法执行推理")

    try:
        results = model.predict(image_path, verbose=False)
        if not results or len(results) == 0:
            return []

        result = results[0]

        if hasattr(result, "probs") and result.probs is not None:
            top_indices = result.probs.topk(k)
            top_confs = result.probs.topkconf(k)
            return [
                {
                    "species": result.names[idx] if result.names else f"class_{idx}",
                    "confidence": round(float(conf), 4),
                }
                for idx, conf in zip(top_indices, top_confs)
            ]

        return []
    except Exception as e:
        logger.error(f"Top-K 推理异常：{e}")
        return []
