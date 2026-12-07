import numpy as np

from snapdocs import methods, pipeline
from snapdocs.utils import resize_long_side, to_original


def test_registry_has_two_methods():
    assert set(methods.METHODS) >= {"canny", "threshold"}
    assert set(methods.LABELS) == set(methods.METHODS)


def test_resize_and_back():
    img = np.zeros((1200, 1600, 3), np.uint8)
    small, s = resize_long_side(img, 800)
    assert small.shape[:2] == (600, 800) and abs(s - 2.0) < 1e-6
    assert np.allclose(to_original([[100, 50]], s), [[200, 100]])
    same, s1 = resize_long_side(np.zeros((300, 400, 3), np.uint8), 800)
    assert same.shape[:2] == (300, 400) and s1 == 1.0


def test_scan_survives_stub_modules(monkeypatch):
    """Khi một bước chưa làm (NotImplementedError), scan vẫn trả kết quả và ghi vào errors."""
    pts = np.array([[90, 10], [10, 10], [10, 80], [90, 80]], np.float32)  # thứ tự lộn
    monkeypatch.setitem(methods.METHODS, "fake", lambda img: pts)

    def _raise_stub(*_args):
        raise NotImplementedError("stub")

    monkeypatch.setattr(pipeline._warp, "warp", _raise_stub)
    r = pipeline.scan(np.zeros((100, 100, 3), np.uint8), method="fake")
    assert r.found
    assert np.allclose(r.corners[0], [10, 10])  # đã order_points
    assert any(e.startswith("warp") for e in r.errors)


def test_scan_runs_real_warp(monkeypatch):
    """Khi detect trả 4 góc hợp lệ, scan thực hiện warp thật ra đúng kích thước."""
    pts = np.array([[90, 10], [10, 10], [10, 80], [90, 80]], np.float32)  # thứ tự lộn
    monkeypatch.setitem(methods.METHODS, "fake", lambda img: pts)
    img = np.zeros((120, 120, 3), np.uint8)
    r = pipeline.scan(img, method="fake", enhance_mode=None, check_quality=False)
    assert r.found
    assert r.warped is not None
    assert r.warped.shape == (70, 80, 3)
    assert r.errors == []


def test_scan_not_found(monkeypatch):
    monkeypatch.setitem(methods.METHODS, "none", lambda img: None)
    r = pipeline.scan(np.zeros((50, 50, 3), np.uint8), method="none", check_quality=False)
    assert not r.found and r.warped is None and r.errors == []
