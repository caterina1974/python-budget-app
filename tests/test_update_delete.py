
"""거래 수정 및 삭제 기능 자동 테스트."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from budget_app.services import BudgetService
from budget_app.validators import ValidationError


class TestUpdateDelete(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.data_dir = Path(self.temp_dir.name)
        self.service = BudgetService(self.data_dir)

        self.transaction = self.service.add_transaction(
            date="2026-12-18",
            type="expense",
            category="food",
            amount=15000,
            memo="점심 식사",
            tags="meal,lunch",
        )

        self.transaction_id = self.transaction.id

    def test_01_update_amount(self):
        updated = self.service.update_transaction(
            self.transaction_id,
            amount=18000,
        )

        self.assertEqual(updated.amount, 18000)
        self.assertEqual(updated.id, self.transaction_id)

    def test_02_update_memo_and_tags(self):
        updated = self.service.update_transaction(
            self.transaction_id,
            memo="점심 식사 및 커피",
            tags="meal,coffee",
        )

        self.assertEqual(
            updated.memo, "점심 식사 및 커피"
        )
        self.assertEqual(
            updated.tags, ["meal", "coffee"]
        )

    def test_03_preserve_other_fields(self):
        updated = self.service.update_transaction(
            self.transaction_id,
            amount=18000,
        )

        self.assertEqual(updated.date, "2026-12-18")
        self.assertEqual(updated.type, "expense")
        self.assertEqual(updated.category, "food")
        self.assertEqual(updated.memo, "점심 식사")
        self.assertEqual(updated.tags, ["meal", "lunch"])

    def test_04_invalid_amount(self):
        with self.assertRaises(ValidationError):
            self.service.update_transaction(
                self.transaction_id,
                amount=-5000,
            )

        saved = self.service.repository.get(
            self.transaction_id
        )

        self.assertEqual(saved.amount, 15000)

    def test_05_invalid_category(self):
        with self.assertRaises(ValidationError):
            self.service.update_transaction(
                self.transaction_id,
                category="unknown-category",
            )

    def test_06_update_unknown_id(self):
        with self.assertRaises(ValidationError):
            self.service.update_transaction(
                "NOT-FOUND",
                amount=10000,
            )

    def test_07_update_without_fields(self):
        with self.assertRaises(ValidationError):
            self.service.update_transaction(
                self.transaction_id
            )

    def test_08_update_persistence(self):
        self.service.update_transaction(
            self.transaction_id,
            amount=18000,
        )

        reopened = BudgetService(self.data_dir)

        saved = reopened.repository.get(
            self.transaction_id
        )

        self.assertEqual(saved.amount, 18000)

    def test_09_delete_transaction(self):
        other = self.service.add_transaction(
            date="2026-12-17",
            type="income",
            category="salary",
            amount=3000000,
        )

        self.service.delete_transaction(
            self.transaction_id
        )

        reopened = BudgetService(self.data_dir)

        self.assertIsNone(
            reopened.repository.get(self.transaction_id)
        )

        self.assertIsNotNone(
            reopened.repository.get(other.id)
        )

        self.assertEqual(
            len(list(reopened.list_transactions())),
            1,
        )

    def test_10_delete_unknown_id(self):
        with self.assertRaises(ValidationError):
            self.service.delete_transaction(
                "NOT-FOUND"
            )


if __name__ == "__main__":
    unittest.main()
