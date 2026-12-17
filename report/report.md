# Xây dựng ứng dụng quét và hiệu chỉnh phối cảnh ảnh giấy tờ với phát hiện biên tài liệu trong điều kiện chụp phức tạp

**Môn học:** Nhập môn xử lý ảnh — Lớp D18CNPM1 — Nhóm 15  
**Thành viên:** Huấn (báo cáo chính, PP2, cảnh báo chất lượng, dữ liệu ảnh), Phi (PP1, nắn phối cảnh, tăng cường ảnh), Việt (đánh giá thực nghiệm, công cụ gán nhãn, giao diện GUI, tổng hợp và duyệt báo cáo)

> **Trạng thái bản thảo (v0 — 17/12/2026):** Đã hoàn thiện khung nội dung toàn bộ 7 chương, phần lý thuyết, PP1 (tích hợp từ `report/phi-pp1-warp-enhance.md`), PP2, cảnh báo chất lượng và số liệu thực nghiệm tạm trên 11/40 ảnh từ `experiments/results/summary.csv`. Các mục có ghi `CHƯA CÓ SỐ LIỆU` sẽ được cập nhật sau khi hoàn tất bộ dữ liệu ≥ 40 ảnh và chạy lại `experiments/run_compare.py` chốt số liệu (mốc 21/12/2026), cùng phần chi tiết dữ liệu/đánh giá/GUI từ Việt (`report/sections/viet.md`, mốc 26/12/2026).

---

## 1. Mở đầu

### 1.1. Đặt vấn đề
Trong học tập và công việc hằng ngày, nhu cầu số hoá tài liệu giấy (phiếu bài tập, giáo trình, biên lai, giấy mẫu) bằng camera điện thoại ngày càng phổ biến. Khác với máy scan phẳng truyền thống có nguồn sáng ổn định và tài liệu đặt vuông góc cố định, ảnh chụp bằng điện thoại thường gặp nhiều thách thức thực tế:

- **Biến dạng phối cảnh (nghiêng mạnh):** Camera không vuông góc với mặt phẳng giấy khiến trang tài liệu hình chữ nhật bị méo thành tứ giác bất kỳ.
- **Nền chụp phức tạp:** Giấy đặt trên mặt bàn có vân gỗ, đường ron gạch hoặc nền có độ sáng tương đồng với màu giấy làm biên tài liệu bị đứt hoặc lẫn vào chi tiết nền.
- **Điều kiện ánh sáng kém hoặc không đều:** Bóng tay, bóng điện thoại hoặc nguồn sáng lệch một bên gây chênh lệch độ sáng lớn trên cùng một trang giấy.
- **Che khuất góc:** Ngón tay hoặc vật dụng đè lên một phần mép/góc giấy làm mất đỉnh tứ giác của tài liệu.
- **Chất lượng ảnh đầu vào không đảm bảo:** Ảnh rung mờ, chụp quá xa khiến chữ nhỏ, hoặc một phần góc tài liệu bị cắt sát mép khung hình.

### 1.2. Mục tiêu đề tài
Đề tài xây dựng ứng dụng quét và hiệu chỉnh phối cảnh ảnh giấy tờ (**SnapDocs**) sử dụng các kỹ thuật xử lý ảnh cổ điển trên OpenCV, với các mục tiêu cụ thể:

1. Cài đặt và **so sánh định lượng** hai hướng tiếp cận phát hiện 4 góc tài liệu trên cùng quy trình đầu vào và bộ tiêu chí đánh giá:
   - **Phương pháp 1 (PP1):** Phát hiện biên `Canny` kết hợp `Contour` và xấp xỉ đa giác `approxPolyDP`.
   - **Phương pháp 2 (PP2):** Phân ngưỡng `Adaptive` / `Otsu` kết hợp hình thái học (`Morphology`) và bao lồi (`Convex Hull`).
   - *(Mở rộng, tuỳ chọn)*: **Phương pháp 3 (PP3)** dùng `Hough Line` tìm giao điểm 4 cạnh (quyết định làm hay bỏ sau mốc 20/12).
2. Thực hiện nắn phẳng tài liệu bằng biến đổi phối cảnh (*perspective transform*) và so sánh các chế độ tăng cường ảnh sau quét (`equalize`, `CLAHE`, `Otsu`, `Adaptive`).
3. Xây dựng mô-đun cảnh báo chất lượng ảnh chụp (mờ, tài liệu quá nhỏ, chụp quá nghiêng, góc sát mép khung hình) với ngưỡng đo từ dữ liệu ảnh thật.
4. Xây dựng bộ ảnh tự chụp chia theo 5 điều kiện thử thách có gắn nhãn 4 góc chuẩn để đánh giá tỉ lệ tìm đúng, sai số góc (px) và thời gian xử lý.
5. Đóng gói chuỗi xử lý thành ứng dụng giao diện hai cửa sổ trực quan (GUI Tkinter) hỗ trợ quét, xem cảnh báo và so sánh các phương pháp.

### 1.3. Phạm vi và giới hạn đề tài
- **Trong phạm vi:** Xử lý ảnh cổ điển với Python, OpenCV, NumPy, Matplotlib và Tkinter; xử lý ảnh tĩnh chụp bằng điện thoại trên giấy mẫu/tài liệu không chứa thông tin cá nhân nhạy cảm.
- **Ngoài phạm vi (không thực hiện):** Không tích hợp nhận dạng ký tự quang học (OCR — tránh trùng hướng với nhóm khác), không sử dụng mạng học sâu (Deep Learning), không xây dựng ứng dụng di động gốc và không trích xuất/nhận dạng nội dung văn bản.

---

## 2. Cơ sở lý thuyết

Phần này hệ thống hoá các kỹ thuật xử lý ảnh được sử dụng trong đề tài, phân biệt rõ nội dung thuộc chương trình môn học (slide Chương 2–4) và các kỹ thuật mở rộng tự học ngoài slide.

