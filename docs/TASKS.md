# Tasks

Phân công dưới đây là **đề xuất**, nhóm duyệt/đổi được. Trạng thái: `todo` / `doing` / `done`. Hạn là **23:59 của ngày ghi**. Lập 6/12/2026; thi/nộp **12/01/2027** (hình thức chính xác: chưa rõ, cần hỏi GV).

Phân luồng: **A** = phương pháp 1 + warp + enhance · **B** = phương pháp 2 + cảnh báo chất lượng · **C** = dữ liệu + nhãn + đánh giá + GUI.

## Vai trò và công việc chính

| Người | Luồng | Công việc chính (code) | Vai trò báo cáo |
|---|---|---|---|
| **Phi** | A | T04 Canny + Contour, T05 warp, T10 enhance, T12 Hough (tuỳ chọn) | Viết phần kỹ thuật của mình (PP1, warp, enhance) gửi Huấn |
| **Huấn** | B | T06 Otsu/Adaptive + Morphology + Hull, T09 cảnh báo chất lượng | **Viết báo cáo chính** (chủ biên): xương sống, phần PP2 + chất lượng, ghép phần của người khác |
| **Việt** | C | T03 dữ liệu, T07 công cụ nhãn, T08 đánh giá, T11 GUI | **Tổng hợp và duyệt báo cáo**: kiểm số liệu, đối chiếu spec, chốt bản nộp; làm slide |

**Quyền merge:** chỉ Phi và Việt, được tự merge PR của mình. Huấn chỉ tạo commit và PR; PR của Huấn do Phi hoặc Việt xem nhanh rồi merge.

## Quy ước theo dõi
- **Mốc đồng bộ mỗi Chủ nhật (13/12, 20/12, 27/12, 3/1, 10/1):** mỗi người đã push nhánh `dev/<tên>` và cập nhật trạng thái các task của mình trong file này; cả nhóm nhắn nhanh "xong gì / vướng gì".
- Trễ hạn quá 2 ngày hoặc vướng thì báo cả nhóm để chia lại việc, không chờ đến mốc sau.
- Phụ thuộc chính: **ảnh (T03)** và **nhãn (T07)** là đầu vào của đánh giá (T08) và chỉnh tham số (T04, T06, T09, T10) → ưu tiên làm sớm.

## Lịch chi tiết theo tuần

### Tuần 1 — 7/12 → 13/12: dữ liệu và hai phương pháp đầu

| ID | Việc | Người | Hạn | Xong khi |
|---|---|---|---|---|
| T17a | Merge PR #3 (thiết kế chung) vào `main` | Phi | 7/12 | `main` có `DESIGN.md`, `pipeline.py` |
| T00 | Mỗi người merge `origin/main` vào nhánh của mình, đổi remote sang tên repo mới, đọc `docs/DESIGN.md` | Huấn, Việt | 7/12 | `dev/huan`, `dev/viet` có commit đầu tiên (push) |
| T03a | Chụp ≥ 15 ảnh/người, phủ 5 điều kiện (≥ 3 ảnh mỗi điều kiện), gửi Việt | Phi, Huấn, Việt | 8/12 | Ảnh gốc gửi vào nhóm / thư mục chung |
| T05 | `warp.warp` + test ảnh tổng hợp (góc biết trước, kiểm kích thước đầu ra) | Phi | 8/12 | PR vào `main`, test qua |
| T03b | Gom ảnh cả nhóm, resize ≤ 1600 px, đặt tên `<điều-kiện>_<NNN>.jpg`, commit vào `data/raw/` (≥ 40 ảnh, mỗi điều kiện ≥ 8) | Việt | 9/12 | `data/raw/` đủ ảnh; PR vào `main` |
| T07a | `experiments/annotate.py`: click 4 góc → JSON, hoàn tác, bỏ qua (xem `DESIGN.md` mục 4) | Việt | 9/12 | Chạy được trên ≥ 3 ảnh, JSON đúng định dạng |
| T04 | `detect_canny.detect` (Canny → contour → approxPolyDP) + test ảnh tổng hợp | Phi | 10/12 | PR vào `main`, test qua, chạy được qua `pipeline.scan` |
| T06 | `detect_threshold.detect` (Otsu/Adaptive → closing → hull) + test ảnh tổng hợp | Huấn | 11/12 | PR từ `dev/huan`, test qua, chạy qua `pipeline.scan` |
| T07b | Gán nhãn 4 góc toàn bộ ảnh trong `data/raw/` | Việt, Huấn (chia đôi) | 12/12 | Mỗi ảnh có JSON trong `data/annotations/` |
| T04b | Chạy PP1 trên ảnh thật, lưu 5 ảnh thành công + 3 ảnh thất bại, ghi nhận xét ngắn vào `docs/DECISIONS.md` | Phi | 13/12 | Có ảnh minh hoạ + nhận xét |
| T06b | Như trên cho PP2 | Huấn | 13/12 | Có ảnh minh hoạ + nhận xét |
| T09a | Thử đo độ mờ (phương sai Laplacian) trên ảnh mẫu, ghi số vài ảnh rõ/mờ | Huấn | 13/12 | Có bảng số nháp |
| ĐB1 | **Mốc đồng bộ 13/12** | cả nhóm | 13/12 | PP1, PP2, warp chạy được; ≥ 40 ảnh; nhãn xong |

