"""Gán nhãn 4 góc tài liệu cho ảnh trong data/raw/ (xem docs/DESIGN.md mục 4).

Chạy:  python experiments/annotate.py                 # mọi ảnh chưa có nhãn
       python experiments/annotate.py --part 2/3      # phần thứ 2 khi chia 3 người
       python experiments/annotate.py --redo che-goc_003.jpg   # sửa nhãn đã có

Thao tác trong cửa sổ:
  click trái        thêm điểm (tối đa 4); bấm gần điểm có sẵn rồi kéo để chỉnh
  z                 hoàn tác điểm cuối
  r                 xoá hết điểm
  Enter hoặc s      lưu (cần đủ 4 điểm, tự sắp TL, TR, BR, BL) rồi sang ảnh sau
  n                 bỏ qua ảnh này
  q hoặc Esc        thoát
"""
import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from snapdocs import order_points, pipeline  # noqa: E402
from snapdocs.config import DATA_ANNOTATIONS, DATA_RAW  # noqa: E402
from snapdocs.methods import METHODS  # noqa: E402

_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
_WINDOW = "annotate"
_BAR_H = 44            # dải trạng thái dưới ảnh (px)
_GRAB_RADIUS = 12      # bấm trong bán kính này (px trên màn hình) thì kéo điểm cũ
_CORNER_NAMES = ("TL", "TR", "BR", "BL")
_KEY_ENTER = (10, 13)
_KEY_ESC = 27


# ---------- dữ liệu ----------

def list_images(raw_dir: Path) -> list[Path]:
    """Ảnh trong raw_dir, sắp theo tên."""
    if not raw_dir.is_dir():
        return []
    return sorted(
        (p for p in raw_dir.iterdir() if p.is_file() and p.suffix.lower() in _IMAGE_EXTENSIONS),
        key=lambda p: p.name,
    )


def annotation_path(image_path: Path, ann_dir: Path) -> Path:
    return ann_dir / f"{image_path.stem}.json"


def parse_part(text: str) -> tuple[int, int]:
    """'2/3' -> (2, 3). Lỗi định dạng thì ném ValueError."""
    k, n = (int(v) for v in text.split("/"))
    if not 1 <= k <= n:
        raise ValueError(f"phần {k}/{n} không hợp lệ")
    return k, n


def select_images(
    raw_dir: Path,
    ann_dir: Path,
    redo: bool = False,
    part: tuple[int, int] | None = None,
    names: list[str] | None = None,
) -> list[Path]:
    """Chọn ảnh cần gán nhãn.

    part=(k, n) lấy ảnh thứ k-1, k-1+n, ... trong danh sách đầy đủ, nên mỗi người nhận
    đủ các điều kiện và phần chia không đổi khi người khác đã gán nhãn xong.
    redo=False thì bỏ ảnh đã có JSON.
    """
    images = list_images(raw_dir)
    if part is not None:
        k, n = part
        images = images[k - 1::n]
    if names:
        wanted = {Path(name).name for name in names}
        images = [p for p in images if p.name in wanted]
    if not redo:
        images = [p for p in images if not annotation_path(p, ann_dir).exists()]
    return images


def order_corners(points: np.ndarray) -> np.ndarray:
    """Sắp 4 điểm TL, TR, BR, BL như pipeline (order_points).

    order_points dựa trên tổng/hiệu toạ độ nên trả điểm trùng khi tài liệu xoay gần 45°.
    Khi đó sắp theo góc quanh tâm (chiều kim đồng hồ), bắt đầu từ điểm có x+y nhỏ nhất.
    """
    pts = np.asarray(points, dtype=np.float32).reshape(4, 2)
    ordered = order_points(pts)
    if len(np.unique(ordered, axis=0)) == 4:
        return ordered
    center = pts.mean(axis=0)
    angles = np.arctan2(pts[:, 1] - center[1], pts[:, 0] - center[0])
    clockwise = pts[np.argsort(angles)]
    start = int(np.argmin(clockwise.sum(axis=1)))
    return np.roll(clockwise, -start, axis=0)


def load_corners(path: Path) -> np.ndarray | None:
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return np.asarray(data["corners"], dtype=np.float32).reshape(4, 2)


