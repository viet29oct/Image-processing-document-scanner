# Tasks

Kế hoạch theo **người × tuần**, thiết kế để **mọi thứ xong trước ngày thi 1 tuần**: cổng "XONG HẾT" là **5/1/2027**; tuần 6/1 → 12/1 chỉ luyện hỏi đáp và sửa lỗi nhỏ, **không thêm tính năng, không đổi báo cáo lớn**. Thi/nộp **12/01/2027** (hình thức chính xác: chưa rõ, xem T18).

Hạn là **23:59 của ngày ghi**. Phân công là **đề xuất**, nhóm duyệt/đổi được; đổi thì cập nhật file này. Tích `[x]` khi xong. Lập 6/12/2026.

## Vai trò

| Người | Luồng | Code | Báo cáo |
|---|---|---|---|
| **Phi** | A | warp, PP1 (Canny + Contour), enhance, Hough (tuỳ chọn) | Viết phần kỹ thuật của mình, gửi Huấn |
| **Huấn** | B | Chụp toàn bộ ảnh, PP2 (Otsu/Adaptive + Morphology + Hull), cảnh báo chất lượng | **Viết báo cáo chính** (chủ biên) |
| **Việt** | C | dữ liệu, công cụ nhãn, `run_compare`, GUI | **Tổng hợp và duyệt báo cáo**, chốt bản nộp, làm slide |

**Quyền merge:** chỉ Phi và Việt, được tự merge PR của mình. Huấn tạo commit và PR; PR của Huấn do Phi hoặc Việt xem nhanh rồi merge.

## Mốc chung

| Ngày | Mốc | Điều kiện đạt |
|---|---|---|
| 13/12 (CN) | **ĐB1** | Có ≥ 40 ảnh + nhãn; warp, PP1, PP2 chạy qua `pipeline.scan` |
| 20/12 (CN) | **ĐB2 — chốt lõi** | `run_compare` có bảng PP1 vs PP2; quality + enhance xong; Hough: quyết định làm hay bỏ |
| 21/12 | **Chốt tham số + số liệu** | Việt chạy lại `run_compare` lần cuối → `experiments/results/` là bản dùng cho báo cáo |
| 23/12 | **Dừng thêm tính năng** | GUI xong; từ đây chỉ sửa lỗi |
| 26/12 | **Đủ phần viết** | Phi, Việt gửi phần kỹ thuật cho Huấn |
| 30/12 | **Bản nháp báo cáo đầy đủ** | Huấn giao Việt |
| 1/1 | **Duyệt xong** | Việt trả góp ý, đã kiểm số với `results/` |
| 3/1 (CN) | **Chốt bản nộp** | Báo cáo bản cuối + slide xong |
| 4/1 | **Demo thử** | Cả nhóm chạy demo trọn vẹn trên máy sẽ dùng, từ repo sạch |
| **5/1** | **XONG HẾT** | Repo sạch, báo cáo + slide + demo sẵn sàng; không còn việc mở |
| 6/1 → 12/1 | Luyện | Hỏi đáp chéo, không đổi nội dung lớn |

Mỗi Chủ nhật (13/12, 20/12, 27/12, 3/1): mỗi người **push nhánh `dev/<tên>`**, cập nhật checklist trong file này, nhắn nhóm "xong gì / vướng gì". Trễ quá 2 ngày hoặc vướng thì báo ngay để chia lại việc.

Phụ thuộc chính: **ảnh và nhãn (tuần 1)** là đầu vào của `run_compare` (tuần 2); **số liệu chốt 21/12** là đầu vào của báo cáo.

---

## Kế hoạch của Phi (luồng A)

### Tuần 1 (7/12 → 13/12) — warp, PP1, ảnh
- [x] **7/12** Merge PR #3 (thiết kế chung) vào `main`
- [x] **8/12** `warp.warp` + test: kích thước đầu ra đúng, góc tổng hợp sai số < 1 px
- [x] **10/12** `detect_canny.detect` (Canny → contour → approxPolyDP) + test ảnh tổng hợp; chạy được qua `pipeline.scan`
- [x] **11/12** PR warp + PP1 vào `main`, test qua
- [x] **18/12** Gán nhãn phần ảnh Việt chia cho mình (~1/3) (24/12: AI gán 29 ảnh mới, đủ 40 nhãn; **chờ thành viên rà** bằng `annotate.py --redo`)
- [x] **13/12** Chạy PP1 trên ảnh thật: lưu 5 ảnh thành công + 3 thất bại, nhận xét ngắn vào `DECISIONS.md`; push `dev/phi`