### 2.1. Kiến thức trong chương trình môn học (Slide Chương 2–4)

#### a) Chuyển ảnh xám, lọc không gian và phân ngưỡng (Chương 2)
- **Ảnh mức xám (Grayscale):** Giảm ảnh màu BGR 3 kênh về 1 kênh cường độ sáng `0..255`, giúp giảm chi phí tính toán và tập trung vào sự tương phản giữa giấy và nền.
- **Lọc làm trơn Gaussian (Gaussian Blur):** Tích chập ảnh với nhân Gaussian kích thước $k \times k$ nhằm giảm nhiễu cao tần (vân mặt bàn, nhiễu cảm biến, nét chữ mảnh bên trong trang giấy) trước khi dò biên hoặc phân ngưỡng.
- **Phân ngưỡng toàn cục Otsu (Otsu Thresholding):** Tự động chọn một ngưỡng $T$ duy nhất trên toàn ảnh sao cho phương sai giữa hai lớp điểm ảnh (nền và đối tượng) đạt cực đại (tương đương tối thiểu hoá phương sai trong từng lớp). Otsu hiệu quả khi phân bố độ sáng có hai đỉnh rõ rệt và ánh sáng tương đối đều, nhưng dễ suy giảm khi ảnh có bóng đổ hoặc sáng lệch.
- **Phân ngưỡng thích nghi (Adaptive Thresholding):** Tính ngưỡng riêng $T(x, y)$ cho từng điểm ảnh dựa trên trung bình có trọng số Gaussian trong vùng lân cận kích thước `blockSize × blockSize` trừ đi hằng số bù $C$:
  $$T(x, y) = \mu_G(x, y) - C$$
  Cách này thích nghi tốt hơn với điều kiện ánh sáng không đồng đều trên trang giấy.

#### b) Histogram và cân bằng histogram (Chương 3)
- **Histogram ảnh:** Biểu diễn phân bố tần suất của các mức xám trong ảnh, phản ánh độ sáng và độ tương phản tổng thể.
- **Cân bằng histogram toàn cục (`equalizeHist`):** Biến đổi hàm phân bố tích luỹ (CDF) để trải đều các mức xám trên toàn dải `[0, 255]`, làm tăng tương phản chung nhưng có thể đồng thời khuếch đại bóng đổ, nếp gấp giấy hoặc nhiễu nền.

#### c) Gradient, phát hiện biên Canny và Contour (Chương 4)
- **Gradient ảnh:** Đo tốc độ biến thiên cường độ sáng theo hai hướng $G_x, G_y$; mép tài liệu tương ứng với các điểm có biên độ gradient lớn.
- **Phát hiện biên Canny:** Gồm các bước chính: làm trơn giảm nhiễu → tính độ lớn và hướng gradient → loại bỏ điểm không cực đại cục bộ (*Non-Maximum Suppression*) để thu biên mảnh → lọc theo hai ngưỡng (`low`, `high`) kèm lần theo biên trễ (*Hysteresis Thresholding*): giữ điểm mạnh trên ngưỡng cao và chỉ giữ điểm trung gian nếu nối liền với điểm mạnh.
- **Đường bao (Contour):** Tập hợp các điểm liên tiếp tạo thành biên khép kín của một vùng cùng cường độ trên ảnh nhị phân hoặc ảnh biên (`cv2.findContours`), cho phép đo diện tích, chu vi và phân tích hình dạng đối tượng.

### 2.2. Kỹ thuật tự học ngoài slide môn học
Để giải quyết trọn vẹn bài toán quét giấy tờ trong điều kiện chụp thực tế, nhóm tự tìm hiểu và áp dụng bổ sung các kỹ thuật sau:

1. **CLAHE (Contrast Limited Adaptive Histogram Equalization):** Cân bằng histogram cục bộ trên từng lưới ô nhỏ (ví dụ $8 \times 8$) kết hợp ngưỡng cắt `clipLimit` để giới hạn độ khuếch đại nhiễu, khắc phục nhược điểm của cân bằng histogram toàn cục.
2. **Phép toán hình thái học (Morphology — Dilation & Closing):**
   - *Giãn nở (Dilation)* mở rộng các điểm ảnh trắng theo phần tử cấu trúc (kernel), dùng để nối các đoạn biên Canny bị đứt ngắn.
   - *Phép đóng (Closing = Dilation → Erosion)* lấp đầy các lỗ hổng tối nhỏ (như chữ viết trên trang giấy trắng) và hàn gắn các khe đứt trên vùng mặt nạ nhị phân mà ít làm phình kích thước tổng thể của đối tượng.
3. **Bao lồi (Convex Hull):** Đa giác lồi nhỏ nhất bao trọn một tập điểm/contour (`cv2.convexHull`). Với tài liệu hình chữ nhật bị vết lõm do chữ sát mép, ánh sáng hoặc biên hở, bao lồi giúp phục hồi đường bao kín dạng đa giác lồi ổn định hơn contour gốc.
4. **Xấp xỉ đa giác (`approxPolyDP` — thuật toán Douglas–Peucker):** Giảm số đỉnh của đường cong/đa giác với sai số cho phép `epsilon` tỉ lệ với chu vi, giúp rút gọn đường bao tài liệu về đúng 4 đỉnh tứ giác.
5. **Biến đổi phối cảnh (Perspective Transform / Homography):** Phép chiếu xạ ảnh ánh xạ 4 cặp điểm tương ứng giữa tứ giác tài liệu trên ảnh chụp và hình chữ nhật phẳng đầu ra thông qua ma trận $3 \times 3$ (8 bậc tự do, `cv2.getPerspectiveTransform`), sau đó nội suy lại ảnh phẳng bằng `cv2.warpPerspective`.
6. **Phương sai Laplacian đo độ nét (Variance of Laplacian):** Áp dụng toán tử đạo hàm bậc hai Laplacian lên ảnh xám rồi lấy phương sai. Ảnh sắc nét chứa nhiều chuyển mức sáng đột ngột (nét chữ, mép giấy) nên phương sai lớn; ảnh bị rung hoặc mất nét có phương sai nhỏ.
7. *(Tuỳ chọn, chưa chốt triển khai)* **Biến đổi Hough (Probabilistic Hough Transform):** Dò các đoạn thẳng mạnh từ ảnh biên để gom thành 4 cạnh và tính giao điểm khi góc bị che khuất.

