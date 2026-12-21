"""Phương pháp 3: Canny + Hough Line + giao điểm. (tuỳ chọn)

Ảnh xám → Gaussian → Canny → HoughLines (các đường thẳng nhiều phiếu nhất, bỏ đường trùng)
→ ghép 2 cặp đường gần song song, hai cặp gần vuông góc → 4 giao điểm → tứ giác.
Góc là giao của hai cạnh kéo dài nên vẫn suy ra được khi góc giấy bị che.
"""
from itertools import combinations

import cv2
import numpy as np

from . import order_points
from .config import (CANNY_BLUR_KSIZE, CANNY_DILATE_KSIZE, HOUGH_CANNY_HIGH, HOUGH_CANNY_LOW,
                     HOUGH_MAX_LINES, HOUGH_THRESHOLD_RATIO, MIN_AREA_RATIO)
from .detect_canny import _angles_ok, _edge_support
from .utils import resize_long_side, to_gray, to_original

PARALLEL_MAX = np.radians(35)       # hai cạnh đối lệch nhau tối đa (do phối cảnh)
CROSS_MIN = np.radians(45)          # hai cặp cạnh kề phải cắt nhau đủ lớn


def _angle_diff(a: float, b: float) -> float:
    """Độ lệch hướng giữa hai đường thẳng (0 đến 90 độ, tính theo radian)."""
    d = abs(a - b) % np.pi
    return min(d, np.pi - d)


def _lines(edges: np.ndarray) -> list[tuple[float, float]]:
    """Các đường (rho, theta) nhiều phiếu nhất, đã bỏ những đường gần trùng nhau."""
    threshold = int(HOUGH_THRESHOLD_RATIO * min(edges.shape))
    found = cv2.HoughLines(edges, 1, np.pi / 180, threshold)
    kept: list[tuple[float, float]] = []
    if found is None:
        return kept
    for rho, theta in found[:, 0]:  # OpenCV trả về theo số phiếu giảm dần
        if rho < 0:  # đưa về rho >= 0 để so hai đường gần dọc
            rho, theta = -rho, theta - np.pi
        if all(abs(rho - r) > 20 or _angle_diff(theta, t) > np.radians(8) for r, t in kept):
            kept.append((float(rho), float(theta)))
        if len(kept) == HOUGH_MAX_LINES:
            break
    return kept


def _intersect(a: tuple[float, float], b: tuple[float, float]) -> np.ndarray | None:
    matrix = np.array([[np.cos(a[1]), np.sin(a[1])], [np.cos(b[1]), np.sin(b[1])]])
    if abs(np.linalg.det(matrix)) < 1e-6:
        return None
    return np.linalg.solve(matrix, np.array([a[0], b[0]]))


def detect(image: np.ndarray) -> np.ndarray | None:
    """Tìm 4 góc tài liệu bằng giao điểm các đường Hough, trả về toạ độ ảnh gốc."""
    if image is None or image.size == 0:
        return None

    small, scale = resize_long_side(image)
    h, w = small.shape[:2]
    blurred = cv2.GaussianBlur(to_gray(small), CANNY_BLUR_KSIZE, 0)
    edges = cv2.Canny(blurred, HOUGH_CANNY_LOW, HOUGH_CANNY_HIGH)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (CANNY_DILATE_KSIZE, CANNY_DILATE_KSIZE))
    thick = cv2.dilate(edges, kernel)

    lines = _lines(edges)
    pairs = [(a, b) for a, b in combinations(lines, 2) if _angle_diff(a[1], b[1]) <= PARALLEL_MAX]
    best, best_score = None, 0.0
    for (a, b), (c, d) in combinations(pairs, 2):
        if min(_angle_diff(x[1], y[1]) for x in (a, b) for y in (c, d)) < CROSS_MIN:
            continue
        points = [_intersect(a, c), _intersect(c, b), _intersect(b, d), _intersect(d, a)]
        if any(p is None for p in points):
            continue
        quad = np.array(points, dtype=np.float32)
        # cho phép góc lệch ra ngoài khung một chút (suy ra từ cạnh kéo dài)
        if (quad < -0.05 * max(h, w)).any() or (quad > np.array([w, h]) + 0.05 * max(h, w)).any():
            continue
        if not cv2.isContourConvex(quad) or not _angles_ok(quad):
            continue
        area = cv2.contourArea(quad) / (h * w)
        if area < MIN_AREA_RATIO:
            continue
        score = _edge_support(quad, thick) * np.sqrt(area)
        if score > best_score:
            best, best_score = quad, score

    return None if best is None else order_points(to_original(best, scale))
