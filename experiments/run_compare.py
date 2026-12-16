"""So sánh các phương pháp phát hiện 4 góc trên data/raw/ theo nhãn data/annotations/ (T08).

Chạy:  python experiments/run_compare.py
       python experiments/run_compare.py --methods canny

Ghi vào experiments/results/:
  per_image.csv               image, condition, method, found, error_px, correct, time_ms
  summary.csv                 điều kiện x phương pháp: số ảnh, tỉ lệ đúng, sai số TB, thời gian TB
  accuracy_by_condition.png   biểu đồ cột tỉ lệ đúng
và ảnh thất bại vào experiments/failures/<phương-pháp>_<ảnh>.jpg (đỏ: dự đoán, xanh lá: nhãn).

Quy ước (docs/CONVENTIONS.md mục 5): ảnh thiếu nhãn bị bỏ và đếm; detect trả None là thất bại;
sai số TB chỉ tính trên ảnh có kết quả. Phương pháp chưa làm (NotImplementedError) bị bỏ qua.
"""
import argparse
import csv
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from experiments.annotate import list_images, load_corners, annotation_path  # noqa: E402
from snapdocs import methods, pipeline  # noqa: E402
from snapdocs.config import (  # noqa: E402
    CONDITIONS, CORRECT_TOL_RATIO, DATA_ANNOTATIONS, DATA_RAW, REPO_ROOT, RESULTS_DIR,
)
from snapdocs.evaluate import match_error, tolerance_px  # noqa: E402

FAILURES_DIR = REPO_ROOT / "experiments" / "failures"
ALL = "tat-ca"
CONDITION_NAMES = {
    "nen-don-gian": "Nền đơn giản",
    "nen-phuc-tap": "Nền phức tạp",
    "thieu-sang": "Thiếu sáng",
    "nghieng-manh": "Nghiêng mạnh",
    "che-goc": "Che góc",
    ALL: "Tất cả",
}
# Bảng màu phân loại mặc định (đã kiểm định trên nền trắng), gán theo thứ tự phương pháp.
SERIES_COLORS = ("#257de0", "#f47230", "#00b894", "#f2a600")
_FAILURE_LONG_SIDE = 800
_NOT_IMPLEMENTED = "detect: chưa làm"


@dataclass
class Row:
    image: str
    condition: str
    method: str
    found: bool
    error_px: float | None
    correct: bool
    time_ms: float


def condition_of(image_name: str) -> str:
    """'thieu-sang_004.jpg' -> 'thieu-sang'."""
    return Path(image_name).stem.rsplit("_", 1)[0]


def _ordered_conditions(found: set[str]) -> list[str]:
    known = [c for c in CONDITIONS if c in found]
    return known + sorted(found - set(CONDITIONS))