---

## 3. Phương pháp đề xuất

### 3.1. Kiến trúc và luồng xử lý tổng thể
Toàn bộ hệ thống sử dụng một điểm vào thống nhất `pipeline.scan(image, method, enhance_mode, check_quality)` trả về đối tượng `ScanResult`. Cả ứng dụng giao diện (`app/main.py`) lẫn kịch bản đánh giá (`experiments/run_compare.py`) đều gọi qua hàm này để đảm bảo kết quả nhất quán.

```mermaid
flowchart LR
    A[Ảnh chụp BGR] --> D["Phát hiện 4 góc (METHODS)<br/>PP1: canny | PP2: threshold / threshold_otsu"]
    D -->|4 góc / None| O[order_points<br/>TL, TR, BR, BL]
    O --> W[warp.warp<br/>Biến đổi phối cảnh]
    W --> E[enhance.enhance<br/>equalize / clahe / otsu / adaptive]
    A --> Q{{quality.check<br/>Cảnh báo chất lượng}}
    O --> Q
    E --> R[ScanResult]
    Q --> R
    R --> G[GUI Tkinter<br/>app/main.py]
    R --> X[Đánh giá<br/>experiments/run_compare.py]
```

**Quy ước chung cho mọi phương pháp phát hiện 4 góc:**
- Thu nhỏ ảnh sao cho cạnh dài bằng `WORK_LONG_SIDE = 800` px trước khi xử lý để đồng nhất tham số và tốc độ; sau khi tìm được tứ giác thì nhân trả toạ độ về kích thước ảnh gốc.
- Chuẩn hoá thứ tự 4 đỉnh bằng `order_points`: **trên-trái (TL) → trên-phải (TR) → dưới-phải (BR) → dưới-trái (BL)**, kiểu `float32`. Khi tài liệu xoay gần $45^\circ$ (cách lấy tổng/hiệu $x+y$, $y-x$ bị trùng đỉnh), hàm tự động chuyển sang sắp xếp theo góc quanh tâm theo chiều kim đồng hồ để không làm mất đỉnh.
- Nếu không tìm thấy tứ giác hợp lệ, hàm trả về `None` (tính là thất bại khi đánh giá và sinh cảnh báo trên giao diện).

### 3.2. Phương pháp 1 (PP1): Canny + Contour + approxPolyDP
*(Tổng hợp theo code `src/snapdocs/detect_canny.py` và bản nháp `report/phi-pp1-warp-enhance.md` của Phi)*

**Ý tưởng:** Giấy và nền có sự chênh lệch độ sáng tại ranh giới, nên mép tài liệu xuất hiện rõ dưới dạng các cạnh mạnh.

**Các bước xử lý:**
1. Thu nhỏ ảnh về cạnh dài `800` px và chuyển sang ảnh xám.
2. Làm trơn bằng bộ lọc Gaussian $9 \times 9$ (`CANNY_BLUR_KSIZE = (9, 9)`) để giảm vân mặt bàn và chi tiết chữ bên trong trang giấy.
3. Phát hiện biên bằng Canny với ngưỡng thấp/cao `10 / 40` (`CANNY_LOW = 10`, `CANNY_HIGH = 40`).
4. Giãn biên (`cv2.dilate`) bằng phần tử cấu trúc hình elip $5 \times 5$ (`CANNY_DILATE_KSIZE = 5`) để nối các đoạn biên giấy bị đứt.
5. Tìm danh sách contour (`cv2.RETR_LIST`), lấy bao lồi (`cv2.convexHull`) cho từng contour và loại các vùng có diện tích nhỏ hơn `20%` diện tích ảnh (`MIN_AREA_RATIO = 0.20`).
6. Xấp xỉ bao lồi bằng `approxPolyDP` với `epsilon = 0.02 × chu vi`, chỉ giữ các đa giác lồi có đúng 4 đỉnh và mọi góc trong nằm trong khoảng $[45^\circ, 135^\circ]$ (`QUAD_MIN_ANGLE`, `QUAD_MAX_ANGLE`) để loại tứ giác quá méo/dẹt.
7. Chấm điểm từng tứ giác ứng viên thay vì chỉ chọn diện tích lớn nhất (tránh bắt nhầm đường ron sàn hoặc mép bàn):
   $$\text{score}_{\text{PP1}} = \text{edge\_support}(Q, E) \times \sqrt{\frac{\text{Area}(Q)}{\text{Area}_{\text{ảnh}}}}$$
   trong đó `edge_support` là tỉ lệ điểm lấy mẫu (100 điểm mỗi cạnh) nằm trực tiếp trên ảnh biên đã giãn.
8. Chọn tứ giác điểm cao nhất, quy đổi về toạ độ ảnh gốc và chuẩn hoá thứ tự 4 góc.

### 3.3. Phương pháp 2 (PP2): Threshold + Morphology + Convex Hull
*(Theo code `src/snapdocs/detect_threshold.py` — phần phụ trách của Huấn)*

**Ý tưởng:** Thay vì dựa vào các đường biên mỏng dễ bị đứt khi mép giấy mờ hoặc lẫn nền, PP2 tách trực tiếp **vùng bề mặt trang giấy** (thường sáng hơn nền) thành một khối nhị phân liền mạch, sau đó dùng phép đóng hình thái học và bao lồi để khôi phục hình dạng tứ giác của tờ giấy.

