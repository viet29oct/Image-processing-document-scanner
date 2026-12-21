import cv2
import numpy as np

from snapdocs.detect_hough import detect

QUAD = np.array([(150, 100), (650, 140), (620, 520), (120, 480)], np.float32)


def _scene(quad=QUAD):
    img = np.full((600, 800, 3), 60, np.uint8)
    cv2.fillConvexPoly(img, quad.astype(np.int32), (225,) * 3)
    return img


def test_finds_tilted_page():
    got = detect(_scene())
    assert got is not None
    assert np.abs(got - QUAD).max() < 8


def test_recovers_covered_corner():
    img = _scene()
    cv2.circle(img, (620, 520), 70, (90, 120, 160), -1)  # vật che mất góc dưới-phải
    got = detect(img)
    assert got is not None
    assert np.abs(got - QUAD).max() < 10


def test_returns_none_on_blank_or_empty():
    assert detect(np.full((400, 600, 3), 120, np.uint8)) is None
    assert detect(None) is None
