"""Hàm dùng chung cho mọi phương pháp: thu nhỏ ảnh để xử lý và đổi toạ độ về ảnh gốc."""
import cv2
import numpy as np

from .config import WORK_LONG_SIDE


def resize_long_side(image: np.ndarray, long_side: int = WORK_LONG_SIDE) -> tuple[np.ndarray, float]:
    """Thu nhỏ để cạnh dài = long_side (không phóng to). Trả về (ảnh, tỉ lệ = gốc / nhỏ)."""
    h, w = image.shape[:2]
    if max(h, w) <= long_side:
        return image, 1.0
    s = long_side / max(h, w)
    small = cv2.resize(image, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    return small, max(h, w) / max(small.shape[:2])


def to_original(points: np.ndarray, scale: float) -> np.ndarray:
    """Nhân toạ độ từ ảnh đã thu nhỏ về ảnh gốc."""
    return (np.asarray(points, dtype=np.float32).reshape(-1, 2) * scale).astype(np.float32)


def to_gray(image: np.ndarray) -> np.ndarray:
    """BGR → xám; ảnh đã xám thì giữ nguyên."""
    return image if image.ndim == 2 else cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