### Tuần 2 — 14/12 → 20/12: đánh giá và chất lượng

| ID | Việc | Người | Hạn | Xong khi |
|---|---|---|---|---|
| T08a | `experiments/run_compare.py`: chạy mọi phương pháp, ghi `per_image.csv`, `summary.csv` | Việt | 17/12 | Chạy end-to-end trên ảnh thật |
| T10 | `enhance.enhance`: equalize, CLAHE, Otsu, Adaptive; script so sánh trước/sau trên vài ảnh | Phi | 18/12 | PR vào `main`, test qua, có ảnh trước/sau |
| T08b | Biểu đồ `accuracy_by_condition.png`, ảnh thất bại vào `experiments/failures/`; chạy lại sau khi PP1/PP2 chỉnh tham số | Việt | 19/12 | `experiments/results/` đầy đủ |
| T04c, T06c | Chỉnh tham số PP1, PP2 dựa trên kết quả T08a (ghi lý do vào `DECISIONS.md`) | Phi, Huấn | 19/12 | Tỉ lệ đúng cải thiện hoặc ghi rõ vì sao không |
| T09 | `quality.check`: mờ, quá xa, nghiêng; ngưỡng lấy từ phân bố trên ảnh thật; test | Huấn | 19/12 | PR từ `dev/huan`, ngưỡng ghi vào `DECISIONS.md` |
| T12a | **Quyết định có làm Hough không** (làm nếu PP1, PP2, T08 xong và còn thời gian) | cả nhóm | 20/12 | Ghi quyết định vào `DECISIONS.md` |
| ĐB2 | **Mốc đồng bộ 20/12** | cả nhóm | 20/12 | Có bảng kết quả so sánh PP1 vs PP2 theo điều kiện |

### Tuần 3 — 21/12 → 27/12: giao diện và dừng tính năng

| ID | Việc | Người | Hạn | Xong khi |
|---|---|---|---|---|
| T11 | GUI hai cửa sổ trong `app/` (xem `DESIGN.md` mục 5) | Việt | 26/12 | Mở ảnh, chọn phương pháp, xem ảnh gốc/đã quét/cảnh báo |
| T12 | *(tuỳ chọn)* Hough Line: `detect_hough.py` + thêm vào `METHODS` + chạy lại `run_compare` | Phi | 26/12 | Chỉ làm nếu T12a quyết định làm |
| T13 | **Dừng thêm tính năng** (sau mốc này chỉ sửa lỗi và viết báo cáo) | cả nhóm | 27/12 | Không merge tính năng mới |
| ĐB3 | **Mốc đồng bộ 27/12** | cả nhóm | 27/12 | `main` chạy được GUI + `run_compare` trọn vẹn |

