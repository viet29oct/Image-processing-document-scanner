# Phần của Phi: PP1, nắn phối cảnh, tăng cường ảnh, PP3 Hough

> Bản ngày 21/12, gửi Huấn trước 26/12. Số liệu lấy từ `experiments/results/summary.csv` (11 ảnh);
> **phải cập nhật khi đủ 40 ảnh**. Đường dẫn hình tính từ thư mục `report/sections/`.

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
Kích thước ảnh ra lấy theo cạnh dài hơn trong mỗi cặp cạnh đối diện.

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

Điểm mạnh: góc là giao của hai cạnh kéo dài nên suy ra được góc bị che (che góc 2/3, PP1 và PP2 0/3;
nền phức tạp 1/1). Điểm yếu: chậm hơn khoảng 10 lần (≈ 0,2 s/ảnh), nhạy tham số, sai cả 3 ảnh nghiêng
mạnh và ảnh thiếu sáng. Tổng 5/11 (45,5%), tạm thời, tham số chọn trên cùng bộ ảnh.

## 5. Kết quả (tạm, 11 ảnh)

Đúng khi sai số góc trung bình ≤ 2% đường chéo ảnh.

| Điều kiện | Số ảnh | PP1 Canny | PP3 Hough |
|---|---|---|---|
| Nền đơn giản | 3 | 3 | 2 |
| Nền phức tạp | 1 | 0 | 1 |
| Thiếu sáng | 1 | 1 | 0 |
| Nghiêng mạnh | 3 | 1 | 0 |
| Che góc | 3 | 0 | 2 |
| **Tổng** | **11** | **5 (45,5%)** | **5 (45,5%)** |

Hạn chế chung: tham số được chọn trên chính bộ ảnh này nên con số còn lạc quan; mỗi điều kiện có quá ít ảnh.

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
