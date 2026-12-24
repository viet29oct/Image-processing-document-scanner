# Phần của Phi: PP1, nắn phối cảnh, tăng cường ảnh, PP3 Hough

> Bản ngày 24/12, gửi Huấn trước 26/12. Số liệu lấy từ `experiments/results/summary.csv` (40 ảnh, chạy 24/12). Đường dẫn hình tính từ thư mục `report/sections/`.

## 1. Phương pháp 1: Canny + Contour

Ý tưởng: giấy và nền khác độ sáng nên mép giấy là nơi độ sáng đổi đột ngột.

1. Thu nhỏ cạnh dài về 800 px, chuyển xám.
2. Lọc Gaussian 9×9 để bớt vân bàn và chữ.
3. Canny (ngưỡng 10/40): tính gradient, loại điểm không cực đại, rồi dùng hai ngưỡng kèm lần theo
   mép (hysteresis). Điểm trên ngưỡng cao được giữ; điểm giữa hai ngưỡng chỉ giữ khi nối với điểm mạnh.
4. Giãn mép (dilate, ellipse 5×5) để nối các đoạn mép bị đứt.
5. Tìm contour, lấy bao lồi để mép còn hở vẫn thành một vùng kín.
6. `approxPolyDP` với epsilon = 2% chu vi, giữ đường bao còn đúng 4 đỉnh, chiếm ≥ 20% ảnh,
   các góc trong khoảng 45–135°.
7. Chọn tứ giác có điểm cao nhất: tỉ lệ cạnh nằm trên mép × căn(tỉ lệ diện tích).
8. Sắp 4 đỉnh theo thứ tự trên-trái, trên-phải, dưới-phải, dưới-trái.

## 2. Nắn phối cảnh

Ảnh chụp chéo biến hình chữ nhật thành tứ giác. Phép biến đổi phối cảnh là ma trận 3×3 (8 ẩn),
giải từ 4 cặp điểm tương ứng (`getPerspectiveTransform`), sau đó `warpPerspective`.
Nếu lấy kích thước ảnh ra theo cạnh đo trên ảnh thì trang chụp nghiêng bị bẹt, vì cạnh ở xa bị co ngắn.
Do đó tỉ lệ rộng/cao được suy từ ma trận phối cảnh: đưa gốc về giữa ảnh, chia cho tiêu cự (giả định
0,75 × cạnh dài ảnh), rồi lấy tỉ số độ dài hai cột đầu của ma trận. Trên 40 ảnh, độ lệch trung bình so với
khổ A4 giảm từ 6,4% xuống 2,3%; 37/40 ảnh lệch không quá 5% (trước là 20/40).

## 3. Tăng cường ảnh sau scan

| Chế độ | Cách làm | Nhận xét trên ảnh thật |
|---|---|---|
| equalize | Cân bằng histogram toàn ảnh | Tăng tương phản, nhưng làm đậm cả bóng và nếp gấp |
| CLAHE | Cân bằng theo từng ô, có giới hạn | Đều hơn, giữ được mức xám |
| Otsu | Một ngưỡng chung, chọn để phương sai giữa hai lớp lớn nhất | Ảnh thiếu sáng bị đen nửa trang |
| Adaptive | Ngưỡng riêng theo vùng 35×35 | Đọc được kể cả khi sáng không đều |

Hình minh hoạ ở mục 6.

## 4. Phương pháp 3: Hough Line

1. Thu nhỏ, chuyển xám, Gaussian 9×9, Canny (30/90).
2. `HoughLines`: mỗi điểm biên bỏ phiếu cho các đường (ρ, θ) đi qua nó; đường nhiều phiếu là đường thẳng
   thật. Giữ 20 đường mạnh nhất, bỏ đường gần trùng.
3. Ghép hai cặp đường gần song song, hai cặp cắt nhau ≥ 45°; tính 4 giao điểm.
4. Loại tứ giác lõm, méo, quá nhỏ; chọn tứ giác có cạnh trùng mép nhiều nhất (nhân căn diện tích).

