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

**2026-12-17 — Phi làm thay các phần trễ: PP2, quality, GUI, xương sống báo cáo** · Huấn (PP2, quality) và Việt (GUI) cần đọc, chạy và tự giải thích được; sửa lại theo ý mình nếu muốn.
· PP2: Adaptive (block 101, C −10) + closing 5×5 + bao lồi + approxPolyDP tăng dần epsilon. Quét lưới trên 11 ảnh: Adaptive tốt nhất 5/11, Otsu 4/11, gộp hai 4/11, nên giữ Adaptive là `threshold`, Otsu là `threshold_otsu`. PP2 đúng ở ảnh nghiêng (nghieng-manh_004, _005) mà PP1 sai; PP1 đúng nen-don-gian_001 và nghieng-manh_003 mà PP2 sai. Cũng chọn và đo trên cùng bộ ảnh nên lạc quan.
· Quality: ngưỡng đo trên 11 ảnh. Độ nét: ảnh nét 668–2971, làm mờ Gaussian σ=2 ≤ 87 → ngưỡng 300 (chưa có ảnh mờ thật, cần Huấn chụp 2–3 ảnh mờ để kiểm). Diện tích nhỏ nhất 26% → 20%. Tỉ lệ cạnh đối: ảnh nghiêng mạnh 0.62–0.66, còn lại ≥ 0.86 → 0.75. nghieng-manh_003 (0.89) không bị cảnh báo nghiêng.
· GUI: Tkinter thuần, ảnh qua PNG base64 (không cần Pillow); danh sách phương pháp lấy từ `methods.LABELS`.

**2026-12-17 — Huấn rà soát PP2, `quality.py`, lưu ảnh mẫu PP2 và bảng nháp độ mờ** · lưu 5 ảnh PP2 đúng (`experiments/results/pp2_ok_*.jpg`) và 3 ảnh PP2 sai tiêu biểu (`experiments/failures/threshold_*.jpg`) · nguyên nhân sai chính: vật sáng chạm mép giấy bị gộp vào bao lồi (dây cáp trắng ở `nen-don-gian_001`), nền nhiều vật sáng/vật cắt ngang trang (`nen-phuc-tap_001`), và góc bị che (`che-goc`). Giữ nguyên tham số PP2 đến khi đủ ≥ 40 ảnh để tránh khớp quá mức trên 11 ảnh.
· `quality.py`: kẹp vùng cắt ROI vào `[0, W] × [0, H]` tránh lỗi khi góc ngoài khung, chuẩn hoá 4 góc qua `order_points` và chặn chia cho 0 khi tứ giác suy biến; thêm `experiments/check_quality_metrics.py` sinh `experiments/results/quality_metrics.csv` (11 ảnh gốc + 11 bản mờ giả lập σ=2; sẽ chạy lại với `--blur-dir` khi có 2–3 ảnh chụp mờ thật).

**2026-12-21 — Làm PP3 Hough** · Phi quyết định làm (`detect_hough.py`, trong `METHODS` là `hough`).
· HoughLines lấy 20 đường mạnh nhất → ghép 2 cặp cạnh → 4 giao điểm → chọn theo độ trùng mép × căn(diện tích). Tham số chọn bằng quét lưới trên 11 ảnh (nên lạc quan): Canny 30/90, Gaussian 9×9, phiếu 0.12 × cạnh ngắn.
· Kết quả: 5/11 (45,5%), khoảng 0,2 s/ảnh (PP1, PP2 khoảng 0,02 s). Đúng 2/3 che-goc và 1/1 nen-phuc-tap (PP1, PP2 đều 0); sai cả 3 nghieng-manh và thieu-sang. Kết quả nhạy với tham số (các bộ khác đạt 2–4/11).

