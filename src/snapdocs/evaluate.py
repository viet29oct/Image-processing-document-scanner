"""Đánh giá phương pháp phát hiện so với nhãn 4 góc chuẩn. (T08)"""
from itertools import permutations

import numpy as np

from .config import CORRECT_TOL_RATIO


def corner_error(pred: np.ndarray, truth: np.ndarray) -> float:
    """Sai số góc trung bình (pixel) giữa hai bộ 4 điểm cùng thứ tự."""
    pred = np.asarray(pred, dtype=np.float32).reshape(4, 2)
    truth = np.asarray(truth, dtype=np.float32).reshape(4, 2)
    return float(np.linalg.norm(pred - truth, axis=1).mean())


def match_error(pred: np.ndarray, truth: np.ndarray) -> float:
    """Như corner_error nhưng ghép cặp góc theo cách cho sai số nhỏ nhất.

    Dùng khi so dự đoán với nhãn: tài liệu xoay gần 45° thì thứ tự TL/TR/BR/BL của hai bên
    có thể lệch nhau dù cùng 4 điểm. Ghép một-một nên dự đoán có điểm trùng vẫn bị phạt.
    """
    pred = np.asarray(pred, dtype=np.float32).reshape(4, 2)
    truth = np.asarray(truth, dtype=np.float32).reshape(4, 2)
    dist = np.linalg.norm(pred[:, None, :] - truth[None, :, :], axis=2)  # dist[i, j]: pred i - truth j
    return float(min(dist[list(p), range(4)].mean() for p in permutations(range(4))))


def tolerance_px(image_shape: tuple[int, ...]) -> float:
    """Sai số tối đa (px) để tính là đúng: CORRECT_TOL_RATIO x đường chéo ảnh."""
    h, w = image_shape[:2]
    return CORRECT_TOL_RATIO * float(np.hypot(w, h))