**Các bước xử lý:**
1. Thu nhỏ ảnh về cạnh dài `800` px và chuyển ảnh xám.
2. Làm trơn nhẹ bằng lọc Gaussian $5 \times 5$ (`THRESH_BLUR_KSIZE = (5, 5)`) để giảm nhiễu hạt mà không làm nhòe ranh giới vùng sáng–tối.
3. **Nhị phân hoá tạo mặt nạ vùng giấy sáng (giá trị 255):**
   - Biến thể chính `threshold` (**Adaptive Gaussian**): dùng `blockSize = 101` và hằng số `C = -10` (`THRESH_ADAPTIVE_BLOCK = 101`, `THRESH_ADAPTIVE_C = -10`). Kích thước khối lớn giúp ước lượng độ sáng nền cục bộ đủ rộng để tờ giấy giữ thành một mảng trắng liền mạch thay vì chỉ nổi nét chữ; giá trị $C$ âm giúp giữ ổn định phần giấy sáng hơn nền xung quanh ngay cả khi ánh sáng lệch giữa hai bên ảnh.
   - Biến thể đối chứng `threshold_otsu` (**Otsu**): dùng một ngưỡng toàn cục tối ưu cho toàn ảnh (`THRESH_BINARY + THRESH_OTSU`), cài đặt sẵn để so sánh trực tiếp với Adaptive trên cùng bộ ảnh.
4. **Phép đóng hình thái học (`MORPH_CLOSE`):** Dùng phần tử cấu trúc elip $5 \times 5$ (`THRESH_CLOSE_KSIZE = 5`) để lấp các khoảng tối do chữ viết, vết bóng mảnh hoặc khe hở nhỏ trên vùng giấy và nối liền các phần mép bị chia cắt.
5. **Tìm contour ngoài và lấy bao lồi:** Dùng `cv2.findContours(..., RETR_EXTERNAL)` để lấy đường bao ngoài cùng của các vùng sáng, tính `cv2.convexHull(contour)` nhằm bù các phần lõm trên biên (ví dụ khi chữ hoặc bóng đổ ăn sát mép). Loại bỏ các vùng có diện tích bao lồi nhỏ hơn `20%` diện tích ảnh (`MIN_AREA_RATIO = 0.20`).
6. **Xấp xỉ về đúng 4 đỉnh (`_to_quad`):** Tăng dần hệ số `epsilon` từ `0.01` đến `0.08` (bước `0.01`) nhân với chu vi bao lồi trong `approxPolyDP`. Ngay khi đa giác rút gọn còn đúng 4 đỉnh thì nhận làm ứng viên; nếu tụt xuống ít hơn 4 đỉnh thì loại. Cách tăng dần `epsilon` giúp linh hoạt hơn mức cố định `0.02` khi bao lồi có nhiều cạnh nhỏ dọc theo mép cong nhẹ.
7. **Chấm điểm chọn vùng tài liệu:** Chọn tứ giác có điểm cao nhất theo độ đặc (solidity) kết hợp tỉ lệ diện tích:
   $$\text{score}_{\text{PP2}} = \frac{\text{Area}(\text{contour})}{\text{Area}(\text{hull})} \times \sqrt{\frac{\text{Area}(\text{hull})}{\text{Area}_{\text{ảnh}}}}$$
   Công thức này ưu tiên vùng giấy lớn nhưng đồng thời phải **đặc** (hình dạng sát với tứ giác lồi), hạn chế chọn nhầm các cụm sáng rải rác ở nền có bao lồi rộng nhưng rỗng bên trong.
8. Quy đổi 4 đỉnh tốt nhất về toạ độ ảnh gốc và sắp xếp theo chuẩn `order_points`.

### 3.4. Hiệu chỉnh phối cảnh (Perspective Warp)
*(Theo code `src/snapdocs/warp.py`)*

Từ 4 góc đã sắp thứ tự `(TL, TR, BR, BL)`, kích thước trang đầu ra được tính theo cạnh lớn hơn của mỗi cặp cạnh đối diện để tránh nén mất chi tiết:
$$W_{\text{out}} = \text{round}\big(\max(\|\text{TR} - \text{TL}\|,\ \|\text{BR} - \text{BL}\|)\big), \quad H_{\text{out}} = \text{round}\big(\max(\|\text{BL} - \text{TL}\|,\ \|\text{BR} - \text{TR}\|)\big)$$
Kiểm tra điều kiện không suy biến ($W_{\text{out}} \ge 2$, $H_{\text{out}} \ge 2$, diện tích tứ giác $\ge 1$), sau đó ánh xạ 4 góc sang 4 đỉnh của hình chữ nhật đích `[(0,0), (W-1,0), (W-1,H-1), (0,H-1)]` bằng `cv2.getPerspectiveTransform` và `cv2.warpPerspective`.

### 3.5. Tăng cường ảnh sau quét (Enhance)
*(Theo code `src/snapdocs/enhance.py` và bản nháp `report/phi-pp1-warp-enhance.md`)*

Sau khi nắn phẳng, ảnh được chuyển xám và cho phép chọn một trong 4 chế độ tăng cường:

| Chế độ | Kỹ thuật OpenCV & tham số | Đặc điểm quan sát trên ảnh thật |
|---|---|---|
| `equalize` | `cv2.equalizeHist` | Tăng tương phản toàn cục nhưng làm đậm cả vùng bóng đổ và nếp gấp giấy |
| `clahe` | `cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))` | Cân bằng đều hơn, giữ được mức xám tự nhiên của văn bản |
| `otsu` | `cv2.threshold(..., THRESH_BINARY + THRESH_OTSU)` | Tạo ảnh đen–trắng sắc nét khi sáng đều, nhưng ảnh thiếu sáng bị đen nửa trang |
| `adaptive` | `cv2.adaptiveThreshold(..., GAUSSIAN_C, block=35, C=10)` | Giữ chữ đọc rõ ngay cả khi ánh sáng không đều trên mặt giấy |

