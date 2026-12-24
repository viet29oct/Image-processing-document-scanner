# Xây dựng ứng dụng quét và hiệu chỉnh phối cảnh ảnh giấy tờ với phát hiện biên tài liệu trong điều kiện chụp phức tạp

**Môn học:** Nhập môn xử lý ảnh — Lớp D18CNPM1 — Nhóm 15  
**Thành viên:** Huấn (báo cáo chính, PP2, cảnh báo chất lượng, dữ liệu ảnh), Phi (PP1, nắn phối cảnh, tăng cường ảnh), Việt (đánh giá thực nghiệm, công cụ gán nhãn, giao diện GUI, tổng hợp và duyệt báo cáo)

> **Trạng thái bản thảo (v0.1 — 24/12/2026):** Đã cập nhật toàn bộ số liệu theo bộ 40 ảnh (`experiments/results/`, chạy 24/12/2026) và thêm PP3 Hough. Còn thiếu: phần chi tiết dữ liệu/đánh giá/GUI từ Việt (`report/sections/viet.md`), và một thành viên rà lại nhãn 4 góc.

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

1. Cài đặt và **so sánh định lượng** ba hướng tiếp cận phát hiện 4 góc tài liệu trên cùng quy trình đầu vào và bộ tiêu chí đánh giá:
   - **Phương pháp 1 (PP1):** Phát hiện biên `Canny` kết hợp `Contour` và xấp xỉ đa giác `approxPolyDP`.
   - **Phương pháp 2 (PP2):** Phân ngưỡng `Adaptive` / `Otsu` kết hợp hình thái học (`Morphology`) và bao lồi (`Convex Hull`).
   - **Phương pháp 3 (PP3, phần mở rộng):** `Hough Line` tìm 4 cạnh rồi lấy giao điểm làm góc.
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
7. **Biến đổi Hough (`cv2.HoughLines`):** Mỗi điểm biên bỏ phiếu cho các đường thẳng $(\rho, \theta)$ đi qua nó; đường nhiều phiếu là đường thẳng thật trong ảnh. Giao điểm của các đường cho phép suy ra góc giấy kể cả khi góc bị che.

---

## 3. Phương pháp đề xuất

### 3.1. Kiến trúc và luồng xử lý tổng thể
Toàn bộ hệ thống sử dụng một điểm vào thống nhất `pipeline.scan(image, method, enhance_mode, check_quality)` trả về đối tượng `ScanResult`. Cả ứng dụng giao diện (`app/main.py`) lẫn kịch bản đánh giá (`experiments/run_compare.py`) đều gọi qua hàm này để đảm bảo kết quả nhất quán.

