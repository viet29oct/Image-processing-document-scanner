"""Phương pháp 2: Otsu/Adaptive threshold + Morphology + Convex Hull. (T06)

Ảnh xám → Gaussian → nhị phân hoá (giấy sáng = trắng) → closing nối vùng → contour ngoài →
bao lồi → approxPolyDP (tăng dần epsilon đến khi còn 4 đỉnh) → tứ giác.
Chọn vùng lớn nhất và đặc nhất (diện tích contour / diện tích bao lồi).
"""
import cv2
import numpy as np

from . import order_points
from .config import (MIN_AREA_RATIO, THRESH_ADAPTIVE_BLOCK, THRESH_ADAPTIVE_C,
                     THRESH_BLUR_KSIZE, THRESH_CLOSE_KSIZE)
from .utils import resize_long_side, to_gray, to_original


def _binarize(gray: np.ndarray, mode: str) -> np.ndarray:
    if mode == "otsu":
        return cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    if mode == "adaptive":
        return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY,
                                     THRESH_ADAPTIVE_BLOCK, THRESH_ADAPTIVE_C)
    raise ValueError(f"mode phải là 'otsu' hoặc 'adaptive', nhận '{mode}'")


def _to_quad(hull: np.ndarray) -> np.ndarray | None:
    """Tăng dần epsilon cho đến khi bao lồi còn đúng 4 đỉnh."""
    perimeter = cv2.arcLength(hull, True)
    for eps in np.arange(0.01, 0.081, 0.01):
        approx = cv2.approxPolyDP(hull, eps * perimeter, True)
        if len(approx) == 4:
            return approx.reshape(4, 2).astype(np.float32)
        if len(approx) < 4:
            return None
    return None


def detect(image: np.ndarray, mode: str = "adaptive") -> np.ndarray | None:
    """Tìm 4 góc tài liệu bằng threshold + morphology + convex hull, trả về toạ độ ảnh gốc."""
    if image is None or image.size == 0:
        return None

    small, scale = resize_long_side(image)
    gray = cv2.GaussianBlur(to_gray(small), THRESH_BLUR_KSIZE, 0)
    mask = _binarize(gray, mode)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (THRESH_CLOSE_KSIZE, THRESH_CLOSE_KSIZE))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    image_area = small.shape[0] * small.shape[1]
    best, best_score = None, 0.0
    for contour in contours:
        hull = cv2.convexHull(contour)
        hull_area = cv2.contourArea(hull)
        if hull_area < MIN_AREA_RATIO * image_area:
            continue
        quad = _to_quad(hull)
        if quad is None:
            continue
        score = cv2.contourArea(contour) / hull_area * np.sqrt(hull_area / image_area)
        if score > best_score:
            best, best_score = quad, score

    return None if best is None else order_points(to_original(best, scale))


def detect_otsu(image: np.ndarray) -> np.ndarray | None:
    """PP2 với ngưỡng Otsu (một ngưỡng toàn ảnh), để so với Adaptive."""
    return detect(image, "otsu")
