# Việt — luồng C (đề xuất)

**Nhánh:** `dev/viet` (chủ repo)

## Phụ trách
- Quản lý dữ liệu: nhận ảnh Huấn chụp, resize, đặt tên, commit (16/12), công cụ đánh dấu 4 góc chuẩn (16/12; gán nhãn xong 18/12)
- Đánh giá và so sánh → `experiments/run_compare.py`, `src/snapdocs/evaluate.py` (15–21/12)
- GUI hai cửa sổ → `app/` (23/12)
- Viết phần dữ liệu, đánh giá, GUI trong báo cáo (gửi Huấn trước **26/12**)
- **Tổng hợp và duyệt báo cáo (duyệt xong **1/1**):** nhận bản nháp của Huấn, kiểm mọi số với `experiments/results/`, đối chiếu mô tả phương pháp với code và `docs/spec.md`, góp ý, chốt bản nộp
- Làm slide từ báo cáo (2/1); có quyền merge PR (cùng Phi), được tự merge PR của mình; merge PR của Huấn sau khi xem nhanh

**Kế hoạch từng tuần, từng ngày + checklist: [docs/TASKS.md](../TASKS.md)** (mọi thứ xong trước 5/1; tuần cuối chỉ luyện).

## Cần đọc/học
- Tkinter cơ bản (hoặc OpenCV HighGUI nếu muốn nhẹ hơn)
- Cách tính IoU hoặc khoảng cách giữa 4 góc dự đoán và góc chuẩn
- `docs/reference/yeu-cau-giang-vien.md` (mẫu giao diện GV gợi ý)

## Cách làm
1. Chốt quy ước đặt tên và định dạng nhãn (xem `docs/PROCESS.md` mục 6) trước khi nhóm chụp nhiều.
2. Công cụ nhãn: mở ảnh, click 4 góc theo thứ tự, lưu JSON.
3. `run_compare.py` chạy mọi phương pháp trên mọi ảnh, xuất bảng theo điều kiện × phương pháp.
4. GUI: trái danh sách ảnh + nút phương pháp, phải ảnh kết quả; không cần cầu kỳ.

## Phải giải thích được khi thi
Chia điều kiện chụp thế nào và vì sao; "đúng" nghĩa là gì (ngưỡng sai số bao nhiêu px); kết quả tốt/xấu ở điều kiện nào.

## Định nghĩa xong
Xem mục 3 trong `docs/PROCESS.md`.
