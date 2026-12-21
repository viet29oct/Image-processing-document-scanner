"""Danh sách phương pháp phát hiện 4 góc. GUI và experiments chỉ đọc METHODS, không import trực tiếp.

Thêm phương pháp mới (ví dụ Hough): viết module có hàm detect(image) rồi thêm một dòng vào METHODS.
"""
from collections.abc import Callable

import numpy as np

from . import detect_canny, detect_hough, detect_threshold

DetectFn = Callable[[np.ndarray], "np.ndarray | None"]

METHODS: dict[str, DetectFn] = {
    "canny": detect_canny.detect,        # PP1: Canny + Contour + approxPolyDP (Phi)
    "threshold": detect_threshold.detect,  # PP2: Adaptive + Morphology + Hull (Huấn)
    "threshold_otsu": detect_threshold.detect_otsu,  # PP2 với Otsu, để so với Adaptive
    "hough": detect_hough.detect,  # PP3: Canny + Hough Line + giao điểm (Phi)
}

LABELS: dict[str, str] = {
    "canny": "PP1 — Canny + Contour",
    "threshold": "PP2 — Adaptive + Morphology",
    "threshold_otsu": "PP2 — Otsu + Morphology",
    "hough": "PP3 — Hough Line",
}