def _draw_failure(image: np.ndarray, truth: np.ndarray, pred: np.ndarray | None,
                  caption: str) -> np.ndarray:
    h, w = image.shape[:2]
    s = min(1.0, _FAILURE_LONG_SIDE / max(h, w))
    out = cv2.resize(image, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    for pts, color in ((truth, (0, 200, 0)), (pred, (0, 0, 255))):
        if pts is None:
            continue
        poly = np.round(np.asarray(pts) * s).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(out, [poly], isClosed=True, color=color, thickness=2)
        for x, y in poly[:, 0]:
            cv2.circle(out, (int(x), int(y)), 5, color, -1)
    (tw, th), _ = cv2.getTextSize(caption, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
    cv2.rectangle(out, (0, 0), (tw + 16, th + 16), (0, 0, 0), -1)
    cv2.putText(out, caption, (8, th + 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1,
                cv2.LINE_AA)
    return out


def evaluate_images(
    raw_dir: Path,
    ann_dir: Path,
    method_names: list[str],
    failures_dir: Path | None = None,
) -> tuple[list[Row], dict]:
    """Chạy từng phương pháp trên mọi ảnh có nhãn. Trả về (các dòng, thông tin chạy)."""
    info = {"images": 0, "unlabeled": [], "unreadable": [], "skipped_methods": [],
            "errors": {m: 0 for m in method_names}}
    rows: list[Row] = []
    skipped: set[str] = set()

    if failures_dir is not None:
        for m in method_names:
            for old in failures_dir.glob(f"{m}_*.jpg"):
                old.unlink()

    for path in list_images(raw_dir):
        truth = load_corners(annotation_path(path, ann_dir))
        if truth is None:
            info["unlabeled"].append(path.name)
            continue
        image = cv2.imread(str(path))
        if image is None:
            info["unreadable"].append(path.name)
            continue
        info["images"] += 1
        tol = tolerance_px(image.shape)
        cond = condition_of(path.name)

        for m in method_names:
            if m in skipped:
                continue
            t0 = time.perf_counter()
            r = pipeline.scan(image, method=m, enhance_mode=None, check_quality=False)
            elapsed = (time.perf_counter() - t0) * 1000
            if _NOT_IMPLEMENTED in r.errors:
                skipped.add(m)
                continue
            if r.errors:
                info["errors"][m] += 1
            err = match_error(r.corners, truth) if r.found else None
            ok = err is not None and err <= tol
            rows.append(Row(path.name, cond, m, r.found, err, ok, elapsed))

            if not ok and failures_dir is not None:
                failures_dir.mkdir(parents=True, exist_ok=True)
                why = "khong thay" if err is None else f"sai {err:.0f}px > {tol:.0f}px"
                vis = _draw_failure(image, truth, r.corners, f"{m}: {why}")
                cv2.imwrite(str(failures_dir / f"{m}_{path.stem}.jpg"), vis,
                            [cv2.IMWRITE_JPEG_QUALITY, 85])

    info["skipped_methods"] = [m for m in method_names if m in skipped]
    rows = [row for row in rows if row.method not in skipped]
    return rows, info


def summarize(rows: list[Row]) -> list[dict]:
    """Gộp theo (điều kiện, phương pháp), thêm nhóm 'tat-ca' cho mỗi phương pháp."""
    method_order = list(dict.fromkeys(r.method for r in rows))
    conds = _ordered_conditions({r.condition for r in rows}) + [ALL]
    out = []
    for m in method_order:
        for c in conds:
            group = [r for r in rows if r.method == m and (c == ALL or r.condition == c)]
            if not group:
                continue
            errors = [r.error_px for r in group if r.error_px is not None]
            out.append({
                "condition": c,
                "method": m,
                "n_images": len(group),
                "n_found": sum(r.found for r in group),
                "n_correct": sum(r.correct for r in group),
                "accuracy_pct": round(100 * sum(r.correct for r in group) / len(group), 1),
                "mean_error_px": round(float(np.mean(errors)), 2) if errors else "",
                "mean_time_ms": round(float(np.mean([r.time_ms for r in group])), 1),
            })
    return out


def write_csv(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def per_image_records(rows: list[Row]) -> list[dict]:
    return [{
        "image": r.image,
        "condition": r.condition,
        "method": r.method,
        "found": int(r.found),
        "error_px": "" if r.error_px is None else round(r.error_px, 2),
        "correct": int(r.correct),
        "time_ms": round(r.time_ms, 1),
    } for r in rows]


def plot_accuracy(summary: list[dict], path: Path) -> None:
    """Biểu đồ cột nhóm: trục x là điều kiện, mỗi phương pháp một màu."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    method_order = list(dict.fromkeys(s["method"] for s in summary))
    conds = list(dict.fromkeys(s["condition"] for s in summary))
    lookup = {(s["condition"], s["method"]): s for s in summary}
    n_by_cond = {s["condition"]: s["n_images"] for s in summary}

    text, muted, grid = "#191919", "#666666", "#e6e6e6"
    group_w = 0.8
    bar_w = group_w / len(method_order)
    x = np.arange(len(conds))

    fig, ax = plt.subplots(figsize=(max(6.5, 1.4 * len(conds) + 1.5), 4.2), dpi=150)
    for i, m in enumerate(method_order):
        vals = [lookup[(c, m)]["accuracy_pct"] if (c, m) in lookup else np.nan for c in conds]
        pos = x - group_w / 2 + bar_w * (i + 0.5)
        bars = ax.bar(pos, vals, width=bar_w, color=SERIES_COLORS[i % len(SERIES_COLORS)],
                      edgecolor="white", linewidth=1.5, label=methods.LABELS.get(m, m), zorder=2)
        for b, v in zip(bars, vals):
            if not np.isnan(v):
                ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}%", ha="center",
                        va="bottom", fontsize=8, color=text)

    ax.set_xticks(x, [f"{CONDITION_NAMES.get(c, c)}\n(n={n_by_cond[c]})" for c in conds],
                  fontsize=9, color=text)
    ax.set_ylim(0, 110)
    ax.set_yticks(range(0, 101, 20))
    ax.set_ylabel("Tỉ lệ đúng (%)", color=text)
    ax.tick_params(colors=muted, length=0)
    ax.grid(axis="y", color=grid, linewidth=0.8, zorder=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(muted)
    if ALL in conds and len(conds) > 1:  # tách cột tổng khỏi các điều kiện
        ax.axvline(len(conds) - 1.5, color=grid, linewidth=1, zorder=1)
    title = f"Tỉ lệ phát hiện đúng 4 góc (sai số ≤ {CORRECT_TOL_RATIO:.0%} đường chéo)"
    if len(method_order) == 1:
        title += f" — {methods.LABELS.get(method_order[0], method_order[0])}"
    else:
        ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0, -0.16),
                  ncol=len(method_order))
    ax.set_title(title, fontsize=11, color=text, loc="left")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def run(raw_dir: Path, ann_dir: Path, out_dir: Path, failures_dir: Path | None,
        method_names: list[str]) -> dict:
    """Chạy toàn bộ và ghi kết quả. Trả về thông tin chạy (kèm summary nếu có)."""
    rows, info = evaluate_images(raw_dir, ann_dir, method_names, failures_dir)
    info["summary"] = []
    if not rows:
        return info
    summary = summarize(rows)
    write_csv(out_dir / "per_image.csv", per_image_records(rows))
    write_csv(out_dir / "summary.csv", summary)
    plot_accuracy(summary, out_dir / "accuracy_by_condition.png")
    info["summary"] = summary
    return info


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="So sánh các phương pháp phát hiện 4 góc.")
    parser.add_argument("--methods", nargs="+", default=list(methods.METHODS),
                        choices=list(methods.METHODS), help="Mặc định: mọi phương pháp trong METHODS")
    parser.add_argument("--raw-dir", type=Path, default=DATA_RAW)
    parser.add_argument("--ann-dir", type=Path, default=DATA_ANNOTATIONS)
    parser.add_argument("--out-dir", type=Path, default=RESULTS_DIR)
    parser.add_argument("--failures-dir", type=Path, default=FAILURES_DIR)
    parser.add_argument("--no-failures", action="store_true", help="Không lưu ảnh thất bại")
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = _build_parser().parse_args(argv)
    failures_dir = None if args.no_failures else args.failures_dir
    info = run(args.raw_dir, args.ann_dir, args.out_dir, failures_dir, args.methods)

    if info["unlabeled"]:
        print(f"Bỏ {len(info['unlabeled'])} ảnh chưa có nhãn: {', '.join(info['unlabeled'])}")
    if info["unreadable"]:
        print(f"Bỏ {len(info['unreadable'])} ảnh không đọc được: {', '.join(info['unreadable'])}")
    if info["skipped_methods"]:
        print(f"Bỏ qua phương pháp chưa làm: {', '.join(info['skipped_methods'])}")
    for m, n in info["errors"].items():
        if n and m not in info["skipped_methods"]:
            print(f"Cảnh báo: {m} báo lỗi trên {n} ảnh (tính là thất bại).")
    if not info["summary"]:
        print(f"Không có kết quả: cần ảnh trong {args.raw_dir} và nhãn trong {args.ann_dir}.")
        return 0

    print(f"\n{info['images']} ảnh có nhãn. Đúng khi sai số ≤ {CORRECT_TOL_RATIO:.0%} đường chéo.")
    print(f"{'điều kiện':<14}{'phương pháp':<12}{'n':>4}{'thấy':>6}{'đúng %':>9}"
          f"{'sai số px':>11}{'ms':>8}")
    for s in info["summary"]:
        print(f"{s['condition']:<14}{s['method']:<12}{s['n_images']:>4}{s['n_found']:>6}"
              f"{s['accuracy_pct']:>9}{s['mean_error_px']!s:>11}{s['mean_time_ms']:>8}")
    print(f"\nĐã ghi {args.out_dir}" + ("" if failures_dir is None else f" và {failures_dir}"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
