"""Phương pháp 1: Canny + Contour + approxPolyDP. (T04)

Ảnh xám → Gaussian → Canny → giãn mép → contour → bao lồi → approxPolyDP còn 4 đỉnh.
Trong các tứ giác hợp lệ, chọn cái có cạnh trùng mép ảnh nhiều nhất và đủ lớn, không chỉ lấy
cái lớn nhất (cái lớn nhất hay là đường ron sàn, mép bàn).
"""
import cv2
import numpy as np

from . import order_points
from .config import (APPROX_EPS_RATIO, CANNY_BLUR_KSIZE, CANNY_DILATE_KSIZE, CANNY_HIGH,
                     CANNY_LOW, MIN_AREA_RATIO, QUAD_MAX_ANGLE, QUAD_MIN_ANGLE)
from .utils import resize_long_side, to_gray, to_original


def _angles_ok(quad: np.ndarray) -> bool:
    """Mọi góc trong của tứ giác nằm trong khoảng cho phép (loại hình quá dẹt, méo)."""
    for i in range(4):
        u, v = quad[i - 1] - quad[i], quad[(i + 1) % 4] - quad[i]
        cos = float(u @ v) / (float(np.linalg.norm(u) * np.linalg.norm(v)) + 1e-6)
        if not QUAD_MIN_ANGLE <= np.degrees(np.arccos(np.clip(cos, -1, 1))) <= QUAD_MAX_ANGLE:
            return False
    return True


def _edge_support(quad: np.ndarray, edges: np.ndarray) -> float:
    """Tỉ lệ điểm trên 4 cạnh nằm trên mép ảnh (0 đến 1)."""
    points = np.vstack([np.linspace(quad[i], quad[(i + 1) % 4], 100) for i in range(4)]).astype(int)
    x = np.clip(points[:, 0], 0, edges.shape[1] - 1)
    y = np.clip(points[:, 1], 0, edges.shape[0] - 1)
    return float((edges[y, x] > 0).mean())


def detect(image: np.ndarray) -> np.ndarray | None:
    """Tìm 4 góc tài liệu bằng Canny + Contour + approxPolyDP, trả về toạ độ ảnh gốc."""
    if image is None or image.size == 0:
        return None

    small, scale = resize_long_side(image)
    blurred = cv2.GaussianBlur(to_gray(small), CANNY_BLUR_KSIZE, 0)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (CANNY_DILATE_KSIZE, CANNY_DILATE_KSIZE))
    edges = cv2.dilate(cv2.Canny(blurred, CANNY_LOW, CANNY_HIGH), kernel)

    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    image_area = small.shape[0] * small.shape[1]
    best, best_score = None, 0.0
    for contour in contours:
        hull = cv2.convexHull(contour)  # mép giấy còn hở vẫn cho ra một vùng kín
        area = cv2.contourArea(hull)
        if area < MIN_AREA_RATIO * image_area:
            continue
        approx = cv2.approxPolyDP(hull, APPROX_EPS_RATIO * cv2.arcLength(hull, True), True)
        if len(approx) != 4 or not cv2.isContourConvex(approx):
            continue
        quad = approx.reshape(4, 2).astype(np.float32)
        if not _angles_ok(quad):
            continue
        score = _edge_support(quad, edges) * np.sqrt(area / image_area)
        if score > best_score:
            best, best_score = quad, score

    return None if best is None else order_points(to_original(best, scale))
