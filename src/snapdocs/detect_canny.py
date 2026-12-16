"""Phương pháp 1: Canny + Contour + approxPolyDP. (T04)"""
import cv2
import numpy as np

from . import order_points
from .config import (APPROX_EPS_RATIO, CANNY_BLUR_KSIZE, CANNY_DILATE_KSIZE, CANNY_HIGH,
                     CANNY_LOW, MIN_AREA_RATIO)
from .utils import resize_long_side, to_gray, to_original


def detect(image: np.ndarray) -> np.ndarray | None:
    """Tìm 4 góc tài liệu bằng Canny + Contour + approxPolyDP, trả về toạ độ ảnh gốc."""
    if image is None or image.size == 0:
        return None

    small, scale = resize_long_side(image)
    gray = to_gray(small)

    blurred = cv2.GaussianBlur(gray, CANNY_BLUR_KSIZE, 0)
    edges = cv2.Canny(blurred, CANNY_LOW, CANNY_HIGH)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (CANNY_DILATE_KSIZE, CANNY_DILATE_KSIZE))
    edges = cv2.dilate(edges, kernel)

    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    # Bao lồi: mép giấy còn hở vẫn cho ra một vùng kín.
    contours = sorted((cv2.convexHull(c) for c in contours), key=cv2.contourArea, reverse=True)

    min_area = MIN_AREA_RATIO * (small.shape[0] * small.shape[1])
    for contour in contours:
        if cv2.contourArea(contour) < min_area:
            break
        peri = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, APPROX_EPS_RATIO * peri, True)
        if len(approx) == 4 and cv2.isContourConvex(approx):
            quad = approx.reshape(4, 2).astype(np.float32)
            return order_points(to_original(quad, scale))

    return None