def save_corners(path: Path, corners: np.ndarray) -> np.ndarray:
    """Sắp thứ tự rồi ghi {"corners": [[x, y] x 4]}. Trả về các góc đã sắp."""
    ordered = order_corners(corners)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"corners": [[round(float(x), 1), round(float(y), 1)] for x, y in ordered]}
    path.write_text(json.dumps(payload) + "\n", encoding="utf-8")
    return ordered


def suggest_corners(image: np.ndarray, method: str) -> np.ndarray | None:
    """Gợi ý 4 góc bằng một phương pháp trong METHODS; lỗi hoặc không thấy thì None."""
    result = pipeline.scan(image, method=method, enhance_mode=None, check_quality=False)
    return result.corners


# ---------- trạng thái khi gán nhãn một ảnh ----------

@dataclass
class Annotator:
    """Các điểm đang đặt, theo toạ độ ảnh gốc. scale = kích thước hiển thị / kích thước gốc."""
    scale: float = 1.0
    points: list[list[float]] = field(default_factory=list)
    dragging: int | None = None

    def nearest(self, x: float, y: float, radius: float) -> int | None:
        """Chỉ số điểm gần (x, y) nhất trong bán kính radius (toạ độ ảnh gốc), hoặc None."""
        best, best_d = None, radius
        for i, (px, py) in enumerate(self.points):
            d = float(np.hypot(px - x, py - y))
            if d <= best_d:
                best, best_d = i, d
        return best

    def undo(self) -> None:
        if self.points:
            self.points.pop()
        self.dragging = None

    def reset(self) -> None:
        self.points.clear()
        self.dragging = None

    def on_mouse(self, event: int, dx: int, dy: int, img_w: int, img_h: int) -> None:
        """Xử lý chuột theo toạ độ màn hình (dx, dy)."""
        x = min(max(dx / self.scale, 0.0), img_w - 1.0)
        y = min(max(dy / self.scale, 0.0), img_h - 1.0)
        if event == cv2.EVENT_LBUTTONDOWN:
            if dy >= round(img_h * self.scale):  # bấm vào dải trạng thái
                return
            i = self.nearest(x, y, _GRAB_RADIUS / self.scale)
            if i is not None:
                self.dragging = i
            elif len(self.points) < 4:
                self.points.append([x, y])
        elif event == cv2.EVENT_MOUSEMOVE and self.dragging is not None:
            self.points[self.dragging] = [x, y]
        elif event == cv2.EVENT_LBUTTONUP:
            self.dragging = None