### 3.6. Mô-đun cảnh báo chất lượng ảnh (`src/snapdocs/quality.py`)
*(Phần phụ trách của Huấn)*

Để hỗ trợ người dùng phát hiện sớm ảnh chụp kém trước khi lưu hoặc xử lý lại, hàm `quality.check(image, corners)` kiểm tra 5 điều kiện độc lập và trả về danh sách cảnh báo ngắn hiển thị trực tiếp trên GUI:

| Tiêu chí | Công thức / cách đo | Ngưỡng (`config.py`) | Cơ sở chọn ngưỡng trên 11 ảnh thật |
|---|---|---|---|
| **Ảnh mờ** | Thu cạnh dài về `800` px, cắt vùng tài liệu (nếu có 4 góc), tính phương sai Laplacian `cv2.Laplacian(gray, CV_64F).var()` | `BLUR_VAR_MIN = 300` | Trên 11 ảnh thật rõ nét: `667,7 – 2971,1`; khi làm mờ giả lập Gaussian $\sigma = 2$: `28,2 – 86,8`. *(Cần kiểm chứng lại bằng 2–3 ảnh chụp mờ thật)* |
| **Không tìm thấy 4 góc** | `corners is None` | — | Báo người dùng đổi phương pháp hoặc chụp lại trên nền tương phản hơn |
| **Tài liệu quá xa / quá nhỏ** | $\text{Area}(\text{quad}) / (H \times W)$ | `DOC_AREA_MIN = 0.20` | Diện tích nhỏ nhất trong 11 ảnh thật là `25,7%` (`nghieng-manh_003.jpg`) |
| **Chụp quá nghiêng** | $\min\!\left(\frac{\min(e_0, e_2)}{\max(e_0, e_2)},\ \frac{\min(e_1, e_3)}{\max(e_1, e_3)}\right)$ với $e_0..e_3$ là độ dài 4 cạnh theo thứ tự | `SKEW_RATIO_MIN = 0.75` | Hai ảnh nghiêng rõ (`nghieng-manh_004`, `_005`) đạt `0,62 – 0,66`; các ảnh còn lại $\ge 0,86$ |
| **Góc sát mép / ngoài khung** | Bất kỳ đỉnh nào cách biên ảnh $< 1\%$ chiều rộng hoặc chiều cao | `EDGE_MARGIN = 0.01` | Phát hiện nguy cơ cắt mất một phần nội dung tài liệu |

*Lưu ý cài đặt:* Vùng cắt tính độ nét được kẹp toạ độ vào trong khung ảnh `[0, W] × [0, H]` và 4 góc được chuẩn hoá qua `order_points` kèm kiểm tra cạnh khác 0 để tránh lỗi biên khi đầu vào suy biến hoặc có đỉnh nằm ngoài khung.

---

## 4. Dữ liệu và phương pháp đánh giá

*(Phần chi tiết quy trình thu thập, công cụ gán nhãn và thống kê đầy đủ sẽ bổ sung thêm từ `report/sections/viet.md` và cập nhật khi đủ ≥ 40 ảnh)*

### 4.1. Bộ dữ liệu ảnh tự chụp
Ảnh được chụp bằng điện thoại trên giấy mẫu/tài liệu không chứa thông tin cá nhân, resize cạnh dài $\le 1600$ px lưu tại `data/raw/` theo quy ước `<dieu-kien>_<NNN>.jpg`. Bộ dữ liệu được chia thành 5 nhóm điều kiện:

| Điều kiện (`condition`) | Mô tả thách thức | Mục tiêu | Hiện có (17/12) | Còn thiếu |
|---|---|---:|---:|---:|
| `nen-don-gian` | Nền tương phản tốt, tương đối đồng nhất | $\ge 8$ | 3 | $\ge 5$ |
| `nen-phuc-tap` | Nền nhiều hoa văn, vân bàn, vật thể xung quanh | $\ge 8$ | 1 | $\ge 7$ |
| `thieu-sang` | Ánh sáng yếu, bóng đổ hoặc sáng lệch một bên | $\ge 8$ | 1 | $\ge 7$ |
| `nghieng-manh` | Góc chụp nghiêng lớn, biến dạng phối cảnh mạnh | $\ge 8$ | 3 | $\ge 5$ |
| `che-goc` | Một phần góc/mép giấy bị che khuất | $\ge 8$ | 3 | $\ge 5$ |
| **Tổng cộng** | **5 điều kiện** | **40–60** | **11** | **$\ge 29$** |

> Số liệu tổng kết bộ ảnh chính thức: **CHƯA CÓ SỐ LIỆU** (hiện mới có 11/40 ảnh và chưa có 2–3 ảnh chụp mờ thật cho mô-đun `quality`).

### 4.2. Gán nhãn 4 góc chuẩn
Mỗi ảnh trong `data/raw/` có một file nhãn tương ứng `data/annotations/<ten-anh>.json` lưu toạ độ 4 góc theo thứ tự `TL, TR, BR, BL` trên ảnh đã resize. Nhóm xây dựng công cụ `experiments/annotate.py` cho phép hiển thị gợi ý sẵn 4 góc từ `pipeline.scan`, kéo chỉnh từng đỉnh, hoàn tác (`z`), lưu (`Enter`/`s`), và hỗ trợ chia đều công việc giữa 3 thành viên (`--part k/3`) cũng như rà sửa lại (`--redo`).

