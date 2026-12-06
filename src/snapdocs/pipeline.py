"""Chuỗi xử lý đầy đủ: detect → warp → enhance, kèm cảnh báo chất lượng.

GUI (app/) và experiments/ đều gọi scan(); không tự ghép các bước.
Bước nào chưa làm (NotImplementedError) hoặc lỗi thì ghi vào errors và chạy tiếp,
nên GUI dựng được ngay cả khi các module còn là khung rỗng.
"""
from dataclasses import dataclass, field

import numpy as np

from . import enhance as _enhance
from . import order_points, quality, warp as _warp
from .methods import METHODS


@dataclass
class ScanResult:
    method: str
    corners: np.ndarray | None = None      # (4, 2) float32 theo ảnh gốc, hoặc None
    warped: np.ndarray | None = None       # ảnh đã nắn phẳng
    enhanced: np.ndarray | None = None     # ảnh sau tăng cường
    warnings: list[str] = field(default_factory=list)  # cảnh báo chất lượng
    errors: list[str] = field(default_factory=list)    # bước chưa làm / lỗi

    @property
    def found(self) -> bool:
        return self.corners is not None


def _run(result: ScanResult, step: str, fn, *args):
    try:
        return fn(*args)
    except NotImplementedError:
        result.errors.append(f"{step}: chưa làm")
    except Exception as e:  # noqa: BLE001 — muốn pipeline không chết vì một bước
        result.errors.append(f"{step}: {type(e).__name__}: {e}")
    return None


def scan(image: np.ndarray, method: str = "canny", enhance_mode: str | None = "adaptive",
         check_quality: bool = True) -> ScanResult:
    """Chạy toàn bộ chuỗi trên một ảnh BGR. enhance_mode=None để bỏ bước tăng cường."""
    if method not in METHODS:
        raise KeyError(f"Không có phương pháp '{method}'. Có: {list(METHODS)}")
    r = ScanResult(method=method)

    corners = _run(r, "detect", METHODS[method], image)
    if corners is not None:
        r.corners = order_points(corners)
        r.warped = _run(r, "warp", _warp.warp, image, r.corners)
        if r.warped is not None and enhance_mode:
            r.enhanced = _run(r, "enhance", _enhance.enhance, r.warped, enhance_mode)

    if check_quality:
        r.warnings = _run(r, "quality", quality.check, image, r.corners) or []
    return r