Điểm mạnh: góc là giao của hai cạnh kéo dài nên suy ra được góc bị che (che góc 5/9, PP1 và PP2 0/9).
Điểm yếu: chậm hơn khoảng 6 lần (≈ 120 ms/ảnh so với 20 ms), nhạy tham số, sai cả 8 ảnh nghiêng mạnh.

## 5. Kết quả (40 ảnh)

Đúng khi sai số góc trung bình ≤ 2% đường chéo ảnh. Số ảnh đúng trên số ảnh của điều kiện:

| Điều kiện | Số ảnh | PP1 Canny | PP2 Adaptive | PP2 Otsu | PP3 Hough |
|---|---|---|---|---|---|
| Nền đơn giản | 8 | **6** | 5 | 3 | 2 |
| Nền phức tạp | 8 | 1 | 0 | 0 | 1 |
| Thiếu sáng | 7 | 3 | 4 | 1 | **5** |
| Nghiêng mạnh | 8 | 4 | **7** | **7** | 0 |
| Che góc | 9 | 0 | 0 | 0 | **5** |
| **Tổng** | **40** | 14 (35,0%) | **16 (40,0%)** | 11 (27,5%) | 13 (32,5%) |

**Đo trên ảnh chưa dùng khi chỉnh tham số.** Tham số của cả bốn phương pháp được chọn trên 11 ảnh đầu.
29 ảnh còn lại (chụp sau) là phép thử độc lập:

| | 11 ảnh đã dùng chỉnh | 29 ảnh chưa dùng |
|---|---|---|
| PP1 Canny | 5 (45%) | 9 (31%) |
| PP2 Adaptive | 5 (45%) | 11 (38%) |
| PP2 Otsu | 4 (36%) | 7 (24%) |
| PP3 Hough | 5 (45%) | 8 (28%) |

Cả bốn đều giảm khi sang ảnh mới: con số trên bộ dùng để chỉnh tham số là lạc quan.

Nhận xét theo điều kiện:
- **Che góc**: chỉ Hough làm được, vì dựng góc từ giao của hai cạnh kéo dài. Ba phương pháp còn lại
  cần thấy cả 4 đỉnh nên 0/9.
- **Nghiêng mạnh**: PP2 gần như tốt hoàn toàn (7/8) vì vùng giấy sáng vẫn liền một khối; Hough 0/8.
- **Nền đơn giản**: Hough chỉ 2/8 vì hay bắt mép ghế thay cho mép giấy.
- **Nền phức tạp** (giấy đặt trên tờ lịch nhiều màu): cả bốn đều yếu, tốt nhất 1/8.
- Không phương pháp nào thắng ở mọi điều kiện, nên đề xuất chọn theo hoàn cảnh hoặc kết hợp.

Hạn chế: mỗi điều kiện chỉ 7 đến 9 ảnh; nhãn 4 góc của 29 ảnh mới do công cụ AI tạo và soát, chưa có thành viên nào rà;
ở ảnh che góc, góc bị che được suy ra từ hai cạnh kéo dài nên nhãn kém chắc hơn ảnh bình thường.

**PP1 đúng và sai**

![PP1 đúng](../../experiments/results/pp1_ok_nen-don-gian_002.jpg)
![PP1 bắt nhầm khi che góc](../../experiments/failures/canny_che-goc_002.jpg)

**Hough suy ra được góc bị che**

![Hough, che góc](../../experiments/results/hough_ok_che-goc_001.jpg)
![Hough sai khi nghiêng mạnh](../../experiments/failures/hough_nghieng-manh_005.jpg)

(Ảnh trong `failures/`: xanh là góc chuẩn, đỏ là góc máy tìm.)

## 6. So sánh tăng cường ảnh

Thứ tự: ảnh nắn phẳng, equalize, CLAHE, Otsu, Adaptive.

![Thiếu sáng](../../experiments/results/enhance_thieu-sang_001.png)
