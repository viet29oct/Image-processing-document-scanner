import csv
import json
from pathlib import Path

import cv2
import numpy as np

from experiments.check_quality_metrics import collect_metrics, main, measure_image


def _synthetic_doc(seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    img = np.full((600, 800, 3), 65, np.uint8)
    cv2.rectangle(img, (100, 100), (700, 500), (235, 235, 235), -1)
    for y in range(120, 480, 16):
        for x in range(120, 680, 12):
            if rng.random() < 0.6:
                cv2.rectangle(img, (x, y), (x + 5, y + 6), (20, 20, 20), -1)
    return img


def test_measure_image_sharp_vs_simulated_blur():
    img = _synthetic_doc()
    corners = np.array([[100, 100], [700, 100], [700, 500], [100, 500]], np.float32)
    m = measure_image(img, corners)
    assert m["laplacian_var"] > m["laplacian_var_blur_s2"]
    assert m["area_pct"] == 50.0
    assert m["skew_ratio"] == 1.0
    assert m["warnings"] == ""


def test_collect_and_cli_write_csv(tmp_path: Path):
    raw_dir = tmp_path / "raw"
    ann_dir = tmp_path / "ann"
    blur_dir = tmp_path / "blur"
    out_csv = tmp_path / "out" / "quality_metrics.csv"
    raw_dir.mkdir()
    ann_dir.mkdir()
    blur_dir.mkdir()

    img = _synthetic_doc()
    ok, buf = cv2.imencode(".jpg", img)
    assert ok
    buf.tofile(str(raw_dir / "nen-don-gian_001.jpg"))
    (ann_dir / "nen-don-gian_001.json").write_text(
        json.dumps({"corners": [[100, 100], [700, 100], [700, 500], [100, 500]]}),
        encoding="utf-8",
    )

    blurred = cv2.GaussianBlur(img, (0, 0), 4)
    ok, bbuf = cv2.imencode(".jpg", blurred)
    assert ok
    bbuf.tofile(str(blur_dir / "blur_001.jpg"))

    rows = collect_metrics(raw_dir, ann_dir, blur_dir)
    assert len(rows) == 2
    assert rows[0]["group"] == "nen-don-gian"
    assert rows[1]["group"] == "mo-that"
    assert "mờ" in str(rows[1]["warnings"])

    code = main([
        "--raw-dir", str(raw_dir),
        "--ann-dir", str(ann_dir),
        "--blur-dir", str(blur_dir),
        "--out", str(out_csv),
    ])
    assert code == 0
    assert out_csv.is_file()
    with out_csv.open(encoding="utf-8") as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == 2
    assert saved[0]["image"] == "nen-don-gian_001.jpg"
