import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from experiments.check_canny_samples import main, run_preview  # noqa: E402
from snapdocs import methods, pipeline  # noqa: E402


def _make_blank_image(path: Path, color: tuple[int, int, int] = (30, 30, 30)) -> None:
    img = np.full((240, 320, 3), color, dtype=np.uint8)
    cv2.imwrite(str(path), img)


def test_run_preview_empty_and_missing_dir(tmp_path: Path) -> None:
    """Thư mục rỗng hoặc không tồn tại trả về toàn bộ bằng 0 và không lỗi."""
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    out_dir = tmp_path / "out"

    assert run_preview(empty_dir, out_dir) == {"total": 0, "found": 0, "failed": 0}
    assert run_preview(tmp_path / "missing", out_dir) == {
        "total": 0,
        "found": 0,
        "failed": 0,
    }


def test_main_empty_dir_prints_message(tmp_path: Path, capsys) -> None:
    """CLI main() in thông báo ngắn gọn khi thư mục đầu vào rỗng."""
    empty_dir = tmp_path / "raw"
    empty_dir.mkdir()
    out_dir = tmp_path / "preview"

    exit_code = main(["--input-dir", str(empty_dir), "--output-dir", str(out_dir)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Không có ảnh" in captured.out


def test_run_preview_separates_found_and_failed(tmp_path: Path, monkeypatch) -> None:
    """Lưu đúng ảnh detected/warped vào found/ và bản sao vào failed/."""
    input_dir = tmp_path / "raw"
    input_dir.mkdir()
    out_dir = tmp_path / "preview"

    ok_path = input_dir / "01_ok.jpg"
    fail_path = input_dir / "02_fail.png"
    _make_blank_image(ok_path, color=(20, 20, 20))
    _make_blank_image(fail_path, color=(40, 40, 40))
    (input_dir / "ignore.txt").write_text("not an image", encoding="utf-8")

    # Chỉ định góc cho ảnh đầu tiên (pixel góc [0, 0] == 20), trả None cho ảnh thứ hai
    corners = np.array([[40, 30], [260, 30], [260, 200], [40, 200]], dtype=np.float32)

    def _fake_detect(image: np.ndarray) -> np.ndarray | None:
        if int(image[0, 0, 0]) < 30:
            return corners
        return None

    monkeypatch.setitem(methods.METHODS, "fake", _fake_detect)

    counts = run_preview(input_dir, out_dir, method="fake")
    assert counts == {"total": 2, "found": 1, "failed": 1}

    detected_file = out_dir / "found" / "01_ok_detected.jpg"
    warped_file = out_dir / "found" / "01_ok_warped.jpg"
    failed_file = out_dir / "failed" / "02_fail.png"

    assert detected_file.is_file()
    assert warped_file.is_file()
    assert failed_file.is_file()
    assert not (out_dir / "found" / "02_fail_detected.jpg").exists()

    vis = cv2.imread(str(detected_file))
    assert vis is not None
    # Đã vẽ khung màu xanh lá (kênh G cao, B và R thấp)
    green_mask = (vis[:, :, 1] > 200) & (vis[:, :, 0] < 60) & (vis[:, :, 2] < 60)
    assert bool(green_mask.any())


def test_run_preview_handles_warped_none(tmp_path: Path, monkeypatch) -> None:
    """Khi r.found đúng nhưng r.warped là None, vẫn lưu _detected.jpg và bỏ qua _warped.jpg."""
    input_dir = tmp_path / "raw"
    input_dir.mkdir()
    out_dir = tmp_path / "preview"
    _make_blank_image(input_dir / "doc.jpeg")

    corners = np.array([[20, 20], [200, 20], [200, 180], [20, 180]], dtype=np.float32)
    monkeypatch.setattr(
        pipeline,
        "scan",
        lambda *_args, **_kwargs: pipeline.ScanResult(
            method="canny",
            corners=corners,
            warped=None,
        ),
    )

    counts = run_preview(input_dir, out_dir, method="canny")
    assert counts == {"total": 1, "found": 1, "failed": 0}
    assert (out_dir / "found" / "doc_detected.jpg").is_file()
    assert not (out_dir / "found" / "doc_warped.jpg").exists()


def test_cli_direct_execution_smoke(tmp_path: Path) -> None:
    """Chạy trực tiếp script qua python experiments/check_canny_samples.py hoạt động bình thường."""
    empty_dir = tmp_path / "raw"
    empty_dir.mkdir()
    out_dir = tmp_path / "out"
    script_path = REPO_ROOT / "experiments" / "check_canny_samples.py"

    proc = subprocess.run(
        [
            sys.executable,
            str(script_path),
            "--input-dir",
            str(empty_dir),
            "--output-dir",
            str(out_dir),
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    assert proc.returncode == 0
    assert "Không có ảnh" in proc.stdout
