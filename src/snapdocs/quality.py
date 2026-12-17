"""Cảnh báo chất lượng ảnh chụp: mờ, quá xa, quá nghiêng, góc sát mép. (T09)

Ngưỡng ở config.py, đo từ ảnh thật (docs/DECISIONS.md).
"""
import cv2
import numpy as np

from . import order_points
from .config import BLUR_VAR_MIN, DOC_AREA_MIN, EDGE_MARGIN, SKEW_RATIO_MIN
from .utils import resize_long_side, to_gray


def _sharpness(image: np.ndarray, corners: np.ndarray | None) -> float:
    """Phương sai Laplacian trong vùng tài liệu, ảnh thu về cạnh dài 800 để không phụ thuộc độ phân giải."""
    small, scale = resize_long_side(image)
    gray = to_gray(small)
    h, w = gray.shape[:2]
    if corners is not None:
        pts = np.asarray(corners, np.float32).reshape(-1, 2) / scale
        x0 = int(np.clip(pts[:, 0].min(), 0, w))
        y0 = int(np.clip(pts[:, 1].min(), 0, h))
        x1 = int(np.clip(pts[:, 0].max(), 0, w))
        y1 = int(np.clip(pts[:, 1].max(), 0, h))
        if x1 - x0 > 8 and y1 - y0 > 8:
            gray = gray[y0:y1, x0:x1]
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def check(image: np.ndarray, corners: np.ndarray | None) -> list[str]:
    """Trả về danh sách cảnh báo (rỗng nếu ảnh ổn)."""
    warnings: list[str] = []
    if image is None or image.size == 0:
        return ["Ảnh rỗng"]
    h, w = image.shape[:2]

    if _sharpness(image, corners) < BLUR_VAR_MIN:
        warnings.append("Ảnh bị mờ, hãy giữ chắc tay hoặc chụp lại")

    if corners is None:
        warnings.append("Không tìm thấy 4 góc, thử phương pháp khác hoặc chụp lại trên nền tương phản")
        return warnings

    pts = order_points(np.asarray(corners, np.float32).reshape(4, 2))
    if cv2.contourArea(pts) / (h * w) < DOC_AREA_MIN:
        warnings.append("Tài liệu quá nhỏ trong khung, hãy lại gần hơn")

    edges = [float(np.linalg.norm(pts[i] - pts[(i + 1) % 4])) for i in range(4)]
    max_h = max(edges[0], edges[2])
    max_v = max(edges[1], edges[3])
    ratio = min(
        min(edges[0], edges[2]) / max_h if max_h > 0 else 0.0,
        min(edges[1], edges[3]) / max_v if max_v > 0 else 0.0,
    )
    if ratio < SKEW_RATIO_MIN:
        warnings.append("Chụp quá nghiêng, hãy chụp thẳng góc hơn")

    mx, my = EDGE_MARGIN * w, EDGE_MARGIN * h
    if ((pts[:, 0] < mx) | (pts[:, 0] > w - mx) | (pts[:, 1] < my) | (pts[:, 1] > h - my)).any():
        warnings.append("Có góc sát mép hoặc ngoài khung, có thể mất một phần tài liệu")
    return warnings
