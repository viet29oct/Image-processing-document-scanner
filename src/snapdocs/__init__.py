"""SnapDocs — quét và nắn phẳng ảnh giấy tờ.

Quy ước chung cho mọi phương pháp phát hiện:
    detect(image: np.ndarray) -> np.ndarray | None
trả về mảng (4, 2) float32 theo thứ tự trên-trái, trên-phải, dưới-phải, dưới-trái,
hoặc None nếu không tìm được tài liệu.
"""
import numpy as np


def order_points(pts: np.ndarray) -> np.ndarray:
    """Sắp xếp 4 điểm: trên-trái, trên-phải, dưới-phải, dưới-trái."""
    pts = np.asarray(pts, dtype=np.float32).reshape(4, 2)
    s = pts.sum(axis=1)
    d = np.diff(pts, axis=1).ravel()  # y - x
    idx = [np.argmin(s), np.argmin(d), np.argmax(s), np.argmax(d)]
    if len(set(idx)) == 4:
        return pts[idx]
    # Tài liệu xoay gần 45°: tổng/hiệu toạ độ chọn trùng điểm. Khi đó sắp theo góc quanh tâm
    # (chiều kim đồng hồ), bắt đầu từ điểm có x+y nhỏ nhất.
    center = pts.mean(axis=0)
    angles = np.arctan2(pts[:, 1] - center[1], pts[:, 0] - center[0])
    clockwise = pts[np.argsort(angles)]
    return np.roll(clockwise, -int(np.argmin(clockwise.sum(axis=1))), axis=0)
