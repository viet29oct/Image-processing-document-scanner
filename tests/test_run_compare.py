import csv
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from experiments import annotate, run_compare  # noqa: E402
from snapdocs import methods  # noqa: E402
from snapdocs.evaluate import match_error, tolerance_px  # noqa: E402

QUAD = np.array([[60, 40], [540, 50], [520, 400], [80, 380]], dtype=np.float32)
SHAPE = (450, 600)  # đường chéo 750 px -> ngưỡng đúng 15 px


def _dataset(tmp_path: Path, names: list[str], labeled: list[str]) -> tuple[Path, Path]:
    raw, ann = tmp_path / "raw", tmp_path / "ann"
    raw.mkdir()
    for name in names:
        img = np.full((*SHAPE, 3), 40, dtype=np.uint8)
        cv2.fillPoly(img, [QUAD.astype(np.int32)], (230, 230, 230))
        cv2.imwrite(str(raw / name), img)
    for name in labeled:
        annotate.save_corners(ann / f"{Path(name).stem}.json", QUAD)
    return raw, ann


@pytest.fixture
def fake_methods(monkeypatch):
    def stub(_img):
        raise NotImplementedError

    monkeypatch.setitem(methods.METHODS, "exact", lambda img: QUAD[[2, 3, 0, 1]])
    monkeypatch.setitem(methods.METHODS, "never", lambda img: None)
    monkeypatch.setitem(methods.METHODS, "off", lambda img: QUAD + [20, 0])  # lệch 20 px
    monkeypatch.setitem(methods.METHODS, "stub", stub)


def _read(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_match_error_ignores_corner_order() -> None:
    assert match_error(QUAD[[1, 2, 3, 0]], QUAD) == pytest.approx(0.0)
    assert match_error(QUAD + [3, 4], QUAD) == pytest.approx(5.0)


def test_match_error_penalizes_duplicate_corner() -> None:
    dup = QUAD.copy()
    dup[3] = dup[0]
    assert match_error(dup, QUAD) > 50


def test_tolerance_px_uses_diagonal() -> None:
    assert tolerance_px(SHAPE) == pytest.approx(0.02 * 750)


def test_condition_of() -> None:
    assert run_compare.condition_of("thieu-sang_004.jpg") == "thieu-sang"
    assert run_compare.condition_of("nen-don-gian_012.png") == "nen-don-gian"


def test_run_writes_csv_png_and_failures(tmp_path: Path, fake_methods) -> None:
    names = ["che-goc_001.jpg", "thieu-sang_001.jpg", "thieu-sang_002.jpg", "nen-don-gian_001.jpg"]
    raw, ann = _dataset(tmp_path, names, labeled=names[:3])
    out, fail = tmp_path / "results", tmp_path / "failures"
    (fail).mkdir()
    (fail / "never_cu.jpg").write_bytes(b"x")  # ảnh thất bại của lần chạy trước

    info = run_compare.run(raw, ann, out, fail, ["exact", "never", "off", "stub"])

    assert info["images"] == 3
    assert info["unlabeled"] == ["nen-don-gian_001.jpg"]
    assert info["skipped_methods"] == ["stub"]

    per_image = _read(out / "per_image.csv")
    assert list(per_image[0]) == ["image", "condition", "method", "found", "error_px",
                                  "correct", "time_ms"]
    assert len(per_image) == 3 * 3
    by = {(r["image"], r["method"]): r for r in per_image}
    assert by[("che-goc_001.jpg", "exact")]["correct"] == "1"
    assert float(by[("che-goc_001.jpg", "exact")]["error_px"]) == pytest.approx(0.0)
    assert by[("che-goc_001.jpg", "never")]["found"] == "0"
    assert by[("che-goc_001.jpg", "never")]["error_px"] == ""
    assert by[("che-goc_001.jpg", "off")]["found"] == "1"
    assert by[("che-goc_001.jpg", "off")]["correct"] == "0"  # 20 px > 15 px

    summary = {(s["condition"], s["method"]): s for s in _read(out / "summary.csv")}
    # điều kiện theo thứ tự trong config, rồi đến 'tat-ca'
    conds = list(dict.fromkeys(s["condition"] for s in _read(out / "summary.csv")))
    assert conds == ["thieu-sang", "che-goc", "tat-ca"]
    assert summary[("thieu-sang", "exact")]["n_images"] == "2"
    assert summary[("tat-ca", "exact")]["accuracy_pct"] == "100.0"
    assert summary[("tat-ca", "never")]["accuracy_pct"] == "0.0"
    assert summary[("tat-ca", "never")]["mean_error_px"] == ""
    assert float(summary[("tat-ca", "off")]["mean_error_px"]) == pytest.approx(20.0, abs=0.1)

    assert (out / "accuracy_by_condition.png").stat().st_size > 0
    assert not (fail / "never_cu.jpg").exists()
    assert len(list(fail.glob("never_*.jpg"))) == 3
    assert len(list(fail.glob("off_*.jpg"))) == 3
    assert not list(fail.glob("exact_*.jpg"))


def test_run_without_labels_writes_nothing(tmp_path: Path, fake_methods) -> None:
    raw, ann = _dataset(tmp_path, ["che-goc_001.jpg"], labeled=[])
    out = tmp_path / "results"
    info = run_compare.run(raw, ann, out, None, ["exact"])
    assert info["summary"] == []
    assert not out.exists()


def test_main_prints_table(tmp_path: Path, fake_methods, capsys) -> None:
    raw, ann = _dataset(tmp_path, ["che-goc_001.jpg"], labeled=["che-goc_001.jpg"])
    code = run_compare.main(["--raw-dir", str(raw), "--ann-dir", str(ann),
                             "--out-dir", str(tmp_path / "r"), "--no-failures",
                             "--methods", "exact", "stub"])
    out = capsys.readouterr().out
    assert code == 0
    assert "Bỏ qua phương pháp chưa làm: stub" in out
    assert "tat-ca" in out
    assert not (tmp_path / "failures").exists()


def test_main_empty_dir(tmp_path: Path, capsys) -> None:
    code = run_compare.main([
        "--raw-dir", str(tmp_path / "none"),
        "--out-dir", str(tmp_path / "r"),
        "--failures-dir", str(tmp_path / "f"),
    ])
    assert code == 0
    assert "Không có kết quả" in capsys.readouterr().out
