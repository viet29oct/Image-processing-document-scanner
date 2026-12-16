import json
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from experiments import annotate  # noqa: E402
from snapdocs import methods  # noqa: E402

RECT = np.array([[40, 30], [260, 30], [260, 200], [40, 200]], dtype=np.float32)


def _make_images(raw_dir: Path, names: list[str]) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name in names:
        cv2.imwrite(str(raw_dir / name), np.zeros((240, 320, 3), dtype=np.uint8))


def test_select_images_skips_labeled_unless_redo(tmp_path: Path) -> None:
    raw, ann = tmp_path / "raw", tmp_path / "ann"
    _make_images(raw, ["a_001.jpg", "a_002.jpg", "b_001.png"])
    (raw / "notes.txt").write_text("x", encoding="utf-8")
    annotate.save_corners(ann / "a_002.json", RECT)

    assert [p.name for p in annotate.select_images(raw, ann)] == ["a_001.jpg", "b_001.png"]
    assert len(annotate.select_images(raw, ann, redo=True)) == 3
    assert annotate.select_images(tmp_path / "missing", ann) == []


def test_select_images_part_interleaves_and_is_stable(tmp_path: Path) -> None:
    raw, ann = tmp_path / "raw", tmp_path / "ann"
    names = [f"c_{i:03d}.jpg" for i in range(7)]
    _make_images(raw, names)

    parts = [[p.name for p in annotate.select_images(raw, ann, part=(k, 3))] for k in (1, 2, 3)]
    assert parts == [names[0::3], names[1::3], names[2::3]]

    # Người khác gán nhãn xong không làm phần của mình bị dịch đi
    annotate.save_corners(ann / "c_000.json", RECT)
    assert [p.name for p in annotate.select_images(raw, ann, part=(2, 3))] == names[1::3]


def test_select_images_by_name(tmp_path: Path) -> None:
    raw, ann = tmp_path / "raw", tmp_path / "ann"
    _make_images(raw, ["a_001.jpg", "a_002.jpg"])
    picked = annotate.select_images(raw, ann, names=["data/raw/a_002.jpg"])
    assert [p.name for p in picked] == ["a_002.jpg"]


@pytest.mark.parametrize("text", ["0/3", "4/3", "x", "1-3"])
def test_parse_part_rejects_bad_input(text: str) -> None:
    with pytest.raises(ValueError):
        annotate.parse_part(text)


def test_parse_part_ok() -> None:
    assert annotate.parse_part("2/3") == (2, 3)


def test_order_corners_shuffled_rectangle() -> None:
    shuffled = RECT[[2, 0, 3, 1]]
    np.testing.assert_allclose(annotate.order_corners(shuffled), RECT)


def test_order_corners_diamond_has_no_duplicates() -> None:
    # Xoay 45°: order_points trả điểm trùng, order_corners phải ra đủ 4 điểm khác nhau
    diamond = np.array([[100, 0], [200, 100], [100, 200], [0, 100]], dtype=np.float32)
    ordered = annotate.order_corners(diamond[[3, 1, 0, 2]])
    assert len(np.unique(ordered, axis=0)) == 4
    np.testing.assert_allclose(ordered, diamond)


def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "ann" / "x.json"
    saved = annotate.save_corners(path, RECT[[1, 3, 0, 2]] + 0.04)

    data = json.loads(path.read_text(encoding="utf-8"))
    assert list(data) == ["corners"]
    assert len(data["corners"]) == 4
    np.testing.assert_allclose(annotate.load_corners(path), saved, atol=0.05)
    np.testing.assert_allclose(annotate.load_corners(path), RECT, atol=0.05)
    assert annotate.load_corners(tmp_path / "none.json") is None


def test_annotator_add_drag_undo_with_display_scale() -> None:
    st = annotate.Annotator(scale=0.5)
    w, h = 400, 300
    down, move, up = cv2.EVENT_LBUTTONDOWN, cv2.EVENT_MOUSEMOVE, cv2.EVENT_LBUTTONUP

    for dx, dy in [(10, 10), (190, 10), (190, 140), (10, 140), (100, 70)]:
        st.on_mouse(down, dx, dy, w, h)
        st.on_mouse(up, dx, dy, w, h)
    assert st.points == [[20, 20], [380, 20], [380, 280], [20, 280]]  # điểm thứ 5 bị bỏ

    # Bấm gần điểm 2 rồi kéo: điểm 2 di chuyển, không thêm điểm mới
    st.on_mouse(down, 188, 12, w, h)
    st.on_mouse(move, 180, 20, w, h)
    st.on_mouse(up, 180, 20, w, h)
    assert st.points[1] == [360, 40]
    assert len(st.points) == 4

    # Kéo ra ngoài ảnh thì bị kẹp vào mép
    st.on_mouse(down, 180, 20, w, h)
    st.on_mouse(move, 500, -30, w, h)
    st.on_mouse(up, 500, -30, w, h)
    assert st.points[1] == [w - 1, 0]

    st.undo()
    assert len(st.points) == 3
    st.reset()
    assert st.points == []


def test_annotator_ignores_click_on_status_bar() -> None:
    st = annotate.Annotator(scale=1.0)
    st.on_mouse(cv2.EVENT_LBUTTONDOWN, 50, 300, 400, 300)
    assert st.points == []


def test_render_adds_status_bar_and_draws_quad() -> None:
    display = np.zeros((150, 200, 3), dtype=np.uint8)
    st = annotate.Annotator(scale=0.5, points=(RECT * 1.0).tolist())
    canvas = annotate.render(display, st, ("dong 1", "dong 2"))
    assert canvas.shape == (150 + annotate._BAR_H, 200, 3)
    green = (canvas[:, :, 1] > 200) & (canvas[:, :, 0] < 60) & (canvas[:, :, 2] < 60)
    assert bool(green.any())


def test_suggest_corners_uses_method(monkeypatch) -> None:
    monkeypatch.setitem(methods.METHODS, "fake", lambda img: RECT[[2, 0, 3, 1]])
    monkeypatch.setitem(methods.METHODS, "none", lambda img: None)
    img = np.zeros((240, 320, 3), dtype=np.uint8)
    np.testing.assert_allclose(annotate.suggest_corners(img, "fake"), RECT)
    assert annotate.suggest_corners(img, "none") is None


def test_main_without_images_prints_message(tmp_path: Path, capsys) -> None:
    raw = tmp_path / "raw"
    raw.mkdir()
    code = annotate.main(["--raw-dir", str(raw), "--ann-dir", str(tmp_path / "ann")])
    assert code == 0
    assert "Không có ảnh" in capsys.readouterr().out


def test_main_rejects_bad_part(tmp_path: Path) -> None:
    with pytest.raises(SystemExit):
        annotate.main(["--raw-dir", str(tmp_path), "--part", "5/3"])
