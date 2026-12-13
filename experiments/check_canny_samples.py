"""Kiểm tra nhanh PP1 (hoặc phương pháp khác) trên thư mục ảnh mẫu và lưu kết quả trực quan."""
import argparse
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from snapdocs import pipeline  # noqa: E402
from snapdocs.config import DATA_RAW, REPO_ROOT  # noqa: E402

_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def _draw_detected_quad(image: np.ndarray, corners: np.ndarray) -> np.ndarray:
    """Vẽ tứ giác 4 góc màu xanh lá lên bản sao ảnh gốc."""
    preview = image.copy()
    pts = np.round(corners).astype(np.int32)
    cv2.polylines(
        preview,
        [pts.reshape((-1, 1, 2))],
        isClosed=True,
        color=(0, 255, 0),
        thickness=3,
    )
    for x, y in pts:
        cv2.circle(preview, (int(x), int(y)), radius=6, color=(0, 255, 0), thickness=-1)
    return preview


def _list_images(input_dir: Path) -> list[Path]:
    """Liệt kê ảnh (.jpg, .jpeg, .png) trong thư mục, sắp xếp theo tên."""
    if not input_dir.is_dir():
        return []
    return sorted(
        (
            path
            for path in input_dir.iterdir()
            if path.is_file() and path.suffix.lower() in _IMAGE_EXTENSIONS
        ),
        key=lambda path: path.name,
    )


def run_preview(
    input_dir: Path,
    output_dir: Path,
    method: str = "canny",
) -> dict[str, int]:
    """Chạy phát hiện tài liệu trên toàn bộ ảnh trong input_dir và lưu kết quả vào output_dir."""
    image_paths = _list_images(input_dir)
    if not image_paths:
        return {"total": 0, "found": 0, "failed": 0}

    found_dir = output_dir / "found"
    failed_dir = output_dir / "failed"
    found_count = 0
    failed_count = 0

    for path in image_paths:
        image = cv2.imread(str(path))
        if image is None:
            failed_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, failed_dir / path.name)
            failed_count += 1
            continue

        result = pipeline.scan(
            image,
            method=method,
            enhance_mode=None,
            check_quality=False,
        )
        if result.found and result.corners is not None:
            found_dir.mkdir(parents=True, exist_ok=True)
            preview = _draw_detected_quad(image, result.corners)
            cv2.imwrite(str(found_dir / f"{path.stem}_detected.jpg"), preview)
            if result.warped is not None:
                cv2.imwrite(str(found_dir / f"{path.stem}_warped.jpg"), result.warped)
            found_count += 1
        else:
            failed_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, failed_dir / path.name)
            failed_count += 1

    return {
        "total": len(image_paths),
        "found": found_count,
        "failed": failed_count,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Chạy thử phát hiện tài liệu trên ảnh thật và lưu ảnh kiểm tra.",
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=DATA_RAW,
        help=f"Thư mục chứa ảnh đầu vào (mặc định: {DATA_RAW})",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPO_ROOT / "experiments" / "canny_preview",
        help="Thư mục lưu kết quả found/ và failed/",
    )
    parser.add_argument(
        "--method",
        type=str,
        default="canny",
        help="Tên phương pháp trong snapdocs.methods.METHODS (mặc định: canny)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Điểm vào CLI để chạy kiểm tra mẫu và in tóm tắt."""
    # Console Windows mặc định cp1252 không in được tiếng Việt.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = _build_parser().parse_args(argv)
    counts = run_preview(args.input_dir, args.output_dir, method=args.method)
    if counts["total"] == 0:
        print(f"Không có ảnh (.jpg/.jpeg/.png) trong thư mục: {args.input_dir}")
        return 0

    print(
        f"Đã xử lý {counts['total']} ảnh ({args.method}): "
        f"thành công {counts['found']}, thất bại {counts['failed']}. "
        f"Lưu tại: {args.output_dir}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