### Tuần 2 (14/12 → 20/12) — enhance, chỉnh PP1
- [x] **16/12** `enhance.enhance` (equalize, CLAHE, Otsu, Adaptive) + test
- [x] **17/12** Script so sánh trước/sau trên ≥ 5 ảnh → `experiments/results/enhance_*.png`
- [x] **18/12** Chỉnh tham số PP1 dựa trên kết quả `run_compare` (ghi lý do vào `DECISIONS.md`)
- [x] **19/12** Cùng nhóm quyết định có làm Hough không (ghi `DECISIONS.md`)
- [x] **20/12** Chốt PP1 + enhance, merge `main`; push `dev/phi`

### Tuần 3 (21/12 → 27/12) — Hough (tuỳ chọn), viết phần của mình
- [x] **21/12** Tham số PP1 đã chốt (không đổi nữa)
- [x] **22/12** *(chỉ nếu quyết định làm)* `detect_hough.py` + thêm vào `METHODS` + test; Việt chạy lại `run_compare`
- [x] **23/12** Mọi code của Phi đã vào `main` (dừng tính năng)
- [x] **25/12** Viết phần kỹ thuật PP1, warp, enhance (Hough nếu có) vào `report/sections/phi.md`: mô tả đúng với code, hình/bảng từ `experiments/results/`, đánh dấu phần ngoài slide
- [ ] **26/12** Gửi Huấn
- [ ] **27/12** Push `dev/phi`; kiểm tra README mục "Bắt đầu nhanh" chạy được từ clone mới (đã thử 17/12 trên clone sạch: cài, 63 test, `run_compare` đều chạy; thử lại 27/12)

### Tuần 4 (28/12 → 3/1) — rà soát
- [ ] **30/12** Đọc bản nháp báo cáo, sửa chỗ sai liên quan phần mình (gửi Huấn)
- [ ] **1/1** Rà code: xoá file thừa, đảm bảo `pytest` qua trên `main`
- [ ] **3/1** Đọc bản chốt; kiểm số trong phần mình khớp `results/`
- [ ] **4/1** Demo thử cùng nhóm
- [ ] **5/1** XONG HẾT

### Tuần 5 (6/1 → 12/1) — chỉ luyện
- [ ] Nắm phần mình (xem `docs/members/phi.md`), hỏi đáp chéo với Huấn, Việt

---

## Kế hoạch của Huấn (luồng B + báo cáo chính)

### Tuần 1 (7/12 → 13/12) — PP2, ảnh
- [x] **7/12** `git merge origin/main` vào `dev/huan`, đổi remote sang tên repo mới, đọc `docs/DESIGN.md`; **push** (đã merge mới nhất 17/12, chờ push)
- [ ] **15/12** Chụp **toàn bộ** bộ ảnh: ≥ 40 ảnh, đủ 5 điều kiện, mỗi điều kiện ≥ 8; che thông tin cá nhân; gửi Việt
- [x] **11/12** `detect_threshold.detect` (Otsu/Adaptive → closing → convex hull → 4 điểm) + test ảnh tổng hợp; chạy được qua `pipeline.scan`; mở PR
- [ ] **18/12** Gán nhãn phần ảnh Việt chia cho mình (~1/3)
- [x] **13/12** Chạy PP2 trên ảnh thật: lưu 5 ảnh thành công (`pp2_ok_*.jpg`) + 3 thất bại (`failures/threshold_*.jpg`), nhận xét vào `DECISIONS.md`; bảng nháp độ mờ (`experiments/results/quality_metrics.csv`) cho ≥ 10 ảnh rõ/mờ (17/12)

### Tuần 2 (14/12 → 20/12) — chất lượng, khung báo cáo
- [ ] **18/12** Chỉnh tham số PP2 dựa trên `run_compare` (ghi lý do vào `DECISIONS.md`) *(tạm giữ tham số đến khi đủ ≥ 40 ảnh để tránh overfit trên 11 ảnh)*
- [x] **19/12** `quality.check` (mờ, quá xa, nghiêng) + test; ngưỡng lấy từ phân bố trên ảnh thật, ghi vào `DECISIONS.md`; mở PR *(17/12: đã sửa lỗi biên ROI/suy biến và bổ sung test)*
- [x] **20/12** Dựng xương sống báo cáo `report/report.md` theo dàn ý `DESIGN.md` mục 6 (tiêu đề từng chương, ghi chú nguồn); push `dev/huan`

### Tuần 3 (21/12 → 27/12) — viết báo cáo
- [ ] **21/12** Tham số PP2 + ngưỡng quality đã chốt
- [ ] **23/12** Mọi code của Huấn đã vào `main` (dừng tính năng)
- [x] **24/12** Viết chương 1–2 (mở đầu, cơ sở lý thuyết gắn với slide Ch2–Ch4; nêu phần ngoài slide) *(17/12 trong `report/report.md`)*
- [ ] **26/12** Viết phần PP2 + cảnh báo chất lượng; nhận phần của Phi và Việt *(17/12: đã viết xong phần PP2, quality và ghép phần của Phi; chờ phần của Việt)*
- [ ] **27/12** Ghép bản v0; push `dev/huan` *(17/12: bản nháp v0 đã sẵn sàng tại `report/report.md`, chờ push và cập nhật số liệu 40 ảnh)*

