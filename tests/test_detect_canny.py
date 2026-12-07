import cv2
import numpy as np

from snapdocs import order_points, pipeline
from snapdocs.config import MIN_AREA_RATIO, RANDOM_SEED
from snapdocs.detect_canny import detect
from snapdocs.evaluate import corner_error


def _draw_quad_document(
    shape: tuple[int, int] | tuple[int, int, int],
    corners: np.ndarray,
    bg_value: int = 35,
    doc_value: int = 235,
) -> np.ndarray:
    """Tạo ảnh tổng hợp chứa tài liệu tứ giác sáng trên nền tối."""
    img = np.full(shape, bg_value, dtype=np.uint8)
    pts = np.round(corners).astype(np.int32)
    color = doc_value if img.ndim == 2 else (doc_value, doc_value, doc_value)
    cv2.fillConvexPoly(img, pts, color)
    return img


def test_detect_axis_aligned_rectangle():
    """Hình chữ nhật thẳng trên nền tương phản: sai số góc < 3 px."""
    truth = order_points(np.array([[120, 90], [580, 90], [580, 460], [120, 460]], dtype=np.float32))
    img = _draw_quad_document((550, 700, 3), truth)

    pred = detect(img)
    assert pred is not None
    assert pred.shape == (4, 2) and pred.dtype == np.float32
    assert corner_error(pred, truth) < 3.0


def test_detect_rotated_rectangle():
    """Hình chữ nhật xoay 28 độ trên nền tương phản: sai số góc < 3 px."""
    angle = np.deg2rad(28.0)
    cos_a, sin_a = np.cos(angle), np.sin(angle)
    base = np.array([[-210, -140], [210, -140], [210, 140], [-210, 140]], dtype=np.float32)
    rot_mat = np.array([[cos_a, -sin_a], [sin_a, cos_a]], dtype=np.float32)
    truth = order_points(base @ rot_mat.T + np.array([380, 300], dtype=np.float32))
    img = _draw_quad_document((600, 760, 3), truth)

    pred = detect(img)
    assert pred is not None
    assert corner_error(pred, truth) < 3.0


def test_detect_perspective_skewed_textured_background():
    """Tứ giác phối cảnh trên nền có vân nhẹ: sai số góc < 4 px."""
    rng = np.random.default_rng(RANDOM_SEED)
    img = rng.integers(30, 52, size=(600, 800, 3), dtype=np.uint8)
    # Thêm một vài đường vân nhẹ trên nền
    for y in range(20, 600, 40):
        cv2.line(img, (0, y), (799, y), (48, 48, 48), 1)

    truth = order_points(
        np.array([[180, 95], [610, 130], [670, 490], [115, 455]], dtype=np.float32)
    )
    cv2.fillConvexPoly(img, np.round(truth).astype(np.int32), (240, 240, 240))

    pred = detect(img)
    assert pred is not None
    assert corner_error(pred, truth) < 4.0


def test_detect_large_image_preserves_original_scale():
    """Ảnh lớn (> 800 px): toạ độ góc trả về khớp tỉ lệ ảnh gốc 1600x1200."""
    truth = order_points(
        np.array([[260, 180], [1320, 220], [1390, 1020], [210, 980]], dtype=np.float32)
    )
    img = _draw_quad_document((1200, 1600, 3), truth)

    pred = detect(img)
    assert pred is not None
    assert pred[:, 0].max() > 800.0
    assert pred[:, 1].max() > 800.0
    assert corner_error(pred, truth) < 4.0


def test_detect_grayscale_2d_image():
    """Hỗ trợ ảnh xám 2 chiều (H, W) uint8."""
    truth = order_points(np.array([[100, 80], [500, 80], [500, 400], [100, 400]], dtype=np.float32))
    gray = _draw_quad_document((500, 600), truth)

    pred = detect(gray)
    assert pred is not None
    assert pred.shape == (4, 2) and pred.dtype == np.float32
    assert corner_error(pred, truth) < 3.0


def test_detect_edge_cases_return_none():
    """Trả về None với ảnh đồng nhất, ảnh rỗng, vùng quá nhỏ, hoặc hình không phải tứ giác."""
    # Ảnh đồng nhất
    blank = np.full((400, 500, 3), 120, dtype=np.uint8)
    assert detect(blank) is None

    # Ảnh rỗng
    empty = np.zeros((0, 0, 3), dtype=np.uint8)
    assert detect(empty) is None

    # Tứ giác nhỏ hơn MIN_AREA_RATIO (chiếm ~5% diện tích)
    small_ratio = MIN_AREA_RATIO * 0.25
    side = int(np.sqrt(small_ratio * 500 * 500))
    small_quad = np.array([[50, 50], [50 + side, 50], [50 + side, 50 + side], [50, 50 + side]])
    small_img = _draw_quad_document((500, 500, 3), small_quad.astype(np.float32))
    assert detect(small_img) is None

    # Hình tam giác lớn (3 đỉnh)
    tri_img = np.full((500, 600, 3), 30, dtype=np.uint8)
    tri = np.array([[300, 40], [550, 450], [50, 450]], dtype=np.int32)
    cv2.fillConvexPoly(tri_img, tri, (235, 235, 235))
    assert detect(tri_img) is None

    # Hình tròn lớn
    circle_img = np.full((500, 600, 3), 30, dtype=np.uint8)
    cv2.circle(circle_img, (300, 250), 190, (235, 235, 235), -1)
    assert detect(circle_img) is None


def test_pipeline_scan_canny_end_to_end():
    """Kiểm tra tích hợp end-to-end qua pipeline.scan với method='canny'."""
    truth = order_points(
        np.array([[150, 100], [650, 130], [690, 500], [110, 470]], dtype=np.float32)
    )
    img = _draw_quad_document((600, 800, 3), truth)

    r = pipeline.scan(img, method="canny", enhance_mode=None, check_quality=False)
    assert r.found
    assert r.corners is not None
    assert corner_error(r.corners, truth) < 4.0
    assert r.warped is not None and r.warped.size > 0
    assert r.warped.ndim == 3 and r.warped.shape[2] == 3
    assert r.errors == []
