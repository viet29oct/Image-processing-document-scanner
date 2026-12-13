# Huấn — luồng B (đề xuất)

**Nhánh:** `dev/huan`

## Phụ trách
- **Chụp toàn bộ bộ ảnh** (≥ 40 ảnh, 5 điều kiện, mỗi điều kiện ≥ 8), gửi Việt trước **15/12**; che thông tin cá nhân
- Phương pháp 2: Otsu/Adaptive threshold + Morphology + Convex Hull → `src/snapdocs/detect_threshold.py` (11/12)
- Cảnh báo chất lượng ảnh (mờ, quá xa, lệch) → `src/snapdocs/quality.py` (19/12)
- **Viết báo cáo chính (bản nháp đầy đủ 30/12, bản cuối 3/1):** dựng xương sống báo cáo, ghép phần kỹ thuật của Phi và Việt (nhận trước 26/12), thống nhất văn phong; tự viết phần PP2 và chất lượng ảnh. Dùng agent `report-writer`, chỉ trích số liệu từ `experiments/results/`
- Giao bản nháp đầy đủ cho Việt ngày **30/12**; Việt duyệt xong 1/1; sửa xong 2/1
- **Chỉ tạo commit và PR; không có quyền merge.** Push nhánh `dev/huan`, mở PR vào `main`, nhờ Phi hoặc Việt xem nhanh rồi merge

**Kế hoạch từng tuần, từng ngày + checklist: [docs/TASKS.md](../TASKS.md)** (mọi thứ xong trước 5/1; tuần cuối chỉ luyện).

## Cần đọc/học
- Slide Ch2: threshold đơn giản, Adaptive, Otsu (slide 16–24)
- Tự học: morphology (`cv2.morphologyEx`, closing/opening), `cv2.convexHull`, `cv2.approxPolyDP`
- Phương sai Laplacian để đo độ mờ (`cv2.Laplacian(...).var()`)

## Cách làm
1. Ảnh xám → làm mờ nhẹ → Otsu hoặc Adaptive → closing để nối viền → contour lớn nhất → convex hull → xấp xỉ về 4 điểm.
2. Dùng chung hàm sắp xếp 4 điểm với phương pháp 1.
3. Ngưỡng cảnh báo chất lượng phải dựa trên số liệu từ bộ ảnh thật, không đoán.

## Phải giải thích được khi thi
Vì sao Otsu/Adaptive hợp với nền/ánh sáng nào; closing làm gì với viền bị đứt; convex hull khác contour thường ở điểm nào; ngưỡng cảnh báo lấy từ đâu.

## Định nghĩa xong
Xem mục 3 trong `docs/PROCESS.md`.