```mermaid
flowchart LR
    A[Ảnh chụp BGR] --> D["Phát hiện 4 góc (METHODS)<br/>PP1: canny | PP2: threshold / threshold_otsu | PP3: hough"]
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
*(Tổng hợp theo code `src/snapdocs/detect_canny.py` và bản nháp `report/sections/phi.md` của Phi)*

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

### 3.4. Phương pháp 3 (PP3): Hough Line + giao điểm
*(Theo code `src/snapdocs/detect_hough.py` — phần của Phi)*

**Ý tưởng:** PP1 và PP2 cần nhìn thấy cả 4 đỉnh. PP3 chỉ cần thấy một phần của 4 **cạnh**: góc là giao điểm của hai cạnh kéo dài.

**Các bước xử lý:**
1. Thu nhỏ về cạnh dài `800` px, chuyển xám, Gaussian $9 \times 9$, Canny `30 / 90`.
2. `cv2.HoughLines`, giữ tối đa `20` đường nhiều phiếu nhất và bỏ các đường gần trùng nhau (`HOUGH_MAX_LINES = 20`, ngưỡng phiếu tỉ lệ `HOUGH_THRESHOLD_RATIO = 0.12`).
3. Ghép hai cặp đường gần song song, hai cặp cắt nhau ít nhất $45^\circ$, rồi tính 4 giao điểm.
4. Loại tứ giác lõm, quá méo hoặc nhỏ hơn `20%` ảnh; chọn tứ giác có tỉ lệ cạnh trùng mép cao nhất, nhân căn tỉ lệ diện tích.

### 3.5. Hiệu chỉnh phối cảnh (Perspective Warp)
*(Theo code `src/snapdocs/warp.py`)*

Từ 4 góc đã sắp thứ tự `(TL, TR, BR, BL)`, ảnh được ánh xạ sang hình chữ nhật đích bằng `cv2.getPerspectiveTransform` và `cv2.warpPerspective`. Điểm cần chú ý là **kích thước của hình chữ nhật đích**.

Nếu lấy thẳng độ dài cạnh đo trên ảnh, trang chụp nghiêng sẽ bị bẹt, vì cạnh hướng ra xa camera bị co ngắn. Vì vậy tỉ lệ rộng/cao được suy từ chính phép phối cảnh:
1. Đưa gốc toạ độ về giữa ảnh, chia toạ độ cho tiêu cự $f$ (tính bằng pixel).
2. Tính ma trận $H$ biến hình vuông đơn vị thành 4 góc giấy. Hai cột đầu $h_1, h_2$ là hướng của cạnh ngang và cạnh dọc trong không gian camera, nên $\text{rộng}/\text{cao} = \|h_1\| / \|h_2\|$.
3. Giữ cạnh có nhiều chi tiết hơn, kéo dài cạnh bị co cho đúng tỉ lệ. Nếu phải kéo quá 3 lần (tứ giác bắt nhầm) thì dùng cạnh đo được.

Tiêu cự được **giả định** bằng `0,75` × cạnh dài ảnh (`WARP_FOCAL_RATIO`, cỡ camera chính của điện thoại), vì ảnh không còn thông tin EXIF. Kiểm trên 40 ảnh với góc nhãn, so với tỉ lệ khổ A4 ($1:\sqrt2$): độ lệch trung bình giảm từ `6,4%` xuống `2,3%`; số ảnh lệch không quá 5% tăng từ 20 lên 37. Ba ảnh còn lệch là `nghieng-manh_003`, `_004`, `_005`. Cách này giả định ảnh chưa bị cắt (quang tâm ở giữa ảnh).

### 3.6. Tăng cường ảnh sau quét (Enhance)
*(Theo code `src/snapdocs/enhance.py` và bản nháp `report/sections/phi.md`)*

Sau khi nắn phẳng, ảnh được chuyển xám và cho phép chọn một trong 4 chế độ tăng cường:

| Chế độ | Kỹ thuật OpenCV & tham số | Đặc điểm quan sát trên ảnh thật |
|---|---|---|
| `equalize` | `cv2.equalizeHist` | Tăng tương phản toàn cục nhưng làm đậm cả vùng bóng đổ và nếp gấp giấy |
| `clahe` | `cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))` | Cân bằng đều hơn, giữ được mức xám tự nhiên của văn bản |
| `otsu` | `cv2.threshold(..., THRESH_BINARY + THRESH_OTSU)` | Tạo ảnh đen–trắng sắc nét khi sáng đều, nhưng ảnh thiếu sáng bị đen nửa trang |
| `adaptive` | `cv2.adaptiveThreshold(..., GAUSSIAN_C, block=35, C=10)` | Giữ chữ đọc rõ ngay cả khi ánh sáng không đều trên mặt giấy |

### 3.7. Mô-đun cảnh báo chất lượng ảnh (`src/snapdocs/quality.py`)
*(Phần phụ trách của Huấn)*

Để hỗ trợ người dùng phát hiện sớm ảnh chụp kém trước khi lưu hoặc xử lý lại, hàm `quality.check(image, corners)` kiểm tra 5 điều kiện độc lập và trả về danh sách cảnh báo ngắn hiển thị trực tiếp trên GUI:

| Tiêu chí | Công thức / cách đo | Ngưỡng (`config.py`) | Cơ sở chọn ngưỡng (11 ảnh đầu), kiểm lại trên 40 ảnh |
|---|---|---|---|
| **Ảnh mờ** | Thu cạnh dài về `800` px, cắt vùng tài liệu (nếu có 4 góc), tính phương sai Laplacian `cv2.Laplacian(gray, CV_64F).var()` | `BLUR_VAR_MIN = 300` | Trên 11 ảnh thật rõ nét: `667,7 – 2971,1`; khi làm mờ giả lập Gaussian $\sigma = 2$: `28,2 – 86,8`. Kiểm lại: 40 ảnh nét $\ge 509,2$; 3 ảnh mờ thật `73,7 – 160,0` |
| **Không tìm thấy 4 góc** | `corners is None` | — | Báo người dùng đổi phương pháp hoặc chụp lại trên nền tương phản hơn |
| **Tài liệu quá xa / quá nhỏ** | $\text{Area}(\text{quad}) / (H \times W)$ | `DOC_AREA_MIN = 0.20` | Diện tích nhỏ nhất trong 11 ảnh thật là `25,7%`. Kiểm lại: `nen-phuc-tap_003` (`17,5%`) và `_006` (`19,0%`) bị cảnh báo |
| **Chụp quá nghiêng** | $\min\!\left(\frac{\min(e_0, e_2)}{\max(e_0, e_2)},\ \frac{\min(e_1, e_3)}{\max(e_1, e_3)}\right)$ với $e_0..e_3$ là độ dài 4 cạnh theo thứ tự | `SKEW_RATIO_MIN = 0.75` | Hai ảnh nghiêng rõ (`nghieng-manh_004`, `_005`) đạt `0,62 – 0,66`. Kiểm lại: 7/8 ảnh nghiêng mạnh `0,51 – 0,66`; mọi ảnh khác $\ge 0,82$ |
| **Góc sát mép / ngoài khung** | Bất kỳ đỉnh nào cách biên ảnh $< 1\%$ chiều rộng hoặc chiều cao | `EDGE_MARGIN = 0.01` | Phát hiện nguy cơ cắt mất một phần nội dung tài liệu |

*Lưu ý cài đặt:* Vùng cắt tính độ nét được kẹp toạ độ vào trong khung ảnh `[0, W] × [0, H]` và 4 góc được chuẩn hoá qua `order_points` kèm kiểm tra cạnh khác 0 để tránh lỗi biên khi đầu vào suy biến hoặc có đỉnh nằm ngoài khung.

---

## 4. Dữ liệu và phương pháp đánh giá

*(Phần chi tiết quy trình thu thập, công cụ gán nhãn và thống kê đầy đủ sẽ bổ sung thêm từ `report/sections/viet.md`)*

### 4.1. Bộ dữ liệu ảnh tự chụp
Ảnh được chụp bằng điện thoại trên giấy mẫu/tài liệu không chứa thông tin cá nhân, resize cạnh dài $\le 1600$ px lưu tại `data/raw/` theo quy ước `<dieu-kien>_<NNN>.jpg`. Bộ dữ liệu được chia thành 5 nhóm điều kiện:

| Điều kiện (`condition`) | Mô tả thách thức | Mục tiêu | Số ảnh |
|---|---|---:|---:|
| `nen-don-gian` | Nền tương phản tốt, tương đối đồng nhất | $\ge 8$ | 8 |
| `nen-phuc-tap` | Nền nhiều hoa văn, vật thể xung quanh (7/8 ảnh đặt trên cùng một tờ lịch màu) | $\ge 8$ | 8 |
| `thieu-sang` | Ánh sáng yếu, bóng đổ hoặc sáng lệch một bên | $\ge 8$ | 7 |
| `nghieng-manh` | Góc chụp nghiêng lớn, biến dạng phối cảnh mạnh | $\ge 8$ | 8 |
| `che-goc` | Một phần góc/mép giấy bị che khuất | $\ge 8$ | 9 |
| **Tổng cộng** | **5 điều kiện** | **40–60** | **40** |

Nhóm `thieu-sang` thiếu 1 ảnh so với mục tiêu, vì một ảnh bị loại do hai góc giấy nằm ngoài khung hình. Ngoài 40 ảnh trên có 3 ảnh mờ thật (`data/blur_samples/`), chỉ dùng kiểm ngưỡng cảnh báo mờ.

**Hai phần của bộ ảnh:** 11 ảnh đầu được dùng khi chọn tham số; 29 ảnh chụp sau **không** được dùng để chọn tham số nên là phép thử độc lập (mục 5.3).

### 4.2. Gán nhãn 4 góc chuẩn
Mỗi ảnh trong `data/raw/` có một file nhãn tương ứng `data/annotations/<ten-anh>.json` lưu toạ độ 4 góc theo thứ tự `TL, TR, BR, BL` trên ảnh đã resize. Nhóm xây dựng công cụ `experiments/annotate.py` cho phép hiển thị gợi ý sẵn 4 góc từ `pipeline.scan`, kéo chỉnh từng đỉnh, hoàn tác (`z`), lưu (`Enter`/`s`), và hỗ trợ chia đều công việc giữa 3 thành viên (`--part k/3`) cũng như rà sửa lại (`--redo`). Với 29 ảnh bổ sung, nhãn do công cụ AI tạo: ước lượng 4 góc, bám vào mép giấy, rồi soát lại trên ảnh phóng to từng góc. Góc bị che được suy ra từ hai cạnh kéo dài. Nhãn này **chưa được thành viên nào rà độc lập**.

### 4.3. Tiêu chí đánh giá (`experiments/run_compare.py`, `src/snapdocs/evaluate.py`)
Với mỗi cặp `(phương pháp × ảnh có nhãn)`:
- **Sai số góc trung bình (`error_px`):** Tính bằng `match_error(pred, gt)` — khoảng cách Euclid trung bình giữa 4 cặp góc dự đoán và góc chuẩn theo phép ghép tối ưu (tránh phạt sai thứ tự khi tài liệu xoay gần $45^\circ$). Chỉ tính trung bình trên các ảnh mà phương pháp tìm ra tứ giác (`found = 1`).
- **Tiêu chí đúng (`correct`):** Một dự đoán được tính là **đúng** nếu tìm được 4 góc và:
  $$\text{error\_px} \le 0{,}02 \times \sqrt{W^2 + H^2}$$
  tức sai số góc trung bình không vượt quá `2%` độ dài đường chéo ảnh (`CORRECT_TOL_RATIO = 0.02`). Trường hợp hàm `detect` trả về `None` được tính là **thất bại** (không loại khỏi mẫu).
- **Thời gian xử lý (`time_ms`):** Thời gian thực thi `pipeline.scan(..., enhance_mode=None, check_quality=False)` tính bằng mili-giây.

---

## 5. Kết quả thực nghiệm

Số liệu lấy từ `experiments/results/summary.csv` và `per_image.csv` (40 ảnh, chạy 24/12/2026). Sai số trung bình chỉ tính trên ảnh có tìm thấy tứ giác.

### 5.1. So sánh tổng hợp các phương pháp

| Phương pháp | Số ảnh | Tìm thấy | Đúng | Tỉ lệ đúng (%) | Sai số TB (px) | Thời gian TB (ms) |
|---|---:|---:|---:|---:|---:|---:|
| **PP1 — Canny (`canny`)** | 40 | 25 | 14 | 35,0 | 170,59 | 21,0 |
| **PP2 — Adaptive (`threshold`)** | 40 | 35 | 16 | 40,0 | 161,11 | 24,3 |
| **PP2 — Otsu (`threshold_otsu`)** | 40 | 40 | 11 | 27,5 | 152,4 | 8,3 |
| **PP3 — Hough (`hough`)** | 40 | 37 | 13 | 32,5 | 130,99 | 122,6 |

### 5.2. Chi tiết theo từng điều kiện chụp

Mỗi ô: số ảnh đúng (tỉ lệ) · sai số trung bình.

| Điều kiện | PP1 Canny | PP2 Adaptive | PP2 Otsu | PP3 Hough |
|---|---|---|---|---|
| `nen-don-gian` | 6/8 (75,0%) · 73,78 px | 5/8 (62,5%) · 55,6 px | 3/8 (37,5%) · 45,35 px | 2/8 (25,0%) · 96,08 px |
| `nen-phuc-tap` | 1/8 (12,5%) · 427,23 px | 0/8 (0,0%) · 263,73 px | 0/8 (0,0%) · 318,54 px | 1/8 (12,5%) · 261,79 px |
| `thieu-sang` | 3/7 (42,9%) · 9,0 px | 4/7 (57,1%) · 89,54 px | 1/7 (14,3%) · 204,22 px | 5/7 (71,4%) · 13,1 px |
| `nghieng-manh` | 4/8 (50,0%) · 42,5 px | 7/8 (87,5%) · 58,09 px | 7/8 (87,5%) · 44,12 px | 0/8 (0,0%) · 187,59 px |
| `che-goc` | 0/9 (0,0%) · 172,73 px | 0/9 (0,0%) · 361,97 px | 0/9 (0,0%) · 155,83 px | 5/9 (55,6%) · 86,6 px |
| `tat-ca` | 14/40 (35,0%) · 170,59 px | 16/40 (40,0%) · 161,11 px | 11/40 (27,5%) · 152,4 px | 13/40 (32,5%) · 130,99 px |

![Tỉ lệ đúng theo điều kiện](../experiments/results/accuracy_by_condition.png)

### 5.3. Ảnh đã dùng và chưa dùng khi chọn tham số

| Phương pháp | 11 ảnh đã dùng chọn tham số | 29 ảnh chưa dùng |
|---|---|---|
| PP1 — Canny (`canny`) | 5/11 (45,5%) | 9/29 (31,0%) |
| PP2 — Adaptive (`threshold`) | 5/11 (45,5%) | 11/29 (37,9%) |
| PP2 — Otsu (`threshold_otsu`) | 4/11 (36,4%) | 7/29 (24,1%) |
| PP3 — Hough (`hough`) | 5/11 (45,5%) | 8/29 (27,6%) |

Cả bốn đều thấp hơn trên ảnh mới. Cột bên phải phản ánh khả năng thực tế sát hơn. Hai cột có tỉ lệ các điều kiện khác nhau nên mức giảm không hoàn toàn do tham số.

### 5.4. Minh hoạ
- **Tăng cường ảnh:** `experiments/results/enhance_*.png` (11 ảnh đầu). Ở `enhance_thieu-sang_001.png`, Otsu làm đen nửa trang do sáng lệch, còn Adaptive vẫn đọc được.
- **Ảnh đúng:** `experiments/results/pp1_ok_*.jpg`, `pp2_ok_*.jpg`, `hough_ok_*.jpg`.
- **Ảnh sai:** `experiments/failures/<phương-pháp>_<ảnh>.jpg` (xanh lá: nhãn; đỏ: kết quả).

### 5.5. Chỉ số chất lượng
Tính với 4 góc nhãn chuẩn (`experiments/results/quality_metrics.csv`). Ba cột cuối là số ảnh có cảnh báo.

| Điều kiện | Số ảnh | Laplacian | Diện tích (%) | Tỉ lệ cạnh đối | Quá nghiêng | Quá nhỏ | Góc sát mép |
|---|---:|---|---|---|---:|---:|---:|
| `nen-don-gian` | 8 | 1338,0 – 2971,1 | 30,5 – 85,9 | 0,85 – 0,98 | 0 | 0 | 1 |
| `nen-phuc-tap` | 8 | 2165,0 – 2782,0 | 17,5 – 60,0 | 0,91 – 0,97 | 0 | 2 | 0 |
| `thieu-sang` | 7 | 1115,0 – 4980,6 | 27,1 – 58,4 | 0,88 – 0,98 | 0 | 0 | 0 |
| `nghieng-manh` | 8 | 509,2 – 1947,7 | 23,9 – 40,6 | 0,51 – 0,89 | 7 | 0 | 4 |
| `che-goc` | 9 | 667,7 – 2775,8 | 28,2 – 70,1 | 0,82 – 0,95 | 0 | 0 | 2 |

- **Ngưỡng mờ:** 40 ảnh nét đạt `509,2 – 4980,6`; 3 ảnh mờ thật đạt `73,7`, `126,5`, `160,0`. Ngưỡng `300` tách đúng cả 43 ảnh. Ảnh mờ thật tính trên toàn khung hình vì không có nhãn góc, còn ảnh nét tính trên vùng giấy.
- **Ngưỡng nghiêng:** cảnh báo 7/8 ảnh `nghieng-manh` và không cảnh báo nhầm ảnh nào ở nhóm khác. Ảnh lọt là `nghieng-manh_003` (tỉ lệ `0,89`).

## 6. Thảo luận

### 6.1. So sánh điểm mạnh, điểm yếu
1. **Nền đơn giản:** PP1 tốt nhất (6/8). Hough chỉ đúng 2/8: ở `nen-don-gian_005` và `_007` nó lấy mép mặt ghế thay cho mép giấy, vì công thức điểm ưu tiên tứ giác lớn. PP2 Adaptive sai ở `nen-don-gian_001` do dây cáp trắng dính vào vùng giấy.
2. **Nền phức tạp:** cả bốn đều yếu (cao nhất 1/8). Trên tờ lịch nhiều màu, PP1 thường bắt đường bao gần trùng khung ảnh (sai số khoảng `460 – 530` px), PP2 gộp mảng sáng của tờ lịch vào giấy, Hough bắt mép tờ lịch (ví dụ `nen-phuc-tap_003`). Hai ảnh `_003`, `_006` có giấy nhỏ hơn ngưỡng `MIN_AREA_RATIO = 0.20` nên chắc chắn sai; nhưng khi thử hạ ngưỡng xuống `0.15` và `0.10`, số ảnh đúng của nhóm này không tăng, nên nguyên nhân chính là nền.
3. **Thiếu sáng:** Hough tốt nhất (5/7), PP2 Adaptive 4/7, PP1 3/7. PP2 Otsu chỉ 1/7: một ngưỡng chung không tách được giấy khi nửa trang nằm trong bóng, đúng với lý thuyết ở Chương 2.
4. **Nghiêng mạnh:** cả hai biến thể PP2 đều đúng 7/8 vì giấy vẫn là một khối sáng liền. Hough 0/8, do hai nguyên nhân đã kiểm bằng nhãn góc: ở 4 ảnh (`_004`, `_007`, `_009`, `_010`) giấy méo quá giới hạn hình học của bước ghép (cạnh đối lệch tối đa $35^\circ$, cạnh kề cắt nhau ít nhất $45^\circ$); ở 4 ảnh còn lại, ít nhất một cạnh giấy không có đường tương ứng trong 20 đường được giữ, nên thuật toán lấy đường khác như mép ghế.
5. **Che góc:** chỉ Hough làm được (5/9). PP1 và PP2 đều 0/9: vật che làm đường bao mất đỉnh hoặc dính thêm vật vào giấy.
6. **Tốc độ:** Otsu nhanh nhất (`8,3` ms), PP1 `21,0` ms, Adaptive `24,3` ms, Hough `122,6` ms. Thời gian phụ thuộc máy chạy.

**Các phương pháp bổ trợ nhau:** 28/40 ảnh (70%) có ít nhất một phương pháp đúng, trong khi phương pháp tốt nhất chỉ đạt 16/40 (40%). Đây là mức trần nếu luôn chọn đúng phương pháp cho từng ảnh, **không phải** kết quả của một bộ kết hợp đã cài đặt.

### 6.2. Các giới hạn hiện tại
- **Cỡ mẫu nhỏ:** mỗi điều kiện 7 đến 9 ảnh, nên chênh lệch 1–2 ảnh giữa hai phương pháp chưa đủ để kết luận.
- **Bối cảnh ít đa dạng:** nhiều ảnh trong một nhóm chụp cùng mặt bàn hoặc cùng tờ lịch.
- **Nhãn góc chưa được người rà độc lập**, nhất là góc bị che (suy ra từ cạnh kéo dài). Cần rà bằng `experiments/annotate.py --redo`.
- **Tham số chọn trên 11 ảnh đầu** và chưa chỉnh lại, để giữ 29 ảnh sau làm phép thử độc lập.

---

## 7. Ứng dụng minh hoạ và kết luận

### 7.1. Ứng dụng giao diện (GUI Tkinter — `app/main.py`)
Ứng dụng được xây dựng bằng Tkinter thuần theo bố cục hai cửa sổ gợi ý của giảng viên, không cần cài thêm thư viện ngoài (chuyển ảnh hiển thị qua PNG base64):

- **Khung điều khiển bên trái:** Mở thư mục hoặc chọn từng ảnh lẻ (hỗ trợ đường dẫn tiếng Việt qua `np.fromfile` + `cv2.imdecode`), danh sách ảnh, chọn phương pháp phát hiện đọc động từ `methods.LABELS` (PP1 Canny, PP2 Adaptive, PP2 Otsu, PP3 Hough), chọn chế độ tăng cường (`(không)`, `adaptive`, `clahe`, `equalize`, `otsu`), cùng các nút **Quét**, **Lưu kết quả** (PNG) và **So sánh các phương pháp**.
- **Khung hiển thị bên phải:** Song song hai khung hình gồm **Ảnh gốc kèm 4 góc** (`TL/TR/BR/BL` và khung tứ giác xanh) và **Ảnh đã quét** (sau nắn phối cảnh và tăng cường); phía dưới là hộp văn bản hiển thị cảnh báo chất lượng từ `quality.check` và thông báo lỗi nếu có.

![Cửa sổ chính](../experiments/results/gui_main.png)

Nút **So sánh các phương pháp** mở cửa sổ đặt cạnh nhau 4 góc và ảnh nắn phẳng của từng phương pháp. Ví dụ dưới đây Hough lấy nhầm mép phía sau tờ giấy, ba phương pháp còn lại đúng:

![Cửa sổ so sánh](../experiments/results/gui_compare.png)

### 7.2. Kết luận và hướng phát triển
- **Kết luận định lượng:** Trên 40 ảnh, PP2 Adaptive đúng nhiều nhất (16/40, 40,0%), tiếp theo là PP1 Canny (14/40, 35,0%), PP3 Hough (13/40, 32,5%) và PP2 Otsu (11/40, 27,5%). Không phương pháp nào tốt nhất ở mọi điều kiện: PP1 hợp nền đơn giản, PP2 hợp ảnh nghiêng, Hough hợp ảnh che góc và thiếu sáng. Nền phức tạp chưa được giải quyết.
- **Kết quả đạt được đến giai đoạn hiện tại:** Đã xây dựng trọn vẹn chuỗi xử lý dạng mô-đun (`src/snapdocs/`), bộ kiểm thử tự động (`tests/`), công cụ gán nhãn (`experiments/annotate.py`), kịch bản đánh giá tự động (`experiments/run_compare.py`) và ứng dụng GUI (`app/main.py`).
- **Hướng phát triển:**
  1. Kết hợp các phương pháp: chạy cả ba rồi chọn tứ giác theo một thang điểm chung, vì 70% số ảnh có ít nhất một phương pháp đúng.
  2. Kết hợp điều kiện kiểm tra góc tứ giác và độ trùng mép (từ PP1) với mặt nạ vùng sáng (từ PP2) nhằm giảm tỉ lệ báo sai trên nền phức tạp.
  3. Mở rộng thêm tiền xử lý cân bằng sáng (khử bóng đổ bằng phép chia nền ước lượng từ morphology) trước khi tìm biên và tăng cường ảnh.

---

## Phụ lục

### A. Phân công công việc (Nhóm 15)
- **Phi (nhánh `dev/phi`):** Khung kiến trúc hệ thống (`DESIGN.md`, `pipeline.py`, `methods.py`, `utils.py`), biến đổi phối cảnh (`warp.py`), PP1 (`detect_canny.py`), PP3 Hough (`detect_hough.py`), tăng cường ảnh (`enhance.py`), viết phần kỹ thuật PP1/warp/enhance (`report/sections/phi.md`).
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
