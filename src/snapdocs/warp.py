"""Nắn phẳng tài liệu bằng biến đổi phối cảnh. (T05)"""
import cv2
import numpy as np

from . import order_points


def warp(image: np.ndarray, corners: np.ndarray) -> np.ndarray:
    """Nắn phẳng ảnh từ 4 góc (đã order_points); kích thước đầu ra tính từ độ dài các cạnh."""
    if image is None or image.size == 0:
        raise ValueError("Ảnh đầu vào rỗng")

    rect = order_points(corners)
    tl, tr, br, bl = rect

    width_top = float(np.linalg.norm(tr - tl))
    width_bottom = float(np.linalg.norm(br - bl))
    height_left = float(np.linalg.norm(bl - tl))
    height_right = float(np.linalg.norm(br - tr))

    max_width = int(round(max(width_top, width_bottom)))
    max_height = int(round(max(height_left, height_right)))

    if max_width < 2 or max_height < 2 or cv2.contourArea(rect) < 1.0:
        raise ValueError("4 góc suy biến, không tạo thành tứ giác hợp lệ")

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
