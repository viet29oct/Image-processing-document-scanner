# Tasks

Phân công dưới đây là **đề xuất**, nhóm duyệt/đổi trong tuần đầu. Trạng thái: `todo` / `doing` / `done`.

Phân luồng: **A** = phương pháp 1 + warp + enhance · **B** = phương pháp 2 + cảnh báo chất lượng · **C** = dữ liệu + nhãn + đánh giá + GUI.

## Vai trò và công việc chính

| Người | Luồng | Công việc chính (code) | Vai trò báo cáo |
|---|---|---|---|
| **Phi** | A | T04 Canny + Contour, T05 warp, T10 enhance | Viết phần kỹ thuật của mình (PP1, warp, enhance) gửi Huấn |
| **Huấn** | B | T06 Otsu/Adaptive + Morphology + Hull, T09 cảnh báo chất lượng | **Viết báo cáo chính** (chủ biên): xương sống, phần PP2 + chất lượng, ghép phần của người khác |
| **Việt** | C | T03 dữ liệu, T07 công cụ nhãn, T08 đánh giá, T11 GUI | **Tổng hợp và duyệt báo cáo**: kiểm số liệu với `experiments/`, đối chiếu spec, chốt bản nộp; làm slide từ báo cáo |

**Quyền merge:** chỉ Phi và Việt, được tự merge PR của mình (không cần check chéo). Huấn chỉ tạo commit và PR; PR của Huấn do Phi hoặc Việt xem nhanh rồi merge.

## Bảng task

| ID | Việc | Người | Hạn | Checklist xong | Trạng thái |
|---|---|---|---|---|---|
| T01 | Chốt đề tài trong sheet đăng ký (tên + nội dung) | cả nhóm | 29/11 | Sheet đã cập nhật đúng tên đã chốt | todo |
| T02 | Dựng khung repo, quy trình, nhánh | Phi | 29/11 | Có cấu trúc, docs, nhánh `dev/*` | done |
| T03 | Chụp và resize ảnh (≥ 40 ảnh, 5 điều kiện) | Việt (+ cả nhóm chụp) | 6/12 | Ảnh trong `data/raw/`, đặt tên đúng quy ước | todo |
| T04 | Phương pháp 1: Canny + Contour + approxPolyDP | Phi | 6/12 | `detect_canny.detect` + test + ảnh minh hoạ | todo |
| T05 | Perspective warp | Phi | 6/12 | `warp.warp` + test với góc biết trước | todo |
| T06 | Phương pháp 2: Otsu/Adaptive + Morphology + Hull | Huấn | 13/12 | `detect_threshold.detect` + test + ảnh minh hoạ | todo |
| T07 | Công cụ đánh dấu 4 góc chuẩn (click chuột → JSON) | Việt | 13/12 | Chạy được, đã gán nhãn toàn bộ ảnh | todo |
| T08 | Đánh giá: tỉ lệ đúng, sai số góc, bảng theo điều kiện | Việt | 20/12 | `experiments/run_compare.py` sinh bảng + biểu đồ | todo |
| T09 | Cảnh báo chất lượng ảnh (mờ, quá xa, lệch) | Huấn | 20/12 | `quality.check` + ngưỡng có cơ sở từ dữ liệu | todo |
| T10 | Enhance sau scan: cân bằng histogram/CLAHE, threshold | Phi | 20/12 | `enhance.enhance`, so sánh trước/sau | todo |
| T11 | GUI hai cửa sổ | Việt | 27/12 | Chọn ảnh, chọn phương pháp, xem kết quả | todo |
| T12 | (tuỳ chọn) Phương pháp 3: Hough Line | ai còn thời gian | 27/12 | Chỉ làm nếu T04–T11 xong | todo |
| T13 | **Dừng thêm tính năng** | cả nhóm | 27/12 | Không merge tính năng mới sau mốc này | todo |
| T14a | Mỗi người viết phần kỹ thuật của mình (Phi: PP1, warp, enhance · Việt: dữ liệu, đánh giá, GUI · Huấn: PP2, chất lượng) gửi Huấn | Phi, Việt, Huấn | 29/12 | Mỗi phần có mô tả phương pháp đúng với code, hình/bảng từ `experiments/` | todo |
| T14b | **Viết báo cáo chính**: xương sống, ghép các phần, văn phong thống nhất | Huấn | 3/1 | Bản nháp đủ mục (đặt vấn đề, lý thuyết, phương pháp, dữ liệu, kết quả, thảo luận, kết luận) | todo |
| T14c | **Tổng hợp và duyệt báo cáo**: kiểm số liệu, đối chiếu spec/code, chốt bản nộp | Việt | 6/1 | Mọi số khớp `experiments/results/`; không còn mục `CHƯA CÓ SỐ LIỆU`; bản cuối đã chốt | todo |
| T15 | Slide + demo thử | Việt làm slide từ báo cáo; cả nhóm demo thử | 8/1 | Chạy demo trọn vẹn 1 lần | todo |
| T16 | Tuần đệm: sửa lỗi, luyện hỏi đáp | cả nhóm | 10/1 | Mỗi người giải thích được phần mình | todo |
| T17 | Thiết kế chung: `docs/DESIGN.md`, `pipeline.scan`, `methods.METHODS`, `utils` + test | Phi | 3/12 | Có sơ đồ, giao diện module, test pipeline qua | done |

Thi/nộp: **12/01/2027** (hình thức chính xác: chưa rõ, cần hỏi GV).
