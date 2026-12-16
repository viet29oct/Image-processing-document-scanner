"""So sánh trước/sau tăng cường ảnh. Nắn phẳng theo nhãn góc (không phụ thuộc phương pháp detect).

Chạy:  python experiments/compare_enhance.py
Ra:    experiments/results/enhance_<tên ảnh>.png
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from snapdocs.config import DATA_ANNOTATIONS, DATA_RAW, RESULTS_DIR  # noqa: E402
from snapdocs.enhance import enhance  # noqa: E402
from snapdocs.utils import to_gray  # noqa: E402
from snapdocs.warp import warp  # noqa: E402

MODES = ("equalize", "clahe", "otsu", "adaptive")
PANEL_HEIGHT = 700


def _panel(image: np.ndarray, label: str) -> np.ndarray:
    width = round(image.shape[1] * PANEL_HEIGHT / image.shape[0])
    small = cv2.resize(image, (width, PANEL_HEIGHT), interpolation=cv2.INTER_AREA)
    bar = np.full((36, width), 255, np.uint8)
    cv2.putText(bar, label, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, 0, 2)
    return cv2.copyMakeBorder(np.vstack([bar, small]), 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=0)


def compare(image: np.ndarray, corners: np.ndarray) -> np.ndarray:
    warped = warp(image, corners)
    panels = [_panel(to_gray(warped), "goc (xam)")]
    panels += [_panel(enhance(warped, mode), mode) for mode in MODES]
    return np.hstack(panels)


def main() -> int:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for path in sorted(DATA_RAW.glob("*.jpg")):
        label = DATA_ANNOTATIONS / f"{path.stem}.json"
        if not label.is_file():
            continue
        corners = np.float32(json.loads(label.read_text(encoding="utf-8"))["corners"])
        cv2.imwrite(str(RESULTS_DIR / f"enhance_{path.stem}.png"), compare(cv2.imread(str(path)), corners))
        count += 1
    print(f"Saved {count} images to {RESULTS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
