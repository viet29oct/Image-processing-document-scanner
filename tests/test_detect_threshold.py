import cv2
import numpy as np
import pytest

from snapdocs.detect_threshold import detect, detect_otsu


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


def test_detect_otsu_wrapper_and_high_res_scaling():
    quad = [(300, 200), (1300, 260), (1240, 1040), (240, 960)]
    got = detect_otsu(_scene(quad, size=(1200, 1600)))
    assert got is not None
    assert got.shape == (4, 2)
    assert got.dtype == np.float32
    assert np.abs(got - np.array(quad, np.float32)).max() < 16


def test_adaptive_handles_uneven_lighting():
    quad = [(150, 100), (650, 120), (630, 500), (130, 480)]
    base = _scene(quad, bg=50, paper=220).astype(np.float32)
    gradient = np.linspace(0.45, 1.15, base.shape[1], dtype=np.float32)[None, :, None]
    uneven = np.clip(base * gradient, 0, 255).astype(np.uint8)
    got = detect(uneven, "adaptive")
    assert got is not None
    assert np.abs(got - np.array(quad, np.float32)).max() < 12


def test_returns_none_on_blank_image():
    assert detect(np.full((400, 600, 3), 120, np.uint8)) is None


def test_returns_none_on_too_small_document():
    tiny = [(340, 260), (460, 260), (460, 340), (340, 340)]
    assert detect(_scene(tiny)) is None


def test_rejects_unknown_mode():
    with pytest.raises(ValueError):
        detect(_scene([(100, 100), (500, 100), (500, 400), (100, 400)]), "x")


def test_none_input():
    assert detect(None) is None
    assert detect(np.empty((0, 0, 3), np.uint8)) is None
