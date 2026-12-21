
"""카테고리 관리 CLI 자동 테스트."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from budget_app.services import BudgetService


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class TestCliCategories(unittest.TestCase):

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.data_dir = Path(self.temp_dir.name) / "data"
        self.service = BudgetService(self.data_dir)

    def run_cli(
        self, *args: str
    ) -> subprocess.CompletedProcess[str]:
        """독립적인 CLI 프로세스를 실행한다."""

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

    def test_category_help(self) -> None:
        """카테고리 도움말을 확인한다."""

        result = self.run_cli(
            "category", "-help"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("list", result.stdout)
        self.assertIn("add", result.stdout)
        self.assertIn("remove", result.stdout)

    def test_category_list(self) -> None:
        """기본 카테고리 목록을 조회한다."""

        result = self.run_cli(
            "category", "list"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("food", result.stdout)
        self.assertIn("salary", result.stdout)
        self.assertIn("총 10개", result.stdout)

    def test_category_add(self) -> None:
        """CLI에서 카테고리를 추가한다."""

        result = self.run_cli(
            "category", "add", "-name", "travel"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn(
            "[카테고리 추가 완료]",
            result.stdout,
        )

        reopened = BudgetService(self.data_dir)

        self.assertIn(
            "travel",
            reopened.list_categories(),
        )

    def test_category_duplicate(self) -> None:
        """중복 카테고리 등록을 차단한다."""

        result = self.run_cli(
            "category", "add", "-name", "food"
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn(
            "이미 등록된 카테고리",
            result.stderr,
        )
        self.assertNotIn(
            "Traceback", result.stderr
        )

    def test_category_remove(self) -> None:
        """CLI에서 카테고리를 삭제한다."""

        self.service.add_category("travel")

        result = self.run_cli(
            "category", "remove", "-name", "travel"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn(
            "[카테고리 삭제 완료]",
            result.stdout,
        )

        reopened = BudgetService(self.data_dir)

        self.assertNotIn(
            "travel",
            reopened.list_categories(),
        )

    def test_category_remove_in_use(self) -> None:
        """사용 중인 카테고리 삭제를 차단한다."""

        transaction = self.service.add_transaction(
            date="2026-12-18",
            type="expense",
            category="food",
            amount=15000,
            memo="점심 식사",
        )

        result = self.run_cli(
            "category", "remove", "-name", "food"
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn(
            "사용 중인 카테고리",
            result.stderr,
        )
        self.assertNotIn(
            "Traceback", result.stderr
        )

        reopened = BudgetService(self.data_dir)

        self.assertIn(
            "food",
            reopened.list_categories(),
        )

        self.assertEqual(
            reopened.repository.get(transaction.id),
            transaction,
        )

    def test_category_remove_unknown(self) -> None:
        """미등록 카테고리 삭제를 차단한다."""

        result = self.run_cli(
            "category", "remove", "-name", "unknown"
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn(
            "존재하지 않는 카테고리",
            result.stderr,
        )
        self.assertNotIn(
            "Traceback", result.stderr
        )

    def test_category_double_dash(self) -> None:
        """이중 하이픈 옵션도 지원하는지 확인한다."""

        result = self.run_cli(
            "category", "add", "--name", "travel"
        )

        self.assertEqual(result.returncode, 0)

        reopened = BudgetService(self.data_dir)

        self.assertIn(
            "travel",
            reopened.list_categories(),
        )


if __name__ == "__main__":
    unittest.main()
