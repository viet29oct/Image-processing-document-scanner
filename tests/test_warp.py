import cv2
import numpy as np
import pytest

from snapdocs.warp import warp


def test_warp_output_dimensions():
    """Kiểm tra kích thước đầu ra theo hình chữ nhật thẳng, xoay và hình thang phối cảnh."""
    img = np.zeros((500, 700, 3), dtype=np.uint8)

    # Hình chữ nhật thẳng 300x200
    rect_corners = np.array([[50, 60], [350, 60], [350, 260], [50, 260]], dtype=np.float32)
    out_rect = warp(img, rect_corners)
    assert out_rect.shape == (200, 300, 3)
    assert out_rect.dtype == np.uint8

    # Hình chữ nhật 320x220 xoay 30 độ
    angle = np.deg2rad(30.0)
    cos_a, sin_a = np.cos(angle), np.sin(angle)
    base = np.array([[-160, -110], [160, -110], [160, 110], [-160, 110]], dtype=np.float32)
    rot_mat = np.array([[cos_a, -sin_a], [sin_a, cos_a]], dtype=np.float32)
    rotated = base @ rot_mat.T + np.array([350, 250], dtype=np.float32)
    out_rot = warp(img, rotated)
    assert out_rot.shape == (220, 320, 3)

    # Hình thang phối cảnh: rộng trên 200, rộng dưới hypot(260, 30); cao trái/phải
    trap = np.array([[100, 50], [300, 50], [330, 200], [70, 230]], dtype=np.float32)
    expected_w = round(max(200.0, np.hypot(260, 30)))
    expected_h = round(max(np.hypot(30, 180), np.hypot(30, 150)))
    out_trap = warp(img, trap)
    assert out_trap.shape == (expected_h, expected_w, 3)


def test_warp_perspective_corner_accuracy():
    """Ảnh tổng hợp biến đổi phối cảnh: sai số vị trí điểm chuẩn sau warp < 1 px."""
    doc_h, doc_w = 240, 360
    doc = np.full((doc_h, doc_w, 3), 255, dtype=np.uint8)

    markers = [
        ((30, 30), (0, 0, 255)),     # đỏ (TL)
        ((330, 30), (0, 255, 0)),    # xanh lá (TR)
        ((330, 210), (255, 0, 0)),   # xanh dương (BR)
        ((30, 210), (0, 255, 255)),  # vàng (BL)
    ]
    for center, color in markers:
        cv2.circle(doc, center, 6, color, -1)

    src_corners = np.array(
        [[0, 0], [doc_w - 1, 0], [doc_w - 1, doc_h - 1], [0, doc_h - 1]],
        dtype=np.float32,
    )
    skewed_corners = np.array(
        [[180, 90], [560, 140], [630, 440], [120, 410]],
        dtype=np.float32,
    )
    proj = cv2.getPerspectiveTransform(src_corners, skewed_corners)
    canvas = cv2.warpPerspective(doc, proj, (800, 600))

    # Xáo trộn thứ tự 4 góc đầu vào để kiểm tra cả order_points
    shuffled = skewed_corners[[2, 0, 3, 1]]
    warped = warp(canvas, shuffled)
    out_h, out_w = warped.shape[:2]

    b = warped[:, :, 0].astype(np.int16)
    g = warped[:, :, 1].astype(np.int16)
    r = warped[:, :, 2].astype(np.int16)
    masks = [
        (r - np.maximum(b, g)) > 100,
        (g - np.maximum(b, r)) > 100,
        (b - np.maximum(g, r)) > 100,
        (np.minimum(g, r) - b) > 100,
    ]

    for (mx, my), mask in zip((m[0] for m in markers), masks):
        ys, xs = np.where(mask)
        assert len(xs) > 0
        cx, cy = float(xs.mean()), float(ys.mean())
        exp_x = mx * (out_w - 1) / (doc_w - 1)
        exp_y = my * (out_h - 1) / (doc_h - 1)
        err = float(np.hypot(cx - exp_x, cy - exp_y))
        assert err < 1.0


def test_warp_grayscale_image():
    """Hỗ trợ ảnh xám 2 chiều (H, W) uint8."""
    gray = np.full((300, 400), 128, dtype=np.uint8)
    corners = np.array([[40, 50], [240, 50], [240, 200], [40, 200]], dtype=np.float32)
    out = warp(gray, corners)
    assert out.shape == (150, 200)
    assert out.dtype == np.uint8


def test_warp_invalid_inputs():
    """Ném ValueError khi ảnh rỗng hoặc 4 góc suy biến/thẳng hàng."""
    with pytest.raises(ValueError):
        warp(np.zeros((0, 0, 3), dtype=np.uint8), np.zeros((4, 2), dtype=np.float32))

    img = np.zeros((200, 200, 3), dtype=np.uint8)
    collapsed = np.array([[10, 10], [10, 10], [10, 10], [10, 10]], dtype=np.float32)
    with pytest.raises(ValueError):
        warp(img, collapsed)

    collinear = np.array([[10, 10], [50, 50], [100, 100], [150, 150]], dtype=np.float32)
    with pytest.raises(ValueError):
        warp(img, collinear)