def render(display: np.ndarray, state: Annotator, lines: tuple[str, str]) -> np.ndarray:
    """Vẽ điểm, khung và dải trạng thái (chữ không dấu vì putText không có font tiếng Việt)."""
    h, w = display.shape[:2]
    canvas = np.zeros((h + _BAR_H, w, 3), dtype=np.uint8)
    canvas[:h] = display
    pts = [(round(x * state.scale), round(y * state.scale)) for x, y in state.points]

    if len(pts) == 4:
        ordered = order_corners(np.array(state.points)) * state.scale
        poly = np.round(ordered).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(canvas, [poly], isClosed=True, color=(0, 255, 0), thickness=2)
        labels = [(tuple(int(v) for v in p), name) for p, name in zip(poly[:, 0], _CORNER_NAMES)]
    else:
        for a, b in zip(pts, pts[1:]):
            cv2.line(canvas, a, b, (0, 200, 255), 1)
        labels = [(p, str(i + 1)) for i, p in enumerate(pts)]

    for (x, y), text in labels:
        cv2.circle(canvas, (x, y), 6, (0, 0, 255), -1)
        cv2.circle(canvas, (x, y), 7, (255, 255, 255), 1)
        cv2.putText(canvas, text, (x + 9, y - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                    (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(canvas, text, (x + 9, y - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                    (255, 255, 255), 1, cv2.LINE_AA)

    for row, text in enumerate(lines):
        cv2.putText(canvas, text, (8, h + 17 + row * 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (230, 230, 230), 1, cv2.LINE_AA)
    return canvas


# ---------- vòng lặp giao diện ----------

def annotate_one(
    image_path: Path,
    ann_dir: Path,
    position: str,
    suggest: str | None,
    max_display: int,
) -> str:
    """Gán nhãn một ảnh. Trả về 'saved', 'skipped' hoặc 'quit'."""
    image = cv2.imread(str(image_path))
    if image is None:
        print(f"  Không đọc được {image_path.name}, bỏ qua.")
        return "skipped"
    img_h, img_w = image.shape[:2]
    scale = min(1.0, max_display / max(img_h, img_w))
    display = image if scale == 1.0 else cv2.resize(
        image, (round(img_w * scale), round(img_h * scale)), interpolation=cv2.INTER_AREA)

    out_path = annotation_path(image_path, ann_dir)
    state = Annotator(scale=scale)
    source = "trong"
    existing = load_corners(out_path)
    if existing is not None:
        state.points = existing.tolist()
        source = "nhan cu"
    elif suggest:
        guess = suggest_corners(image, suggest)
        if guess is not None:
            state.points = guess.tolist()
            source = f"goi y {suggest}"
        else:
            source = f"{suggest} khong thay"

    cv2.setMouseCallback(
        _WINDOW, lambda ev, x, y, _flags, _param: state.on_mouse(ev, x, y, img_w, img_h))
    help_line = "click/keo: dat diem | z: hoan tac | r: xoa | Enter/s: luu | n: bo qua | q: thoat"

    while True:
        status = f"[{position}] {image_path.name} | {len(state.points)}/4 diem | {source}"
        cv2.imshow(_WINDOW, render(display, state, (status, help_line)))
        key = cv2.waitKey(20)
        if cv2.getWindowProperty(_WINDOW, cv2.WND_PROP_VISIBLE) < 1:
            return "quit"
        if key == -1:
            continue
        key &= 0xFF
        if key in (ord("q"), _KEY_ESC):
            return "quit"
        if key == ord("n"):
            return "skipped"
        if key == ord("z"):
            state.undo()
        elif key == ord("r"):
            state.reset()
        elif key in (*_KEY_ENTER, ord("s")):
            if len(state.points) < 4:
                print(f"  Mới có {len(state.points)}/4 điểm, chưa lưu.")
                continue
            ordered = save_corners(out_path, np.array(state.points))
            print(f"  Đã lưu {out_path.name}: {np.round(ordered, 1).tolist()}")
            return "saved"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gán nhãn 4 góc tài liệu cho ảnh trong data/raw/.")
    parser.add_argument("names", nargs="*", help="Chỉ gán nhãn các ảnh này (tên file)")
    parser.add_argument("--raw-dir", type=Path, default=DATA_RAW)
    parser.add_argument("--ann-dir", type=Path, default=DATA_ANNOTATIONS)
    parser.add_argument("--part", type=str, default=None,
                        help="Phần k/n khi chia ảnh cho n người, ví dụ 1/3")
    parser.add_argument("--redo", action="store_true",
                        help="Mở cả ảnh đã có nhãn để sửa")
    parser.add_argument("--suggest", default="canny", choices=sorted(METHODS),
                        help="Phương pháp gợi ý sẵn 4 góc (mặc định: canny)")
    parser.add_argument("--no-suggest", action="store_true", help="Không gợi ý, tự click cả 4")
    parser.add_argument("--max-display", type=int, default=1000,
                        help="Cạnh dài tối đa khi hiển thị (px)")
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        part = parse_part(args.part) if args.part else None
    except ValueError as e:
        parser.error(f"--part: {e}")

    images = select_images(args.raw_dir, args.ann_dir, args.redo, part, args.names)
    if not images:
        print(f"Không có ảnh cần gán nhãn trong {args.raw_dir}")
        return 0

    print("Thao tác" + __doc__.split("Thao tác", 1)[1])
    print(f"{len(images)} ảnh cần gán nhãn.")
    counts = {"saved": 0, "skipped": 0}
    cv2.namedWindow(_WINDOW, cv2.WINDOW_AUTOSIZE)
    try:
        for i, path in enumerate(images, start=1):
            print(f"[{i}/{len(images)}] {path.name}")
            outcome = annotate_one(path, args.ann_dir, f"{i}/{len(images)}",
                                   None if args.no_suggest else args.suggest, args.max_display)
            if outcome == "quit":
                break
            counts[outcome] += 1
    finally:
        cv2.destroyAllWindows()

    left = len(select_images(args.raw_dir, args.ann_dir, False, part, args.names))
    print(f"Đã lưu {counts['saved']}, bỏ qua {counts['skipped']}. Còn {left} ảnh chưa có nhãn.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
