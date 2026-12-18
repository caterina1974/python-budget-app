
"""CLI 거래 수정 및 삭제 자동 테스트."""

import subprocess
import sys
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from budget_app.services import BudgetService


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class TestCliUpdateDelete(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.data_dir = Path(self.temp_dir.name)
        self.service = BudgetService(self.data_dir)

        transaction = self.service.add_transaction(
            date="2026-12-18",
            type="expense",
            category="food",
            amount=15000,
            memo="점심 식사",
            tags="meal,lunch",
        )

        self.transaction_id = transaction.id

    def run_cli(self, *args):
        return subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                "-m",
                "budget_app",
                "-data-dir",
                str(self.data_dir),
                *args,
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
        )

    def test_01_update_help(self):
        result = self.run_cli("update", "-help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("-id", result.stdout)
        self.assertIn("-amount", result.stdout)

    def test_02_update_success(self):
        result = self.run_cli(
            "update",
            "-id",
            self.transaction_id,
            "-amount",
            "18000",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("수정 완료", result.stdout)

        saved = self.service.repository.get(
            self.transaction_id
        )

        self.assertEqual(saved.amount, 18000)

    def test_03_update_invalid_amount(self):
        result = self.run_cli(
            "update",
            "-id",
            self.transaction_id,
            "-amount",
            "-5000",
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("[오류]", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

        saved = self.service.repository.get(
            self.transaction_id
        )

        self.assertEqual(saved.amount, 15000)

    def test_04_update_unknown_id(self):
        result = self.run_cli(
            "update",
            "-id",
            "NOT-FOUND",
            "-amount",
            "10000",
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn(
            "존재하지 않는 거래 ID",
            result.stderr,
        )

    def test_05_delete_success(self):
        result = self.run_cli(
            "delete",
            "-id",
            self.transaction_id,
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("삭제 완료", result.stdout)

        self.assertIsNone(
            self.service.repository.get(
                self.transaction_id
            )
        )

    def test_06_delete_unknown_id(self):
        result = self.run_cli(
            "delete",
            "-id",
            "NOT-FOUND",
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("[오류]", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_07_delete_missing_id(self):
        result = self.run_cli("delete")

        self.assertEqual(result.returncode, 2)
        self.assertIn("[오류]", result.stderr)

    def test_08_double_dash_options(self):
        result = self.run_cli(
            "update",
            "--id",
            self.transaction_id,
            "--amount",
            "20000",
        )

        self.assertEqual(result.returncode, 0)

        saved = self.service.repository.get(
            self.transaction_id
        )

        self.assertEqual(saved.amount, 20000)


if __name__ == "__main__":
    unittest.main()
