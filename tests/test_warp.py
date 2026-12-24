import cv2
import numpy as np
import pytest

from snapdocs.config import WARP_FOCAL_RATIO
from snapdocs.warp import warp


def test_warp_output_dimensions():
    """Kiểm tra kích thước đầu ra theo hình chữ nhật chụp thẳng và xoay."""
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


def _photograph(page_w, page_h, tilt_deg, spin_deg, image_wh=(1200, 1600), distance=2.2, focal=None):
    """4 góc của trang page_w x page_h khi camera thật (có phối cảnh) chụp nghiêng tilt độ."""
    w, h = image_wh
    f = (focal or WARP_FOCAL_RATIO) * max(w, h)
    x, y = page_w / 2, page_h / 2
    pts = np.array([[-x, -y, 0], [x, -y, 0], [x, y, 0], [-x, y, 0]], float)
    t, s = np.deg2rad([tilt_deg, spin_deg])
    spin = np.array([[np.cos(s), -np.sin(s), 0], [np.sin(s), np.cos(s), 0], [0, 0, 1]])
    tilt = np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
    cam = pts @ spin.T @ tilt.T + [0, 0, distance]
    return (cam[:, :2] / cam[:, 2:] * f + [w / 2, h / 2]).astype(np.float32)


@pytest.mark.parametrize("tilt", [0, 30, 55, -55])
@pytest.mark.parametrize("spin", [0, 20])
@pytest.mark.parametrize("page", [(1.0, 1.414), (1.414, 1.0)])
def test_warp_keeps_page_aspect_when_tilted(page, tilt, spin):
    """Trang A4 dọc/ngang chụp nghiêng vẫn ra đúng tỉ lệ, không bị bẹt."""
    corners = _photograph(*page, tilt, spin)
    out = warp(np.zeros((1600, 1200, 3), np.uint8), corners)
    assert max(out.shape[:2]) / min(out.shape[:2]) == pytest.approx(1.414, rel=0.01)
    if spin == 0:  # trang vừa xoay vừa nghiêng nhiều: order_points có thể chọn góc khác làm TL (xoay 90 độ)
        assert (out.shape[1] > out.shape[0]) == (page[0] > page[1])


def test_warp_aspect_tolerates_wrong_focal():
    """Tiêu cự thật lệch 15% so với giả định thì tỉ lệ vẫn lệch không quá 15%."""
    for k in (0.85, 1.15):
        corners = _photograph(1.0, 1.414, 50, 0, focal=WARP_FOCAL_RATIO * k)
        out = warp(np.zeros((1600, 1200, 3), np.uint8), corners)
        assert out.shape[1] / out.shape[0] == pytest.approx(1 / 1.414, rel=0.15)


def test_warp_output_never_explodes():
    """Tứ giác bắt nhầm, rất méo không được làm ảnh ra lớn bất thường."""
    corners = np.array([[10, 10], [1190, 20], [640, 60], [600, 60]], np.float32)
    out = warp(np.zeros((1600, 1200, 3), np.uint8), corners)
    assert max(out.shape[:2]) <= 3 * 1200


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
