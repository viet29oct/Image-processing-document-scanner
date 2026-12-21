import cv2
import numpy as np

from snapdocs.quality import check

RECT = np.array([[100, 100], [700, 100], [700, 500], [100, 500]], np.float32)


def _page(seed=0):
    rng = np.random.default_rng(seed)
    img = np.full((600, 800, 3), 70, np.uint8)
    cv2.rectangle(img, (100, 100), (700, 500), (230, 230, 230), -1)
    for y in range(120, 490, 14):
        for x in range(120, 680, 10):
            if rng.random() < 0.6:
                cv2.rectangle(img, (x, y), (x + 5, y + 6), (20, 20, 20), -1)
    return img


def test_sharp_page_has_no_warning():
    assert check(_page(), RECT) == []


def test_blur_warns():
    blurred = cv2.GaussianBlur(_page(), (0, 0), 4)
    assert any("mờ" in m for m in check(blurred, RECT))


def test_small_document_warns():
    tiny = np.array([[300, 250], [400, 250], [400, 330], [300, 330]], np.float32)
    assert any("nhỏ" in m for m in check(_page(), tiny))


def test_skew_warns():
    skewed = np.array([[100, 100], [700, 200], [700, 400], [100, 500]], np.float32)  # cạnh phải 200, trái 400
    assert any("nghiêng" in m for m in check(_page(), skewed))


def test_corner_on_edge_warns():
    edge = RECT.copy(); edge[0] = (0, 100)
    assert any("mép" in m for m in check(_page(), edge))


def test_no_corners_warns():
    assert any("4 góc" in m for m in check(_page(), None))


def test_empty_or_none_image_warns():
    assert check(None, RECT) == ["Ảnh rỗng"]
    assert check(np.empty((0, 0, 3), np.uint8), RECT) == ["Ảnh rỗng"]


def test_unordered_corners_still_checked_correctly():
    unordered = RECT[[2, 0, 3, 1]]
    assert check(_page(), unordered) == []


def test_out_of_bounds_corners_do_not_crash():
    outside = np.array([[900, 700], [1100, 700], [1100, 900], [900, 900]], np.float32)
    warns = check(_page(), outside)
    assert any("mép" in m for m in warns)


def test_degenerate_corners_do_not_divide_by_zero():
    same_pt = np.array([[200, 200], [200, 200], [200, 200], [200, 200]], np.float32)
    warns = check(_page(), same_pt)
    assert any("nhỏ" in m for m in warns)
    assert any("nghiêng" in m for m in warns)