### Tuần 4 — 28/12 → 3/1: viết báo cáo

| ID | Việc | Người | Hạn | Xong khi |
|---|---|---|---|---|
| T14a | Mỗi người viết phần kỹ thuật của mình, gửi Huấn: Phi (PP1, warp, enhance, Hough nếu có), Việt (dữ liệu, đánh giá, GUI), Huấn (PP2, chất lượng) | Phi, Việt, Huấn | 29/12 | Đúng với code, hình/bảng từ `experiments/` |
| T14b | **Báo cáo chính**: xương sống, ghép các phần, văn phong thống nhất (dàn ý ở `DESIGN.md` mục 6) | Huấn | 3/1 | Bản nháp đủ mục, không còn `CHƯA CÓ SỐ LIỆU` |
| ĐB4 | **Mốc đồng bộ 3/1** | cả nhóm | 3/1 | Bản nháp báo cáo đã đưa Việt |

### Tuần 5 — 4/1 → 10/1: duyệt, slide, luyện

| ID | Việc | Người | Hạn | Xong khi |
|---|---|---|---|---|
| T14c | **Tổng hợp và duyệt báo cáo**: kiểm số với `experiments/results/`, đối chiếu spec/code, góp ý, chốt bản nộp | Việt | 6/1 | Bản chốt; Huấn sửa theo góp ý |
| T14d | Sửa báo cáo theo góp ý của Việt | Huấn | 7/1 | Bản cuối |
| T15a | Làm slide từ báo cáo | Việt | 8/1 | Slide đủ |
| T15b | Demo thử trọn vẹn 1 lần trên máy sẽ dùng; sửa lỗi phát sinh | cả nhóm | 9/1 | Demo chạy không lỗi |
| T16 | Luyện hỏi đáp: mỗi người nắm phần mình, hỏi chéo | cả nhóm | 10/1 | Mỗi người trả lời được phần mình |
| ĐB5 | **Mốc đồng bộ 10/1**; nộp/thi **12/1** | cả nhóm | 10/1 | Mọi thứ đã sẵn sàng |

## Việc chung và đã xong

| ID | Việc | Người | Hạn | Trạng thái |
|---|---|---|---|---|
| T01 | Cập nhật sheet đăng ký của lớp theo tên đề tài đã chốt | cả nhóm | 29/11 | todo *(chưa kiểm tra sheet)* |
| T02 | Dựng khung repo, quy trình, nhánh | Phi | 29/11 | done |
| T17 | Thiết kế chung: `DESIGN.md`, `pipeline.scan`, `methods.METHODS`, `utils` + test | Phi | 3/12 | done (PR #3 chờ merge) |
| T18 | Hỏi GV: hình thức thi, hạn nộp, số trang, thang điểm (xem README mục 8) | Việt (hoặc ai gặp GV) | 13/12 | todo |

## Tóm tắt theo người

**Phi:** 7/12 merge PR #3 · 8/12 T05 warp · 10/12 T04 PP1 · 13/12 T04b ảnh minh hoạ · 18/12 T10 enhance · 19/12 chỉnh tham số PP1 · 26/12 T12 Hough (tuỳ chọn) · 29/12 viết phần kỹ thuật PP1/warp/enhance.

**Huấn:** 7/12 merge main vào `dev/huan` và push · 11/12 T06 PP2 · 13/12 T06b, T09a · 19/12 T09 chất lượng, chỉnh tham số PP2 · 29/12 viết phần PP2 + chất lượng · 3/1 **báo cáo chính** · 7/1 sửa theo góp ý.

**Việt:** 7/12 merge main vào `dev/viet` và push · 9/12 T03b gom ảnh, T07a công cụ nhãn · 12/12 T07b gán nhãn · 17/12 T08a `run_compare` · 19/12 T08b biểu đồ · 26/12 T11 GUI · 29/12 viết phần dữ liệu/đánh giá/GUI · 6/1 **duyệt báo cáo** · 8/1 slide.
