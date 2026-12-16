# Nhật ký quyết định

Mỗi quyết định 3–4 dòng, thêm vào cuối. Mẫu: **ngày — quyết định** · lý do · hệ quả.

**2026-11-23 — Chốt đề tài: ứng dụng quét giấy tờ, trọng tâm so sánh phương pháp phát hiện 4 góc** · khác nhóm 12 ở phương pháp/dữ liệu/mục đích; nhóm 10 làm OCR nên bỏ OCR · tên đề tài ghi trong `docs/spec.md`.

**2026-11-23 — Thứ tự 4 góc: trên-trái, trên-phải, dưới-phải, dưới-trái; toạ độ (x, y) float32** · để mọi phương pháp, nhãn và đánh giá dùng chung · cài trong `order_points`.

**2026-11-23 — Thông số khởi điểm và tiêu chí "đúng" (sai số góc ≤ 2% đường chéo)** · giá trị khởi điểm, chưa kiểm chứng trên dữ liệu · xem `docs/CONVENTIONS.md` mục 3; chỉnh sau khi có bộ ảnh và ghi lý do tại đây.

**2026-12-16 — PP1 trên 10 ảnh thật đầu tiên: tìm được 0/10** · mép giấy có trong ảnh Canny nhưng đứt đoạn, contour không khép kín nên diện tích gần 0, bị loại bởi `MIN_AREA_RATIO` · thử nhanh dilate/closing + convex hull vẫn khoanh sai nhiều ảnh, chưa sửa code; chỉnh sau khi có nhãn góc (18/12).

**2026-12-16 — Chỉnh PP1: blur 9×9, Canny 10/40, giãn mép 5 px, bao lồi contour** · dò lưới trên 8 ảnh có nhãn, từ 0/8 lên 4/8 đúng (50%) · chọn và đo trên cùng 8 ảnh nên số này lạc quan, phải đo lại khi đủ 40 ảnh.
· Đúng: nen-don-gian_001, _003, thieu-sang_001, nghieng-manh_003. Sai: che-goc (2), nen-phuc-tap (1), nen-don-gian_002 (bắt vào đường ron sàn).

**2026-12-16 — `order_points` xử lý tài liệu xoay gần 45°** · cách cũ trả 2 góc trùng nhau (gặp thật ở nghieng-manh_003) · khi trùng thì sắp theo góc quanh tâm (logic của `order_corners` trong annotate.py).

**2026-12-16 — Nhãn góc 8 ảnh đầu do AI đặt bằng cách phóng to từng góc** · chưa có người rà lại · rà bằng `python experiments/annotate.py --redo <tên ảnh>`.

**2026-12-16 — Enhance trên ảnh thiếu sáng: Otsu làm đen nửa trang, Adaptive giữ đọc được** · xem `experiments/results/enhance_thieu-sang_001.png`.

**2026-12-16 — Thêm 3 ảnh mới (nghieng-manh_004, _005, che-goc_003): PP1 đúng 0/3** · đây là ảnh không dùng khi chỉnh tham số, cho thấy 4/8 trước đó là lạc quan · tổng hiện tại 4/11 (36,4
**2026-12-16 — Thêm 3 ảnh mới (nghieng-manh_004, _005, che-goc_003): PP1 đúng 0/3** · đây là ảnh không dùng khi chỉnh tham số, cho thấy 4/8 trước đó là lạc quan · tổng hiện tại 4/11 (36,4%); chỉnh lại PP1 khi đủ ảnh.

**2026-12-16 — PP1 chọn tứ giác theo độ trùng mép, không lấy cái lớn nhất** · điểm = (tỉ lệ cạnh nằm trên mép) × căn(tỉ lệ diện tích), loại góc ngoài 45–135° · trên 11 ảnh từ 4 lên 5 đúng (45,5%), chọn và đo trên cùng bộ ảnh.
· Đúng: nen-don-gian_001–003, nghieng-manh_003, thieu-sang_001 (`experiments/results/pp1_ok_*.jpg`). Sai: che-goc (cả 3), nen-phuc-tap_001, nghieng-manh_004–005 (`experiments/failures/`).
· Nguyên nhân thường gặp: mép giấy trùng màu nền hoặc bị vật che nên đứt, không còn đủ 4 đỉnh.
