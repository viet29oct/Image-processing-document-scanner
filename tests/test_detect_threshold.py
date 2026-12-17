import cv2
import numpy as np
import pytest

from snapdocs.detect_threshold import detect


def _scene(corners, bg=60, paper=225, size=(600, 800)):
    img = np.full((size[0], size[1], 3), bg, np.uint8)
    cv2.fillConvexPoly(img, np.array(corners, np.int32), (paper,) * 3)
    return img


@pytest.mark.parametrize("mode", ["adaptive", "otsu"])
def test_finds_tilted_page(mode):
    quad = [(150, 100), (650, 140), (620, 520), (120, 480)]
    got = detect(_scene(quad), mode)
    assert got is not None
    assert np.abs(got - np.array(quad, np.float32)).max() < 8


def test_returns_none_on_blank_image():
    assert detect(np.full((400, 600, 3), 120, np.uint8)) is None


def test_rejects_unknown_mode():
    with pytest.raises(ValueError):
        detect(_scene([(100, 100), (500, 100), (500, 400), (100, 400)]), "x")


def test_none_input():
    assert detect(None) is None
