"""Tăng cường ảnh sau scan: cân bằng histogram/CLAHE, threshold Otsu/Adaptive."""
import cv2
import numpy as np

from .config import ADAPTIVE_BLOCK, ADAPTIVE_C, CLAHE_CLIP, CLAHE_GRID
from .utils import to_gray


def enhance(image: np.ndarray, mode: str = "adaptive") -> np.ndarray:
    """Tăng cường ảnh đã nắn phẳng, trả ảnh xám uint8 (2 chiều).

    mode:
      'equalize': cân bằng histogram toàn ảnh, tăng tương phản.
      'clahe'   : cân bằng histogram theo từng ô, có giới hạn để đỡ khuếch đại nhiễu.
      'otsu'    : nhị phân với một ngưỡng tự chọn cho cả ảnh, hợp khi sáng đều.
      'adaptive': nhị phân với ngưỡng theo vùng lân cận, hợp khi sáng không đều.
    """
    gray = to_gray(image)
    if mode == "equalize":
        return cv2.equalizeHist(gray)
    if mode == "clahe":
        return cv2.createCLAHE(clipLimit=CLAHE_CLIP, tileGridSize=CLAHE_GRID).apply(gray)
    if mode == "otsu":
        return cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    if mode == "adaptive":
        return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                     cv2.THRESH_BINARY, ADAPTIVE_BLOCK, ADAPTIVE_C)
    raise ValueError(f"Không có chế độ '{mode}'. Có: equalize, clahe, otsu, adaptive")
