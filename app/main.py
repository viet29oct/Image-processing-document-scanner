"""GUI Tkinter: chọn ảnh, chọn phương pháp, xem 4 góc, ảnh đã quét và cảnh báo. (T11)

Chạy: python app/main.py [thư-mục-ảnh]   (mặc định data/raw)
GUI chỉ gọi pipeline.scan và đọc methods.LABELS; không tự ghép các bước.
"""
import base64
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from snapdocs import methods, pipeline  # noqa: E402

PANEL = (520, 520)  # khung hiển thị tối đa
COMPARE_PANEL = (300, 290)  # khung nhỏ trong cửa sổ so sánh
ENHANCE_MODES = ["(không)", "adaptive", "clahe", "equalize", "otsu"]
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp"}


def to_photo(image: np.ndarray, box=PANEL) -> tk.PhotoImage:
    """Thu ảnh vừa khung rồi chuyển qua PNG cho Tk (không cần Pillow)."""
    h, w = image.shape[:2]
    s = min(box[0] / w, box[1] / h, 1.0)
    if s < 1.0:
        image = cv2.resize(image, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    ok, png = cv2.imencode(".png", image)
    return tk.PhotoImage(data=base64.b64encode(png.tobytes()))


def draw_corners(image: np.ndarray, corners: np.ndarray | None) -> np.ndarray:
    out = image.copy()
    if corners is not None:
        t = max(2, round(max(out.shape[:2]) / 250))
        cv2.polylines(out, [corners.astype(int)], True, (0, 220, 0), t)
        for i, p in enumerate(corners.astype(int)):
            cv2.circle(out, tuple(p), t * 3, (0, 0, 255), -1)
            cv2.putText(out, "TL TR BR BL".split()[i], tuple(p + t * 4), cv2.FONT_HERSHEY_SIMPLEX,
                        t / 3, (255, 0, 0), t)
    return out


class App(tk.Tk):
    def __init__(self, folder: Path):
        super().__init__()
        self.title("SnapDocs — quét và hiệu chỉnh ảnh giấy tờ")
        self.paths: list[Path] = []
        self.image: np.ndarray | None = None
        self.result: pipeline.ScanResult | None = None
        self.method = tk.StringVar(value=next(iter(methods.METHODS)))
        self.enh = tk.StringVar(value="adaptive")
        self._photos = []
        self._compare_win: tk.Toplevel | None = None
        self._build()
        self.load_folder(folder)

    def _build(self):
        left = ttk.Frame(self, padding=8)
        left.grid(row=0, column=0, sticky="ns")
        ttk.Button(left, text="Mở thư mục", command=self.pick_folder).pack(fill="x")
        ttk.Button(left, text="Mở ảnh", command=self.pick_file).pack(fill="x", pady=2)
        box = ttk.Frame(left)
        box.pack(fill="both", expand=True, pady=4)
        self.listbox = tk.Listbox(box, width=28, height=16, exportselection=False)
        sb = ttk.Scrollbar(box, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=sb.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.listbox.bind("<<ListboxSelect>>", lambda e: self.select())
        ttk.Label(left, text="Phương pháp:").pack(anchor="w")
        for key, label in methods.LABELS.items():
            ttk.Radiobutton(left, text=label, value=key, variable=self.method,
                            command=self.scan).pack(anchor="w")
        ttk.Label(left, text="Tăng cường:").pack(anchor="w", pady=(6, 0))
        cb = ttk.Combobox(left, values=ENHANCE_MODES, textvariable=self.enh, state="readonly")
        cb.pack(fill="x")
        cb.bind("<<ComboboxSelected>>", lambda e: self.scan())
        ttk.Button(left, text="Quét", command=self.scan).pack(fill="x", pady=(8, 2))
        ttk.Button(left, text="Lưu kết quả", command=self.save).pack(fill="x")
        ttk.Button(left, text="So sánh các phương pháp", command=self.compare).pack(fill="x", pady=2)

        right = ttk.Frame(self, padding=8)
        right.grid(row=0, column=1, sticky="nsew")
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        views = ttk.Frame(right)
        views.pack(fill="both", expand=True)
        self.orig = ttk.Label(views, text="Ảnh gốc + 4 góc", anchor="center", relief="groove")
        self.scanned = ttk.Label(views, text="Ảnh đã quét", anchor="center", relief="groove")
        self.orig.pack(side="left", fill="both", expand=True, padx=(0, 4))
        self.scanned.pack(side="left", fill="both", expand=True)
        self.info = tk.Text(right, height=6, wrap="word", state="disabled")
        self.info.pack(fill="x", pady=(6, 0))

    # ---- nạp ảnh
    def load_folder(self, folder: Path):
        self.paths = sorted(p for p in folder.glob("*") if p.suffix.lower() in IMAGE_EXT) if folder.is_dir() else []
        self.listbox.delete(0, "end")
        for p in self.paths:
            self.listbox.insert("end", p.name)
        if self.paths:
            self.listbox.selection_set(0)
            self.select()

    def pick_folder(self):
        d = filedialog.askdirectory(initialdir=ROOT / "data")
        if d:
            self.load_folder(Path(d))

    def pick_file(self):
        f = filedialog.askopenfilename(initialdir=ROOT / "data", filetypes=[("Ảnh", "*.jpg *.jpeg *.png *.bmp")])
        if f:
            self.paths = [Path(f)]
            self.listbox.delete(0, "end")
            self.listbox.insert("end", Path(f).name)
            self.listbox.selection_set(0)
            self.select()

    def select(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        data = np.fromfile(str(self.paths[sel[0]]), np.uint8)  # đọc được cả đường dẫn có dấu
        self.image = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if self.image is None:
            messagebox.showerror("Lỗi", "Không đọc được ảnh")
            return
        self.scan()

    # ---- xử lý
    def scan(self):
        if self.image is None:
            return
        mode = None if self.enh.get() == "(không)" else self.enh.get()
        self.result = pipeline.scan(self.image, self.method.get(), mode)
        r = self.result
        self._show(self.orig, draw_corners(self.image, r.corners))
        out = r.enhanced if r.enhanced is not None else r.warped
        if out is not None:
            self._show(self.scanned, cv2.cvtColor(out, cv2.COLOR_GRAY2BGR) if out.ndim == 2 else out)
        else:
            self.scanned.config(image="", text="Không quét được")
        lines = ["Cảnh báo: " + ("; ".join(r.warnings) if r.warnings else "không có")]
        if r.errors:
            lines.append("Lỗi/bước chưa làm: " + "; ".join(r.errors))
        if not r.found:
            lines.append("Không tìm thấy 4 góc, thử phương pháp khác.")
        self._text("\n".join(lines))

    def compare(self):
        if self.image is None:
            return
        """Mở cửa sổ đặt cạnh nhau: mỗi phương pháp một cột, trên là 4 góc, dưới là ảnh nắn phẳng."""
        if self._compare_win is not None:
            self._compare_win.destroy()
        win = self._compare_win = tk.Toplevel(self)
        sel = self.listbox.curselection()
        win.title("So sánh các phương pháp" + (f" — {self.paths[sel[0]].name}" if sel else ""))
        win.photos = []  # giữ tham chiếu để Tk không xoá ảnh
        for col, (key, label) in enumerate(methods.LABELS.items()):
            r = pipeline.scan(self.image, key, None, check_quality=False)
            ttk.Label(win, text=label, font=("", 10, "bold")).grid(row=0, column=col, pady=(8, 2))
            self._compare_cell(win, 1, col, draw_corners(self.image, r.corners), "")
            self._compare_cell(win, 2, col, r.warped, "; ".join(r.errors) or "Không tìm thấy 4 góc")
            win.columnconfigure(col, weight=1)
        ttk.Label(win, text="Ứng dụng không tự biết phương pháp nào đúng: "
                            "hãy xem khung xanh có trùng mép giấy không.").grid(
            row=3, column=0, columnspan=len(methods.LABELS), pady=8)

    @staticmethod
    def _compare_cell(win: tk.Toplevel, row: int, col: int, image: np.ndarray | None, missing: str):
        cell = ttk.Label(win, anchor="center", relief="groove")
        if image is None:
            cell.config(text=missing, wraplength=COMPARE_PANEL[0] - 20)
        else:
            win.photos.append(to_photo(image, COMPARE_PANEL))
            cell.config(image=win.photos[-1])
        cell.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")

    def save(self):
        r = self.result
        out = None if r is None else (r.enhanced if r.enhanced is not None else r.warped)
        if out is None:
            messagebox.showinfo("Lưu", "Chưa có ảnh đã quét")
            return
        f = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if f:
            ok, buf = cv2.imencode(".png", out)
            buf.tofile(f)

    def _show(self, label: ttk.Label, image: np.ndarray):
        photo = to_photo(image)
        self._photos.append(photo)
        self._photos = self._photos[-4:]
        label.config(image=photo, text="")

    def _text(self, s: str):
        self.info.config(state="normal")
        self.info.delete("1.0", "end")
        self.info.insert("end", s)
        self.info.config(state="disabled")


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "raw"
    App(folder).mainloop()
