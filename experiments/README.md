# experiments/

- `run_compare.py` (T08): chạy mọi phương pháp trên `data/raw/`, so với `data/annotations/`, xuất `results/` (`per_image.csv`, `summary.csv`, `accuracy_by_condition.png`) và ảnh thất bại vào `failures/`. `--methods canny` để chạy riêng một phương pháp.
- `check_quality_metrics.py` (T09): đo phương sai Laplacian (ảnh gốc và mờ giả lập σ=2), tỉ lệ diện tích, độ nghiêng và cảnh báo trên `data/raw/` (hỗ trợ `--blur-dir` cho ảnh chụp mờ thật), ghi `results/quality_metrics.csv`.
- `annotate.py`: gán nhãn 4 góc cho `data/raw/` → `data/annotations/` (xem `docs/DESIGN.md` mục 4).
- `results/`: bảng và biểu đồ dùng cho báo cáo.
- `failures/`: ảnh minh hoạ trường hợp phương pháp thất bại.