**2026-12-24 — Bộ ảnh đủ 40, đo lần đầu trên ảnh chưa dùng chỉnh tham số** · Huấn chụp 30 ảnh theo điều kiện + 3 ảnh mờ thật (Drive `IP_Image_Test`). Resize 1600 px, đặt tên `<điều-kiện>_<NNN>`, mờ thật ở `data/blur_samples/` (không tính vào so sánh góc). Mỗi điều kiện 7–9 ảnh; thiếu sáng 7 vì `thieu-sang_004` bị loại (2 góc dưới ngoài khung, bản gốc ở `data/original/loai/`).
· Nhãn 29 ảnh mới: công cụ AI (Claude) ước lượng 4 góc, bám mép giấy (gradient + `fitLine` Huber), rồi soát từng góc bằng ảnh phóng to; 3 ảnh AI sửa lại góc (thieu-sang_006 gập chéo, _007 nhầm sang khung gỗ, _008 trong bóng). Góc bị che (che-goc) suy ra từ hai cạnh kéo dài nên kém chắc hơn. **Chưa có thành viên nào rà** (rà bằng `annotate.py --redo`).
· Kết quả 40 ảnh: PP1 14 (35,0%), PP2 Adaptive 16 (40,0%), PP2 Otsu 11 (27,5%), Hough 13 (32,5%). Riêng 29 ảnh chưa dùng chỉnh: 9 / 11 / 7 / 8 ảnh đúng (31% / 38% / 24% / 28%), thấp hơn 45% trên 11 ảnh đầu: xác nhận số cũ lạc quan. Không phương pháp nào thắng mọi điều kiện: Hough duy nhất làm được che góc (5/9), PP2 tốt nhất nghiêng (7/8), PP1 tốt nhất nền đơn giản (6/8), nền phức tạp cả bốn đều yếu (≤ 1/8).
· Kiểm ngưỡng cảnh báo bằng ảnh mờ thật: Laplacian 73,7 / 126,5 / 160,0, đều dưới `BLUR_VAR_MIN = 300`; ảnh nét thấp nhất 509. Ngưỡng 300 giữ nguyên. Tỉ lệ cạnh của 7/8 ảnh nghiêng mạnh trong 0,51–0,66 (< 0,75); nghieng-manh_003 là 0,89 nên không bị cảnh báo nghiêng.
· Tham số các phương pháp giữ nguyên, chưa chỉnh lại trên 40 ảnh (chỉnh trên toàn bộ thì không còn ảnh độc lập để đo).
· Thử hạ `MIN_AREA_RATIO` 0,20 → 0,15 / 0,10 (2 ảnh nen-phuc-tap có giấy < 20%): nhóm nền phức tạp không tăng ảnh nào, PP1 giảm còn 13 / 12 ảnh đúng. Giữ 0,20.

**2026-12-25 — Sửa ảnh quét bị bẹt và nút so sánh** (sửa lỗi, không đổi bước tìm góc nên số liệu so sánh giữ nguyên)
· `warp`: tỉ lệ trang suy từ phép phối cảnh thay cho cạnh đo trên ảnh. Tiêu cự giả định 0,75 × cạnh dài (EXIF đã mất nên không kiểm trực tiếp được). Trên 40 nhãn, lệch so với A4 giảm TB 6,4% → 2,3%, số ảnh lệch ≤ 5%: 20 → 37. Còn lệch: nghieng-manh_003/_004/_005. Không ép cứng khổ A4 để vẫn quét được giấy khổ khác.
· Không tự ước lượng tiêu cự từ từng ảnh: thử thì không ổn định (nhiều ảnh chụp thẳng ra kết quả vô nghĩa).
· GUI: "So sánh các phương pháp" mở cửa sổ hiện 4 góc + ảnh nắn của từng phương pháp, thay cho dòng chữ "tìm thấy" (dễ hiểu nhầm là đúng).
· Hạn chế có sẵn: trang ngang vừa xoay vừa nghiêng nhiều có thể ra ảnh xoay 90°, do `order_points` chọn góc trên-trái theo vị trí trên ảnh.
