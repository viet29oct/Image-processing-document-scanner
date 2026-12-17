"""Đo phân bố độ mờ (phương sai Laplacian) và chỉ số chất lượng trên ảnh thật (T09).

Chạy:  python experiments/check_quality_metrics.py
       python experiments/check_quality_metrics.py --blur-dir data/blur_samples

Ghi bảng kết quả vào experiments/results/quality_metrics.csv để kiểm chứng các ngưỡng
trong src/snapdocs/config.py (BLUR_VAR_MIN, DOC_AREA_MIN, SKEW_RATIO_MIN).
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from snapdocs import order_points, quality  # noqa: E402
from snapdocs.config import DATA_ANNOTATIONS, DATA_RAW, RESULTS_DIR  # noqa: E402

_IMAGE_EXT = {".jpg", ".jpeg", ".png"}


def _read_image(path: Path) -> np.ndarray | None:
    """Đọc ảnh hỗ trợ cả đường dẫn chứa ký tự tiếng Việt trên Windows."""
    data = np.fromfile(str(path), dtype=np.uint8)
    if data.size == 0:
        return None
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def _load_corners(ann_path: Path) -> np.ndarray | None:
    if not ann_path.is_file():
        return None
    payload = json.loads(ann_path.read_text(encoding="utf-8"))
    corners = payload.get("corners")
    if not corners or len(corners) != 4:
        return None
    return order_points(np.asarray(corners, dtype=np.float32))


def _condition_of(name: str) -> str:
    stem = Path(name).stem
    return stem.rsplit("_", 1)[0] if "_" in stem else "khac"


def measure_image(image: np.ndarray, corners: np.ndarray | None,
                  blur_sigma: float = 2.0) -> dict[str, object]:
    """Đo độ nét, độ nét sau làm mờ giả lập, tỉ lệ diện tích, độ nghiêng và cảnh báo."""
    h, w = image.shape[:2]
    sharp = quality._sharpness(image, corners)
    blurred = cv2.GaussianBlur(image, (0, 0), blur_sigma)
    sharp_blur = quality._sharpness(blurred, corners)

    area_pct: float | str = ""
    skew_ratio: float | str = ""
    if corners is not None:
        pts = order_points(corners)
        area_pct = round(float(cv2.contourArea(pts)) / (h * w) * 100.0, 1)
        edges = [float(np.linalg.norm(pts[i] - pts[(i + 1) % 4])) for i in range(4)]
        max_h, max_v = max(edges[0], edges[2]), max(edges[1], edges[3])
        ratio = min(
            min(edges[0], edges[2]) / max_h if max_h > 0 else 0.0,
            min(edges[1], edges[3]) / max_v if max_v > 0 else 0.0,
        )
        skew_ratio = round(ratio, 2)

    warns = quality.check(image, corners)
    return {
        "laplacian_var": round(sharp, 1),
        "laplacian_var_blur_s2": round(sharp_blur, 1),
        "area_pct": area_pct,
        "skew_ratio": skew_ratio,
        "warnings": "; ".join(warns),
    }


def collect_metrics(raw_dir: Path, ann_dir: Path,
                    blur_dir: Path | None = None) -> list[dict[str, object]]:
    """Thu thập bảng chỉ số chất lượng trên raw_dir và thư mục ảnh mờ thật (nếu có)."""
    rows: list[dict[str, object]] = []
    if raw_dir.is_dir():
        for path in sorted(p for p in raw_dir.iterdir() if p.suffix.lower() in _IMAGE_EXT):
            image = _read_image(path)
            if image is None:
                continue
            corners = _load_corners(ann_dir / f"{path.stem}.json")
            metrics = measure_image(image, corners)
            rows.append({
                "image": path.name,
                "group": _condition_of(path.name),
                "has_gt": int(corners is not None),
                **metrics,
            })

    if blur_dir is not None and blur_dir.is_dir():
        for path in sorted(p for p in blur_dir.iterdir() if p.suffix.lower() in _IMAGE_EXT):
            image = _read_image(path)
            if image is None:
                continue
            metrics = measure_image(image, None)
            rows.append({
                "image": path.name,
                "group": "mo-that",
                "has_gt": 0,
                **metrics,
            })
    return rows


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Đo bảng phân bố độ mờ và chỉ số chất lượng ảnh.")
    parser.add_argument("--raw-dir", type=Path, default=DATA_RAW)
    parser.add_argument("--ann-dir", type=Path, default=DATA_ANNOTATIONS)
    parser.add_argument("--blur-dir", type=Path, default=None,
                        help="Thư mục chứa ảnh chụp mờ thật (tuỳ chọn)")
    parser.add_argument("--out", type=Path, default=RESULTS_DIR / "quality_metrics.csv")
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = _build_parser().parse_args(argv)
    rows = collect_metrics(args.raw_dir, args.ann_dir, args.blur_dir)
    if not rows:
        print(f"Không tìm thấy ảnh trong {args.raw_dir}")
        return 0
    write_csv(args.out, rows)
    print(f"{'Ảnh':<24} {'Nhóm':<14} {'Lap(gốc)':>10} {'Lap(σ=2)':>10} {'DT%':>6} {'Nghiêng':>8}")
    for r in rows:
        print(f"{r['image']:<24} {r['group']:<14} {r['laplacian_var']:>10} "
              f"{r['laplacian_var_blur_s2']:>10} {str(r['area_pct']):>6} {str(r['skew_ratio']):>8}")
    print(f"\nĐã ghi {len(rows)} dòng vào {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
