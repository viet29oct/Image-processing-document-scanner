"""Thông số dùng chung (xem docs/CONVENTIONS.md mục 3). Sửa ở đây, ghi lý do vào docs/DECISIONS.md."""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = REPO_ROOT / "data" / "raw"
DATA_ANNOTATIONS = REPO_ROOT / "data" / "annotations"
RESULTS_DIR = REPO_ROOT / "experiments" / "results"

CONDITIONS = ("nen-don-gian", "nen-phuc-tap", "thieu-sang", "nghieng-manh", "che-goc")

RANDOM_SEED = 42
MAX_STORED_LONG_SIDE = 1600   # px, ảnh lưu trong data/raw

WORK_LONG_SIDE = 800          # px, thu nhỏ trước khi detect rồi nhân toạ độ về ảnh gốc
BLUR_KSIZE = (5, 5)
CANNY_LOW, CANNY_HIGH = 10, 40
CANNY_BLUR_KSIZE = (9, 9)     # riêng cho PP1: làm mờ mạnh hơn để bớt vân bàn, chữ
CANNY_DILATE_KSIZE = 5        # ellipse; nối mép giấy bị đứt trước khi tìm contour
QUAD_MIN_ANGLE, QUAD_MAX_ANGLE = 45, 135   # độ; PP1 loại tứ giác méo quá
APPROX_EPS_RATIO = 0.02       # epsilon = ratio * chu vi contour
MIN_AREA_RATIO = 0.20         # contour tài liệu chiếm >= 20% diện tích ảnh
MORPH_KERNEL = (5, 5)         # ellipse
MORPH_CLOSE_ITER = 2
ADAPTIVE_BLOCK, ADAPTIVE_C = 35, 10
CLAHE_CLIP, CLAHE_GRID = 2.0, (8, 8)   # giới hạn tương phản, số ô (ngang, dọc)

# Nắn phẳng (warp)
WARP_FOCAL_RATIO = 0.75       # tiêu cự / cạnh dài ảnh: giả định camera chính điện thoại (~26 mm), ảnh chưa cắt
WARP_MAX_STRETCH = 3.0        # tỉ lệ khôi phục lệch hơn 3 lần so với cạnh đo được thì bỏ, dùng cạnh đo

CORRECT_TOL_RATIO = 0.02      # đúng khi sai số góc TB <= 2% độ dài đường chéo ảnh

# PP2 (detect_threshold)
THRESH_BLUR_KSIZE = (5, 5)
THRESH_ADAPTIVE_BLOCK, THRESH_ADAPTIVE_C = 101, -10   # block lớn để vùng giấy sáng liền một khối
THRESH_CLOSE_KSIZE = 5

# Cảnh báo chất lượng (quality.check); ngưỡng đo trên 11 ảnh thật, xem DECISIONS.md 17/12
BLUR_VAR_MIN = 300      # phương sai Laplacian (ảnh cạnh dài 800): ảnh nét 668–2971, làm mờ σ=2 ≤ 87
DOC_AREA_MIN = 0.20     # tài liệu chiếm < 20% ảnh = quá xa (ảnh thật thấp nhất 26%)
SKEW_RATIO_MIN = 0.75   # cạnh ngắn/dài của cặp cạnh đối < 0.75 = nghiêng mạnh (ảnh nghiêng 0.62–0.66, còn lại ≥ 0.86)
EDGE_MARGIN = 0.01      # góc cách mép ảnh < 1% cạnh ảnh = sát/ngoài khung

# PP3 (detect_hough)
HOUGH_CANNY_LOW, HOUGH_CANNY_HIGH = 30, 90   # cao hơn PP1 để ít đường rác
HOUGH_THRESHOLD_RATIO = 0.12   # số phiếu tối thiểu = tỉ lệ x cạnh ngắn ảnh
HOUGH_MAX_LINES = 20
