# Xây dựng ứng dụng quét và hiệu chỉnh phối cảnh ảnh giấy tờ với phát hiện biên tài liệu trong điều kiện chụp phức tạp

> Xương sống do Phi dựng 17/12 theo `docs/DESIGN.md` mục 6. Huấn viết chính; mục nào còn `CHƯA CÓ SỐ LIỆU` thì điền sau khi `experiments/results/` có bản dùng được.
> Chỉ dùng số trong `experiments/results/`. Phần kỹ thuật từng người nằm ở `report/sections/`.

## 1. Mở đầu
Bài toán quét giấy tờ bằng điện thoại; thách thức: nền, ánh sáng, nghiêng, che góc; mục tiêu: so sánh các phương pháp tìm 4 góc; phạm vi: không OCR. *(Huấn)*

## 2. Cơ sở lý thuyết
Threshold/Otsu/Adaptive (Ch2); histogram, cân bằng histogram (Ch3); gradient, Canny, contour (Ch4); ngoài slide: approxPolyDP, morphology, convex hull, biến đổi phối cảnh. *(Huấn; Phi có nháp Canny, warp, enhance ở `report/phi-pp1-warp-enhance.md`)*

## 3. Phương pháp đề xuất
Sơ đồ luồng: phát hiện 4 góc → sắp thứ tự → nắn phối cảnh → tăng cường → cảnh báo chất lượng.
- 3.1 PP1 Canny + Contour, 3.2 nắn phối cảnh, 3.3 tăng cường: `report/phi-pp1-warp-enhance.md`.
- 3.4 PP2 Threshold + Morphology + Hull: Adaptive (block 101, C −10), closing 5×5, bao lồi, approxPolyDP tăng dần epsilon đến khi còn 4 đỉnh; có biến thể Otsu để so. *(Huấn: giải thích lại bằng lời của mình)*
- 3.5 Cảnh báo chất lượng: mờ (phương sai Laplacian < 300), quá xa (< 20% diện tích), quá nghiêng (tỉ lệ cạnh đối < 0.75), góc sát mép (< 1%). Ngưỡng đo trên ảnh thật, xem `docs/DECISIONS.md` 17/12.

## 4. Dữ liệu và đánh giá
Cách chụp, 5 điều kiện, gán nhãn bằng `experiments/annotate.py`, chỉ số: tỉ lệ đúng (sai số góc trung bình ≤ 2% đường chéo) và sai số góc. Số ảnh: CHƯA CÓ SỐ LIỆU (hiện 11/40).

## 5. Kết quả
Bảng `experiments/results/summary.csv`, biểu đồ `accuracy_by_condition.png`, ảnh thành công/thất bại, so sánh enhance (`enhance_*.png`). CHƯA CÓ SỐ LIỆU cuối.

## 6. Thảo luận
PP nào mạnh/yếu ở điều kiện nào và vì sao; giới hạn: ít ảnh, ngưỡng tự chọn trên cùng bộ ảnh, nhãn góc do AI gợi ý rồi người rà.

## 7. Ứng dụng và kết luận
GUI Tkinter `app/main.py` (chọn ảnh, chọn phương pháp, xem 4 góc, ảnh quét, cảnh báo). Kết luận, hướng phát triển: CHƯA CÓ SỐ LIỆU.

## Phụ lục
Phân công (README mục 6), hướng dẫn chạy (README mục 1).