### 4.3. Tiêu chí đánh giá (`experiments/run_compare.py`, `src/snapdocs/evaluate.py`)
Với mỗi cặp `(phương pháp × ảnh có nhãn)`:
- **Sai số góc trung bình (`error_px`):** Tính bằng `match_error(pred, gt)` — khoảng cách Euclid trung bình giữa 4 cặp góc dự đoán và góc chuẩn theo phép ghép tối ưu (tránh phạt sai thứ tự khi tài liệu xoay gần $45^\circ$). Chỉ tính trung bình trên các ảnh mà phương pháp tìm ra tứ giác (`found = 1`).
- **Tiêu chí đúng (`correct`):** Một dự đoán được tính là **đúng** nếu tìm được 4 góc và:
  $$\text{error\_px} \le 0{,}02 \times \sqrt{W^2 + H^2}$$
  tức sai số góc trung bình không vượt quá `2%` độ dài đường chéo ảnh (`CORRECT_TOL_RATIO = 0.02`). Trường hợp hàm `detect` trả về `None` được tính là **thất bại** (không loại khỏi mẫu).
- **Thời gian xử lý (`time_ms`):** Thời gian thực thi `pipeline.scan(..., enhance_mode=None, check_quality=False)` tính bằng mili-giây.

---

## 5. Kết quả thực nghiệm

> **Lưu ý quan trọng:** Các bảng dưới đây là **kết quả tạm thời trên 11/40 ảnh** trích trực tiếp từ `experiments/results/summary.csv` và `experiments/results/per_image.csv` (ngày 17/12/2026). **CHƯA CÓ SỐ LIỆU cuối** — toàn bộ bảng và biểu đồ sẽ được cập nhật sau khi đủ $\ge 40$ ảnh và chốt tham số ngày 21/12/2026.

### 5.1. So sánh tổng hợp các phương pháp (trên 11 ảnh tạm thời)

| Phương pháp | Số ảnh | Tìm thấy (`n_found`) | Đúng (`n_correct`) | Tỉ lệ đúng (%) | Sai số TB (px) | Thời gian TB (ms) |
|---|---:|---:|---:|---:|---:|---:|
| **PP1 — Canny (`canny`)** | 11 | 7 | 5 | **45,5%** | **81,56** | 16,9 |
| **PP2 — Adaptive (`threshold`)** | 11 | 10 | 5 | **45,5%** | 206,77 | 19,4 |
| **PP2 — Otsu (`threshold_otsu`)** | 11 | 11 | 4 | 36,4% | 95,72 | **6,9** |

### 5.2. Chi tiết theo từng điều kiện chụp (11 ảnh tạm thời)

| Điều kiện | Số ảnh | PP1 Canny (Đúng / TB px) | PP2 Adaptive (Đúng / TB px) | PP2 Otsu (Đúng / TB px) |
|---|---:|---|---|---|
| `nen-don-gian` | 3 | **3/3 (100,0%)** · 16,84 px | 2/3 (66,7%) · 56,18 px | 2/3 (66,7%) · 32,48 px |
| `nen-phuc-tap` | 1 | 0/1 (0,0%) · không tìm thấy | 0/1 (0,0%) · 505,23 px | 0/1 (0,0%) · 228,78 px |
| `thieu-sang` | 1 | **1/1 (100,0%)** · 8,02 px | **1/1 (100,0%)** · 13,92 px | 0/1 (0,0%) · 59,86 px |
| `nghieng-manh` | 3 | 1/3 (33,3%) · 80,67 px | **2/3 (66,7%)** · 133,19 px | **2/3 (66,7%)** · 99,40 px |
| `che-goc` | 3 | 0/3 (0,0%) · 351,04 px | 0/3 (0,0%) · 490,24 px | 0/3 (0,0%) · 122,86 px |
| **Tổng (`tat-ca`)** | **11** | **5/11 (45,5%)** · 81,56 px | **5/11 (45,5%)** · 206,77 px | **4/11 (36,4%)** · 95,72 px |

*Biểu đồ so sánh tỉ lệ đúng theo điều kiện:* `experiments/results/accuracy_by_condition.png`.

### 5.3. Minh hoạ kết quả tăng cường ảnh và ảnh thành công / thất bại
- **Ảnh minh hoạ tăng cường trước/sau:** Đã sinh cho cả 11 ảnh tại `experiments/results/enhance_*.png` (tiêu biểu `experiments/results/enhance_thieu-sang_001.png` cho thấy Otsu làm đen nửa trang do ánh sáng lệch, trong khi Adaptive giữ văn bản đọc được rõ ràng).
- **Ảnh thành công của PP1 (5 ảnh):** `experiments/results/pp1_ok_*.jpg` (`nen-don-gian_001..003`, `nghieng-manh_003`, `thieu-sang_001`).
- **Ảnh thành công của PP2 Adaptive (5 ảnh):** `experiments/results/pp2_ok_*.jpg` (`nen-don-gian_002..003`, `nghieng-manh_004..005`, `thieu-sang_001`).
- **Ảnh thất bại tiêu biểu của PP2 Adaptive (3 ảnh):** `experiments/failures/threshold_nen-don-gian_001.jpg`, `threshold_nen-phuc-tap_001.jpg`, `threshold_che-goc_002.jpg`.
- **Ảnh thành công / thất bại bản cuối (trên ≥ 40 ảnh):** CHƯA CÓ SỐ LIỆU cuối (cập nhật khi chạy lại `run_compare.py` trên bộ ảnh đầy đủ).

### 5.4. Kết quả đo sơ bộ chỉ số chất lượng trên 11 ảnh thật
Bảng số liệu trích từ `experiments/results/quality_metrics.csv` (sinh bằng `python experiments/check_quality_metrics.py`, đo với 4 góc nhãn chuẩn trên 11 ảnh thật và 11 bản làm mờ giả lập Gaussian $\sigma = 2$):