### Tuần 4 (28/12 → 3/1) — hoàn thiện báo cáo
- [ ] **30/12** Bản nháp **đầy đủ** (đủ 7 mục, không còn `CHƯA CÓ SỐ LIỆU`) giao Việt
- [ ] **2/1** Sửa theo góp ý của Việt
- [ ] **3/1** Bản cuối vào `report/`
- [ ] **4/1** Demo thử cùng nhóm
- [ ] **5/1** XONG HẾT

### Tuần 5 (6/1 → 12/1) — chỉ luyện
- [ ] Nắm phần mình (`docs/members/huan.md`) và toàn bộ báo cáo chính; hỏi đáp chéo

---

## Kế hoạch của Việt (luồng C + duyệt báo cáo)

### Tuần 1 (7/12 → 13/12) — dữ liệu, nhãn
- [ ] **7/12** `git merge origin/main` vào `dev/viet`, đổi remote sang tên repo mới, đọc `docs/DESIGN.md`; **push**
- [ ] **16/12** Nhận ảnh từ Huấn, resize ≤ 1600 px, đặt tên `<điều-kiện>_<NNN>.jpg`, commit vào `data/raw/` (≥ 40 ảnh, mỗi điều kiện ≥ 8); chia ảnh để gán nhãn làm 3 phần
- [ ] **16/12** `experiments/annotate.py` (click 4 góc → JSON, hoàn tác, bỏ qua; xem `DESIGN.md` mục 4); chạy được trên ≥ 3 ảnh
- [ ] **18/12** Gán nhãn phần của mình; kiểm tra **mọi ảnh có JSON** trong `data/annotations/`
- [ ] **13/12** Gửi câu hỏi cho GV (T18: hình thức thi, hạn nộp, số trang, thang điểm); push `dev/viet`

### Tuần 2 (14/12 → 20/12) — đánh giá
- [x] **15/12** `experiments/run_compare.py` chạy được với danh sách `METHODS` hiện có (đọc ảnh + nhãn, ghi `per_image.csv`)
- [ ] **17/12** `run_compare` chạy end-to-end PP1 + PP2: `summary.csv` (điều kiện × phương pháp)
- [ ] **18/12** Biểu đồ `accuracy_by_condition.png`; ảnh thất bại vào `experiments/failures/`; báo Phi, Huấn kết quả để chỉnh tham số
- [ ] **20/12** `results/` bản v1, merge `main`; push `dev/viet`

### Tuần 3 (21/12 → 27/12) — chốt số liệu, GUI
- [x] *(24/12, Phi chạy trên 40 ảnh)* **21/12** Chạy lại `run_compare` sau khi Phi, Huấn chốt tham số → **`results/` bản dùng cho báo cáo**
- [x] **23/12** GUI hai cửa sổ trong `app/` (mở ảnh, chọn phương pháp từ `METHODS`, xem ảnh gốc / đã quét / cảnh báo; xem `DESIGN.md` mục 5) merge `main` — dừng tính năng
- [ ] **25/12** Viết phần dữ liệu, đánh giá, GUI vào `report/sections/viet.md`
- [ ] **26/12** Gửi Huấn
- [ ] **27/12** Push `dev/viet`

### Tuần 4 (28/12 → 3/1) — duyệt báo cáo, slide
- [ ] **30/12** Nhận bản nháp của Huấn
- [ ] **1/1** **Duyệt xong**: kiểm mọi số với `experiments/results/`, đối chiếu mô tả với code và `docs/spec.md`, gửi góp ý
- [ ] **2/1** Làm slide từ báo cáo
- [ ] **3/1** Chốt bản nộp (báo cáo + slide)
- [ ] **4/1** Chủ trì demo thử từ repo sạch (clone mới → cài → chạy GUI + `run_compare`)
- [ ] **5/1** XONG HẾT: repo sạch, `main` chạy được, bản nộp đã lưu

### Tuần 5 (6/1 → 12/1) — chỉ luyện
- [ ] Nắm phần mình (`docs/members/viet.md`), hỏi đáp chéo

---

## Việc chung

| ID | Việc | Người | Hạn | Trạng thái |
|---|---|---|---|---|
| T01 | Cập nhật sheet đăng ký của lớp theo tên đề tài đã chốt | cả nhóm | 29/11 | done |
| T02 | Dựng khung repo, quy trình, nhánh | Phi | 29/11 | done |
| T17 | Thiết kế chung (`DESIGN.md`, `pipeline.scan`, `methods`, `utils`) | Phi | 3/12 | done |
| T18 | Hỏi GV: hình thức thi, hạn nộp, số trang, thang điểm, có nộp code không | Việt | 13/12 | todo |
