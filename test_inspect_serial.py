from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

CLI = Path(__file__).with_name("inspect_serial.py").resolve()
FRAME = "jodo 260 ondo 22.0 51.0 soil_moisture "


class InspectTest(unittest.TestCase):
    def run_file(self, content):
        with TemporaryDirectory() as folder:
            path = Path(folder, "합성 기록.txt")
            if content is not None:
                path.write_bytes(content)
            result = subprocess.run([sys.executable, "-B", str(CLI), str(path)],
                                    capture_output=True, text=True, cwd=folder)
            if content is not None:
                self.assertEqual(path.read_bytes(), content)
            self.assertEqual(list(Path(folder).iterdir()), [] if content is None else [path])
            return result

    def test_valid_and_threshold(self):
        result = self.run_file((FRAME + "39\r\n" + FRAME + "40\r\n").encode("utf-8-sig"))
        self.assertEqual(result.returncode, 0)
        self.assertIn("정상 2", result.stdout)
        self.assertIn("39~40% · 40% 미만 1건", result.stdout)

    def test_mixed_missing_and_bad(self):
        data = ["", "jodo 1 ondo 22", FRAME + "NaN", FRAME + "101", "unrelated",
                FRAME + "39", "jodo 2048 ondo 20 30 soil_moisture 50"]
        result = self.run_file("\n".join(data).encode())
        self.assertEqual(result.returncode, 1)
        self.assertIn("전체 7행 · 정상 1 · 빈 행 1 · 불량 5", result.stdout)
        self.assertIn("2, 3, 4, 5, 7", result.stdout)

    def test_empty(self):
        result = self.run_file(b"")
        self.assertEqual(result.returncode, 1)
        self.assertIn("전체 0행", result.stdout)
        self.assertIn("유효한 관측이 없습니다", result.stdout)

    def test_unreadable(self):
        for content in (None, b"\xff"):
            with self.subTest(content=content):
                result = self.run_file(content)
                self.assertEqual(result.returncode, 2)
                self.assertIn("입력 오류", result.stderr)