| Ảnh | Nhóm | Phương sai Laplacian (gốc) | Laplacian sau mờ ($\sigma=2$) | Diện tích (%) | Tỉ lệ cạnh đối | Cảnh báo kích hoạt |
|---|---|---:|---:|---:|---:|---|
| `che-goc_001.jpg` | `che-goc` | 787,9 | 30,1 | 70,1 | 0,88 | Góc sát mép |
| `che-goc_002.jpg` | `che-goc` | 667,7 | 43,5 | 50,6 | 0,86 | *(không)* |
| `che-goc_003.jpg` | `che-goc` | 1141,3 | 30,2 | 45,9 | 0,91 | Góc sát mép |
| `nen-don-gian_001.jpg` | `nen-don-gian` | 2971,1 | 86,8 | 67,5 | 0,96 | *(không)* |
| `nen-don-gian_002.jpg` | `nen-don-gian` | 1867,3 | 28,2 | 45,9 | 0,86 | *(không)* |
| `nen-don-gian_003.jpg` | `nen-don-gian` | 1338,0 | 52,2 | 85,9 | 0,98 | Góc sát mép |
| `nen-phuc-tap_001.jpg` | `nen-phuc-tap` | 2454,2 | 58,3 | 60,0 | 0,97 | *(không)* |
| `nghieng-manh_003.jpg` | `nghieng-manh` | 1062,4 | 50,3 | 25,7 | 0,89 | Góc sát mép |
| `nghieng-manh_004.jpg` | `nghieng-manh` | 881,9 | 35,3 | 31,7 | 0,62 | Quá nghiêng; Góc sát mép |
| `nghieng-manh_005.jpg` | `nghieng-manh` | 1093,7 | 30,6 | 40,6 | 0,66 | Quá nghiêng; Góc sát mép |
| `thieu-sang_001.jpg` | `thieu-sang` | 1115,0 | 40,6 | 58,4 | 0,92 | *(không)* |

- **Khoảng phân tách ngưỡng độ mờ:** 11 ảnh nét đạt `667,7 – 2971,1`; 11 ảnh mờ giả lập ($\sigma=2$) đạt `28,2 – 86,8`, tách biệt rõ qua ngưỡng `BLUR_VAR_MIN = 300`.
- **Kiểm chứng trên ảnh mờ thật:** CHƯA CÓ SỐ LIỆU (cần bổ sung 2–3 ảnh chụp rung/mờ thật và chạy lại `experiments/check_quality_metrics.py --blur-dir ...`).

---

## 6. Thảo luận

### 6.1. So sánh điểm mạnh, điểm yếu của từng phương pháp
Dù cỡ mẫu hiện tại mới dừng ở 11 ảnh, kết quả chi tiết theo từng ảnh (`experiments/results/per_image.csv`) đã cho thấy tính **bổ trợ rõ rệt** giữa PP1 và PP2:

1. **Nền đơn giản (`nen-don-gian`):**
   - PP1 đạt `3/3` (sai số TB `16,84` px) nhờ mép giấy sắc nét trên nền đều và bước chấm điểm theo độ trùng mép tránh bắt nhầm đường ron nền.
   - PP2 (Adaptive và Otsu) đạt `2/3` (`nen-don-gian_002` và `_003` đạt sai số rất nhỏ: `2,72` px và `18,3` px — chính xác hơn PP1). Riêng ở `nen-don-gian_001.jpg` (`experiments/failures/threshold_nen-don-gian_001.jpg`), một sợi dây cáp màu trắng chạm vào góc trên-phải tờ giấy bị gộp chung vào mặt nạ nhị phân, khiến bước `convexHull` kéo dài đỉnh tứ giác theo dây cáp (sai số `147,52` px).
2. **Nghiêng mạnh (`nghieng-manh`):**
   - PP2 nổi trội hơn với `2/3` ảnh đúng (`nghieng-manh_004`, `_005` — cả hai ảnh này PP1 đều thất bại với kết quả không tìm thấy hoặc sai số `155,78` px). Nguyên nhân là khi chụp nghiêng mạnh, một cạnh xa có thể bị yếu/đứt trong ảnh Canny, trong khi khối giấy trắng sau phân ngưỡng và bao lồi của PP2 vẫn giữ được hình tứ giác tổng thể.
   - Ngược lại, ở `nghieng-manh_003.jpg`, PP1 đúng (`5,56` px) còn PP2 bị sai do vùng nền sáng nối liền với tờ giấy.
3. **Thiếu sáng (`thieu-sang`):**
   - Trên `thieu-sang_001.jpg`, PP1 (`8,02` px) và PP2 Adaptive (`13,92` px) đều đúng, còn **PP2 Otsu thất bại** (`59,86` px). Điều này khẳng định trực tiếp lý thuyết Chương 2: một ngưỡng toàn cục Otsu không xử lý tốt vùng sáng–tối lệch nhau trên cùng một trang giấy, trong khi ngưỡng cục bộ Adaptive giải quyết hiệu quả hơn.
4. **Che góc (`che-goc`) và nền phức tạp (`nen-phuc-tap`):**
   - Cả 3 phương pháp đều đạt `0%` trên nhóm `che-goc` (3 ảnh) và `nen-phuc-tap` (1 ảnh). Khi một góc bị che, đa giác thật không còn là tứ giác khép kín 4 góc chuẩn nên cả `approxPolyDP` lẫn `convexHull` đều bị cắt vát góc; còn trên nền phức tạp có mảng sáng trùng màu giấy, mặt nạ threshold dễ gộp nhầm nền vào vùng giấy (gây sai số lớn `228–505` px ở PP2). Đây cũng là lý do hướng mở rộng bằng giao điểm đường thẳng (Hough Line) đáng cân nhắc để ước lượng lại góc bị che.
5. **Tốc độ xử lý:**
   - PP2 Otsu nhanh nhất (`6,9` ms/ảnh) vì chỉ tính một ngưỡng toàn cục; PP1 Canny (`16,9` ms/ảnh) và PP2 Adaptive (`19,4` ms/ảnh — do cửa sổ tích chập Gaussian lớn `101 × 101`) đều đủ nhanh để chạy tương tác thời gian thực trên CPU thông thường.
   - Đáng chú ý, PP1 thận trọng hơn (trả `None` ở `4/11` ảnh khó thay vì đoán sai), còn PP2 gần như luôn trả về một tứ giác (`10/11` với Adaptive, `11/11` với Otsu) nên sai số trung bình trên các ảnh tìm thấy bị kéo lên cao ở các ca thất bại.

