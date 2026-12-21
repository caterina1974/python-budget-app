
"""카테고리 관리 서비스 자동 테스트."""

import tempfile
import unittest
from pathlib import Path

from budget_app.services import BudgetService
from budget_app.repository import DEFAULT_CATEGORIES
from budget_app.validators import ValidationError


class TestCategories(unittest.TestCase):

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.data_dir = Path(self.temp_dir.name) / "data"
        self.service = BudgetService(self.data_dir)

    def test_default_categories(self) -> None:
        """기본 카테고리 10개를 확인한다."""
        self.assertEqual(
            self.service.list_categories(),
            list(DEFAULT_CATEGORIES),
        )

    def test_add_category(self) -> None:
        """새로운 카테고리를 추가한다."""
        result = self.service.add_category("travel")

        self.assertEqual(result, "travel")
        self.assertIn(
            "travel",
            self.service.list_categories(),
        )
        self.assertEqual(
            len(self.service.list_categories()), 11
        )

    def test_duplicate_category(self) -> None:
        """중복 카테고리 등록을 차단한다."""
        with self.assertRaises(ValidationError):
            self.service.add_category("food")

        self.assertEqual(
            len(self.service.list_categories()), 10
        )

    def test_category_normalization(self) -> None:
        """공백 제거 및 소문자 변환을 확인한다."""
        result = self.service.add_category("  Travel  ")

        self.assertEqual(result, "travel")
        self.assertIn(
            "travel",
            self.service.list_categories(),
        )

    def test_empty_category(self) -> None:
        """빈 카테고리 이름을 차단한다."""
        with self.assertRaises(ValidationError):
            self.service.add_category("   ")

    def test_long_category(self) -> None:
        """30자를 초과하는 이름을 차단한다."""
        with self.assertRaises(ValidationError):
            self.service.add_category("a" * 31)

    def test_remove_category(self) -> None:
        """사용하지 않는 카테고리를 삭제한다."""
        self.service.add_category("travel")
        self.service.remove_category("travel")

        self.assertNotIn(
            "travel",
            self.service.list_categories(),
        )

    def test_remove_unknown_category(self) -> None:
        """존재하지 않는 카테고리 삭제를 차단한다."""
        with self.assertRaises(ValidationError):
            self.service.remove_category("unknown")

    def test_remove_category_in_use(self) -> None:
        """거래에서 사용 중인 카테고리를 보호한다."""
        transaction = self.service.add_transaction(
            date="2026-12-18",
            type="expense",
            category="food",
            amount=15000,
            memo="점심 식사",
        )

        with self.assertRaises(ValidationError):
            self.service.remove_category("food")

        self.assertIn(
            "food",
            self.service.list_categories(),
        )

        saved = self.service.repository.get(
            transaction.id
        )

        self.assertEqual(saved, transaction)

    def test_remove_last_category(self) -> None:
        """마지막 카테고리 삭제를 차단한다."""
        categories = self.service.list_categories()

        for category in categories[1:]:
            self.service.remove_category(category)

        with self.assertRaises(ValidationError):
            self.service.remove_category(categories[0])

        self.assertEqual(
            self.service.list_categories(),
            [categories[0]],
        )

    def test_category_add_persistence(self) -> None:
        """프로그램 재실행 후 추가 데이터가 유지된다."""
        self.service.add_category("travel")

        reopened = BudgetService(self.data_dir)

        self.assertIn(
            "travel",
            reopened.list_categories(),
        )

    def test_category_remove_persistence(self) -> None:
        """프로그램 재실행 후 삭제 상태가 유지된다."""
        self.service.remove_category("leisure")

        reopened = BudgetService(self.data_dir)

        self.assertNotIn(
            "leisure",
            reopened.list_categories(),
        )


if __name__ == "__main__":
    unittest.main()
