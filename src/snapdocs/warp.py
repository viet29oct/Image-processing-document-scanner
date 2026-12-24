"""Nắn phẳng tài liệu bằng biến đổi phối cảnh. (T05)"""
import cv2
import numpy as np

from . import order_points
from .config import WARP_FOCAL_RATIO, WARP_MAX_STRETCH


def page_aspect(rect: np.ndarray, image_shape: tuple[int, ...]) -> float | None:
    """Tỉ lệ rộng/cao thật của trang giấy, suy từ phép phối cảnh.

    Khi chụp nghiêng, cạnh ở xa bị co ngắn nên không so trực tiếp độ dài cạnh trên ảnh được.
    Ma trận H (hình vuông đơn vị -> 4 góc) có hai cột đầu là hướng của cạnh ngang và cạnh dọc;
    bỏ ảnh hưởng của tiêu cự thì tỉ số độ dài hai cột chính là rộng/cao của trang.
    Giả định: quang tâm ở giữa ảnh, tiêu cự = WARP_FOCAL_RATIO x cạnh dài. Trả None nếu suy biến.
    """
    h, w = image_shape[:2]
    # đưa gốc toạ độ về giữa ảnh, chia cho tiêu cự
    normalized = (np.asarray(rect, np.float64) - (w / 2, h / 2)) / (WARP_FOCAL_RATIO * max(h, w))
    unit = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], np.float32)
    matrix = cv2.getPerspectiveTransform(unit, normalized.astype(np.float32))
    across, down = np.linalg.norm(matrix[:, 0]), np.linalg.norm(matrix[:, 1])
    if not np.isfinite([across, down]).all() or min(across, down) < 1e-9:
        return None
    return float(across / down)


def _output_size(width: float, height: float, aspect: float | None) -> tuple[int, int]:
    """Giữ cạnh đo được, kéo dài cạnh bị co ngắn cho đúng tỉ lệ trang."""
    if aspect is not None:
        stretch = aspect * height / width
        if 1 / WARP_MAX_STRETCH <= stretch <= WARP_MAX_STRETCH:
            if stretch > 1:
                width = height * aspect
            else:
                height = width / aspect
    return int(round(width)), int(round(height))


def warp(image: np.ndarray, corners: np.ndarray) -> np.ndarray:
    """Nắn phẳng ảnh từ 4 góc (đã order_points); đầu ra giữ đúng tỉ lệ rộng/cao của trang giấy."""
    if image is None or image.size == 0:
        raise ValueError("Ảnh đầu vào rỗng")

    rect = order_points(corners)
    tl, tr, br, bl = rect

    width_top = float(np.linalg.norm(tr - tl))
    width_bottom = float(np.linalg.norm(br - bl))
    height_left = float(np.linalg.norm(bl - tl))
    height_right = float(np.linalg.norm(br - tr))

    width, height = max(width_top, width_bottom), max(height_left, height_right)
    if round(width) < 2 or round(height) < 2 or cv2.contourArea(rect) < 1.0:
        raise ValueError("4 góc suy biến, không tạo thành tứ giác hợp lệ")
    max_width, max_height = _output_size(width, height, page_aspect(rect, image.shape))

    dst = np.array(
        [
            [0, 0],
            [max_width - 1, 0],
            [max_width - 1, max_height - 1],
            [0, max_height - 1],
        ],
        dtype=np.float32,
    )
    matrix = cv2.getPerspectiveTransform(rect, dst)
    return cv2.warpPerspective(image, matrix, (max_width, max_height))