### 6.2. Các giới hạn hiện tại
- **Cỡ mẫu còn nhỏ (11/40 ảnh):** Một số điều kiện (`nen-phuc-tap`, `thieu-sang`) mới có đúng 1 ảnh, chưa đủ ý nghĩa thống kê.
- **Nguy cơ lạc quan do chọn tham số trên cùng bộ ảnh:** Tham số hiện tại của cả PP1 và PP2 đều được dò và đánh giá trên cùng 11 ảnh, nên tỉ lệ `45,5%` mang tính tham khảo tạm thời và cần đo lại sau khi bổ sung thêm ~29 ảnh mới.
- **Nhãn góc cần rà soát thủ công đầy đủ:** 8 ảnh đầu tiên có nhãn góc do AI gợi ý ban đầu (phóng to từng góc), cần thành viên rà lại bằng `experiments/annotate.py --redo` để đảm bảo độ tin cậy ground truth.
- **Ngưỡng cảnh báo mờ chưa kiểm trên ảnh mờ thật:** Ngưỡng `BLUR_VAR_MIN = 300` hiện mới dựa trên ảnh làm mờ giả lập Gaussian, cần chụp thêm 2–3 ảnh mờ thực tế để hiệu chỉnh.

---

## 7. Ứng dụng minh hoạ và kết luận

### 7.1. Ứng dụng giao diện (GUI Tkinter — `app/main.py`)
Ứng dụng được xây dựng bằng Tkinter thuần theo bố cục hai cửa sổ gợi ý của giảng viên, không cần cài thêm thư viện ngoài (chuyển ảnh hiển thị qua PNG base64):

- **Khung điều khiển bên trái:** Mở thư mục hoặc chọn từng ảnh lẻ (hỗ trợ đường dẫn tiếng Việt qua `np.fromfile` + `cv2.imdecode`), danh sách ảnh, chọn phương pháp phát hiện đọc động từ `methods.LABELS` (PP1 Canny, PP2 Adaptive, PP2 Otsu), chọn chế độ tăng cường (`(không)`, `adaptive`, `clahe`, `equalize`, `otsu`), cùng các nút **Quét**, **Lưu kết quả** (PNG) và **So sánh các phương pháp**.
- **Khung hiển thị bên phải:** Song song hai khung hình gồm **Ảnh gốc kèm 4 góc** (`TL/TR/BR/BL` và khung tứ giác xanh) và **Ảnh đã quét** (sau nắn phối cảnh và tăng cường); phía dưới là hộp văn bản hiển thị cảnh báo chất lượng từ `quality.check` và thông báo lỗi nếu có.

*(Ảnh chụp màn hình giao diện ứng dụng sẽ bổ sung vào bản nháp đầy đủ 30/12)*

### 7.2. Kết luận và hướng phát triển
- **Kết luận định lượng cuối cùng:** CHƯA CÓ SỐ LIỆU (cập nhật sau khi chốt bộ dữ liệu ≥ 40 ảnh và chạy thực nghiệm chính thức ngày 21/12/2026).
- **Kết quả đạt được đến giai đoạn hiện tại:** Đã xây dựng trọn vẹn chuỗi xử lý dạng mô-đun (`src/snapdocs/`), bộ kiểm thử tự động (`tests/`), công cụ gán nhãn (`experiments/annotate.py`), kịch bản đánh giá tự động (`experiments/run_compare.py`) và ứng dụng GUI (`app/main.py`).
- **Hướng phát triển:**
  1. Bổ sung phương pháp tìm đường thẳng biên bằng **Hough Line + giao điểm** để khôi phục góc bị che khuất (`che-goc`).
  2. Kết hợp điều kiện kiểm tra góc tứ giác và độ trùng mép (từ PP1) với mặt nạ vùng sáng (từ PP2) nhằm giảm tỉ lệ báo sai trên nền phức tạp.
  3. Mở rộng thêm tiền xử lý cân bằng sáng (khử bóng đổ bằng phép chia nền ước lượng từ morphology) trước khi tìm biên và tăng cường ảnh.

---

## Phụ lục

### A. Phân công công việc (Nhóm 15)
- **Phi (nhánh `dev/phi`):** Khung kiến trúc hệ thống (`DESIGN.md`, `pipeline.py`, `methods.py`, `utils.py`), biến đổi phối cảnh (`warp.py`), PP1 (`detect_canny.py`), tăng cường ảnh (`enhance.py`), viết phần kỹ thuật PP1/warp/enhance (`report/phi-pp1-warp-enhance.md`).
- **Huấn (nhánh `dev/huan`):** Chụp bộ dữ liệu ảnh (≥ 40 ảnh theo 5 điều kiện + ảnh mờ thật), PP2 (`detect_threshold.py`), cảnh báo chất lượng ảnh (`quality.py`), viết báo cáo chính (`report/report.md`).
- **Việt (nhánh `dev/viet`):** Quản lý dữ liệu & đặt tên chuẩn, công cụ gán nhãn (`experiments/annotate.py`), kịch bản đánh giá và sinh biểu đồ (`experiments/run_compare.py`), giao diện GUI (`app/main.py`), duyệt báo cáo và chuẩn bị slide.

### B. Hướng dẫn cài đặt và chạy chương trình
Từ thư mục gốc của kho mã nguồn (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 1. Chạy toàn bộ bộ kiểm thử đơn vị
python -m pytest tests -q

# 2. Chạy đánh giá so sánh các phương pháp trên data/raw + data/annotations
python experiments/run_compare.py

# 3. Khởi chạy giao diện ứng dụng quét tài liệu
python app/main.py
```
