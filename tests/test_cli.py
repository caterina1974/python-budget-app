
"""CLI 명령어 및 예외 처리 자동 테스트."""

import subprocess
import sys
import tempfile
import unittest

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestCLI(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp_dir.name) / "data"

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_cli(self, *args, input_text=None):
        return subprocess.run(
            [
                sys.executable,
                "-X", "utf8",
                "-m", "budget_app",
                "-data-dir", str(self.data_dir),
                *args,
            ],
            input=input_text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=PROJECT_ROOT,
            timeout=15,
        )

    def add_sample(self):
        return self.run_cli(
            "add",
            input_text=(
                "2026-12-18\n"
                "expense\n"
                "food\n"
                "15000\n"
                "점심 식사\n"
                "meal,lunch\n"
            ),
        )

    def test_data_dir_after_command(self):
        target = Path(self.temp_dir.name) / "custom"
        result = self.run_cli("list", "-data-dir", str(target))
        self.assertEqual(result.returncode, 0)
        self.assertTrue((target / "transactions.jsonl").is_file())
        self.assertFalse(self.data_dir.exists())

    def test_data_dir_after_nested_command(self):
        target = Path(self.temp_dir.name) / "custom"
        result = self.run_cli(
            "budget", "get", "-month", "2026-12",
            "-data-dir", str(target),
        )
        self.assertEqual(result.returncode, 0)
        self.assertTrue((target / "budgets.jsonl").is_file())
        self.assertFalse(self.data_dir.exists())

    def test_data_dir_before_command(self):
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0)
        self.assertTrue((self.data_dir / "transactions.jsonl").is_file())

    def test_01_main_help(self):
        result = self.run_cli("-help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("add", result.stdout)
        self.assertIn("list", result.stdout)

    def test_02_add_help(self):
        result = self.run_cli("add", "-help")
        self.assertEqual(result.returncode, 0)

    def test_03_list_help(self):
        result = self.run_cli("list", "-help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("-limit", result.stdout)

    def test_04_add_transaction(self):
        result = self.add_sample()
        self.assertEqual(result.returncode, 0)
        self.assertIn("[저장 완료]", result.stdout)
        self.assertIn("TX-", result.stdout)

    def test_05_list_transaction(self):
        self.assertEqual(
            self.add_sample().returncode, 0
        )

        result = self.run_cli("list", "-limit", "10")

        self.assertEqual(result.returncode, 0)
        self.assertIn("15,000원", result.stdout)
        self.assertIn("점심 식사", result.stdout)
        self.assertIn("총 1건", result.stdout)

    def test_06_empty_list(self):
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0)
        self.assertIn("데이터가 없습니다", result.stdout)

    def test_07_zero_limit(self):
        result = self.run_cli("list", "-limit", "0")

        self.assertEqual(result.returncode, 2)
        self.assertIn("[오류]", result.stderr)
        self.assertIn("[힌트]", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_08_negative_limit(self):
        result = self.run_cli("list", "-limit", "-1")

        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)

    def test_09_invalid_command(self):
        result = self.run_cli("unknown")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("[오류]", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_10_invalid_amount(self):
        result = self.run_cli(
            "add",
            input_text=(
                "2026-12-18\n"
                "expense\n"
                "food\n"
                "-15000\n"
                "테스트\n"
                "\n"
            ),
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("[오류]", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

        listing = self.run_cli("list")
        self.assertIn(
            "데이터가 없습니다",
            listing.stdout,
        )

    def test_11_custom_data_directory(self):
        result = self.add_sample()

        self.assertEqual(result.returncode, 0)

        self.assertTrue(
            (self.data_dir / "transactions.jsonl").exists()
        )

    def test_12_double_dash_option(self):
        result = self.run_cli("list", "--limit", "5")
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
