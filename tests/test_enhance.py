import numpy as np
import pytest

from snapdocs.enhance import enhance

MODES = ["equalize", "clahe", "otsu", "adaptive"]


def _page(background_left=200, background_right=200):
    """Trang giấy có các vạch chữ tối, nền chuyển sáng dần từ trái sang phải."""
    ramp = np.linspace(background_left, background_right, 400)
    gray = np.tile(ramp, (300, 1))
    for y in range(40, 280, 40):
        gray[y:y + 6, 20:380] *= 0.4
    return np.dstack([gray.astype(np.uint8)] * 3)


@pytest.mark.parametrize("mode", MODES)
def test_output_is_gray_uint8_same_size_and_input_untouched(mode):
    img = _page()
    before = img.copy()
    out = enhance(img, mode)
    assert out.shape == (300, 400) and out.dtype == np.uint8
    assert np.array_equal(img, before)


@pytest.mark.parametrize("mode", MODES)
def test_accepts_gray_input(mode):
    assert enhance(_page()[..., 0], mode).shape == (300, 400)


@pytest.mark.parametrize("mode", ["otsu", "adaptive"])
def test_threshold_output_is_binary(mode):
    assert set(np.unique(enhance(_page(), mode))) == {0, 255}


@pytest.mark.parametrize("mode", ["equalize", "clahe"])
def test_contrast_increases_on_dull_image(mode):
    dull = _page(120, 130)
    assert enhance(dull, mode).std() > dull[..., 0].std()


def test_adaptive_beats_otsu_under_uneven_light():
    """Nền từ 60 đến 240: một ngưỡng chung làm đen nửa tối, ngưỡng theo vùng thì không."""
    img = _page(60, 240)
    blank = np.s_[10:30, 20:80]   # vùng giấy trống ở phía tối
    assert (enhance(img, "adaptive")[blank] == 255).all()
    assert (enhance(img, "otsu")[blank] == 0).all()


def test_unknown_mode():
    with pytest.raises(ValueError):
        enhance(_page(), "sharpen")
