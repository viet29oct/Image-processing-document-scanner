# Thiết kế

Bản thiết kế để ba người làm song song mà ghép được với nhau. Môn này thoáng và được dùng AI, nên đây là **định hướng, không phải luật cứng**: thấy cách khác hợp lý hơn thì cứ đổi, chỉ cần sửa lại file này (và `DECISIONS.md` nếu ảnh hưởng người khác).

## 1. Luồng xử lý

```mermaid
flowchart LR
    A[Ảnh chụp BGR] --> Q{{quality.check}}
    A --> D["detect (METHODS)<br/>canny | threshold | (hough)"]
    D -->|4 góc / None| O[order_points]
    O --> W[warp.warp<br/>biến đổi phối cảnh]
    W --> E[enhance.enhance<br/>equalize/CLAHE/otsu/adaptive]
    E --> R[ScanResult]
    Q -->|cảnh báo| R
    R --> G[app/ GUI]
    R --> X[experiments/run_compare.py]
    L[data/annotations/*.json] --> X
    X --> C[results/*.csv, *.png]
```

Một điểm vào duy nhất: `pipeline.scan(image, method, enhance_mode)` → `ScanResult`. GUI và thí nghiệm đều gọi hàm này, không tự ghép các bước.

## 2. Module và giao diện

| Module | Hàm | Vào → Ra | Người | Trạng thái |
|---|---|---|---|---|
| `__init__` | `order_points(pts)` | 4 điểm bất kỳ → (4,2) TL,TR,BR,BL | — | xong |
| `config` | hằng số | — | — | xong |
| `utils` | `resize_long_side`, `to_original`, `to_gray` | thu nhỏ để xử lý, đổi toạ độ về ảnh gốc | — | xong |
| `methods` | `METHODS`, `LABELS` | tên → hàm `detect` | — | xong |
| `pipeline` | `scan(...)` → `ScanResult` | ghép detect → warp → enhance + quality | — | xong |
| `detect_canny` | `detect(img)` | BGR → (4,2) theo ảnh gốc \| None | Phi | xong |
| `detect_threshold` | `detect(img)` | như trên | Huấn | khung |
| `warp` | `warp(img, corners)` | → ảnh đã nắn | Phi | xong |
| `enhance` | `enhance(img, mode)` | → ảnh xám/nhị phân | Phi | xong |
| `quality` | `check(img, corners)` | → `list[str]` cảnh báo | Huấn | khung |
| `evaluate` | `corner_error`, `match_error`, `tolerance_px` | → px | Việt | xong |

`ScanResult`: `method`, `corners`, `warped`, `enhanced`, `warnings`, `errors`, `found`. Bước nào chưa làm hoặc lỗi thì ghi vào `errors` và chạy tiếp, nên GUI và thí nghiệm dựng được ngay khi các module còn rỗng.

### Khung chung cho một phương pháp detect
```python
def detect(image):
    small, s = resize_long_side(image)          # utils
    gray = to_gray(small)
    ...                                          # phần riêng của từng phương pháp
    quad = ...                                   # (4,2) trên ảnh nhỏ, hoặc None
    return None if quad is None else order_points(to_original(quad, s))
```
Phần riêng:
- **PP1 (canny):** GaussianBlur → Canny → findContours → sắp theo diện tích → approxPolyDP; lấy contour đầu tiên có 4 đỉnh và diện tích ≥ `MIN_AREA_RATIO`.
- **PP2 (threshold):** GaussianBlur → Otsu hoặc Adaptive → closing (morphology) → contour lớn nhất → convexHull → approxPolyDP (tăng epsilon dần đến khi còn 4 đỉnh); nếu không ra 4 đỉnh thì dùng `minAreaRect`.
- **PP3 (hough, tuỳ chọn):** Canny → HoughLinesP → gom 2 nhóm đường theo góc → chọn 2 cạnh ngoài cùng mỗi nhóm → 4 giao điểm.

### warp
Kích thước đầu ra: bắt đầu từ rộng = max(|TR−TL|, |BR−BL|), cao = max(|BL−TL|, |BR−TR|), rồi kéo dài cạnh bị co ngắn cho đúng tỉ lệ trang (`page_aspect`, giả định tiêu cự `WARP_FOCAL_RATIO`). `getPerspectiveTransform(corners, dst)` → `warpPerspective`.

### quality
Trả về danh sách chuỗi ngắn để GUI hiển thị, ví dụ `"Ảnh mờ"`, `"Tài liệu quá nhỏ (quá xa)"`, `"Tài liệu nghiêng mạnh"`, `"Không tìm thấy tài liệu"`. Chỉ số gợi ý: phương sai Laplacian (mờ), diện tích tứ giác / diện tích ảnh (xa), góc trong lệch 90° lớn nhất (nghiêng). Ngưỡng lấy từ phân bố trên ảnh thật.

## 3. Đánh giá (`experiments/run_compare.py`)

1. Duyệt `data/raw/*.jpg`; điều kiện lấy từ tiền tố tên file.
2. Đọc nhãn `data/annotations/<tên>.json`; ảnh thiếu nhãn thì bỏ và đếm.
3. Với mỗi phương pháp trong `METHODS`: `scan(img, m, enhance_mode=None, check_quality=False)`; tính `match_error` (ghép cặp góc cho sai số nhỏ nhất, vì ảnh xoay gần 45° có thể lệch thứ tự TL/TR/BR/BL giữa nhãn và dự đoán); đúng khi ≤ `tolerance_px` = `CORRECT_TOL_RATIO × đường chéo`. Phương pháp còn là khung (`NotImplementedError`) thì bỏ qua và in ra.
4. Ghi `results/per_image.csv` (cột như CONVENTIONS mục 5), `results/summary.csv` (điều kiện × phương pháp, thêm dòng `tat-ca`: số ảnh, số tìm thấy, tỉ lệ đúng, sai số TB, thời gian TB), biểu đồ cột `results/accuracy_by_condition.png`.
5. Ảnh thất bại: vẽ góc dự đoán (đỏ) và góc chuẩn (xanh) lưu vào `failures/`.

## 4. Công cụ gán nhãn (`experiments/annotate.py`, Việt)

- Mở lần lượt ảnh chưa có nhãn trong `data/raw/` bằng `cv2.imshow` (hoặc Tkinter).
- Click trái 4 góc; `z` hoàn tác điểm cuối; `Enter`/`s` lưu khi đủ 4 điểm (tự `order_points`); `n` bỏ qua; `q` thoát.
- Lưu `data/annotations/<tên>.json` = `{"corners": [[x,y]×4]}` theo toạ độ ảnh trong `data/raw/`.
- Gợi ý sẵn 4 góc bằng `pipeline.scan` (mặc định PP1, đổi bằng `--suggest`, tắt bằng `--no-suggest`); bấm gần một điểm rồi kéo để chỉnh. `r` xoá hết điểm.
- Chia việc gán nhãn: `--part k/3` lấy ảnh thứ k, k+3, k+6, … nên mỗi người có đủ các điều kiện. `--redo <tên-ảnh>` mở lại ảnh đã có nhãn để sửa.

## 5. Giao diện (`app/main.py`, Việt)

```
┌───────────────────────────┬─────────────────────────────────────────┐
│ [Mở thư mục] [Mở ảnh]     │  Ảnh gốc + 4 góc     │  Ảnh đã quét     │
│ ┌───────────────────────┐ │                      │                  │
│ │ danh sách ảnh         │ │                      │                  │
│ └───────────────────────┘ │                      │                  │
│ Phương pháp: (•)PP1 ( )PP2│─────────────────────────────────────────│
│ Tăng cường: [adaptive ▾]  │  Cảnh báo: Ảnh mờ; ...                  │
│ [Quét]  [Lưu kết quả]     │  Lỗi/bước chưa làm: warp: chưa làm      │
│ [So sánh 2 phương pháp]   │                                         │
└───────────────────────────┴─────────────────────────────────────────┘
```
Theo mẫu GV gợi ý (trái: danh sách ảnh + nút chức năng; phải: kết quả). Danh sách phương pháp lấy từ `methods.LABELS`. Tkinter + Pillow hoặc chuyển ảnh sang `PhotoImage` qua PNG. Muốn đẹp hơn (Streamlit, Gradio, web) cũng được, ghi vào DECISIONS.md.

## 6. Dàn ý báo cáo (Huấn viết chính)

1. **Mở đầu:** bài toán quét giấy tờ bằng điện thoại, thách thức (nền, ánh sáng, nghiêng, che góc), mục tiêu, phạm vi.
2. **Cơ sở lý thuyết:** lọc không gian, threshold/Otsu/Adaptive (Ch2); histogram, cân bằng histogram (Ch3); gradient, Canny, contour (Ch4); phần ngoài slide: approxPolyDP, morphology, convex hull, biến đổi phối cảnh (Hough nếu làm).
3. **Phương pháp đề xuất:** sơ đồ luồng (mục 1), PP1, PP2, warp, enhance, cảnh báo chất lượng.
4. **Dữ liệu và đánh giá:** cách chụp, 5 điều kiện, gán nhãn, chỉ số (tỉ lệ đúng, sai số góc).
5. **Kết quả:** bảng `summary.csv`, biểu đồ, ảnh minh hoạ thành công/thất bại, so sánh enhance trước/sau.
6. **Thảo luận:** PP nào mạnh/yếu ở điều kiện nào và vì sao; giới hạn (ít ảnh, ngưỡng tự chọn).
7. **Ứng dụng (GUI)** và **kết luận, hướng phát triển.**
Phụ lục: phân công, hướng dẫn chạy.

## 7. Còn mở
- Ngưỡng cảnh báo chất lượng (chờ dữ liệu).
- Chọn `CORRECT_TOL_RATIO` cuối cùng sau khi xem phân bố sai số.
- Có làm PP3 Hough không (quyết định sau 20/12).
