
"""JSONL 저장소 및 데이터 안전성 자동 테스트."""

import unittest
import tempfile

from pathlib import Path
from types import GeneratorType
from unittest.mock import patch

from budget_app.models import Transaction, generate_id
from budget_app.repository import (
    JsonlStore,
    TransactionRepository,
    StorageError,
    DEFAULT_CATEGORIES,
    initialize_data,
)


class TestRepository(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp_dir.name)

        initialize_data(self.data_dir)

        self.repo = TransactionRepository(self.data_dir)

    def tearDown(self):
        self.temp_dir.cleanup()

    def make_transaction(
        self,
        date="2026-12-18",
        amount=15000,
    ):
        return Transaction(
            id=generate_id(),
            type="expense",
            date=date,
            amount=amount,
            category="food",
            memo="테스트 거래",
            tags=["test"],
        )

    def test_01_initialize_files(self):
        for filename in (
            "transactions.jsonl",
            "categories.jsonl",
            "budgets.jsonl",
            "recurring.jsonl",
        ):
            self.assertTrue(
                (self.data_dir / filename).exists()
            )

    def test_02_default_categories(self):
        store = JsonlStore(
            self.data_dir / "categories.jsonl"
        )

        names = [
            record["name"]
            for record in store.iter_records()
        ]

        self.assertEqual(
            names, list(DEFAULT_CATEGORIES)
        )

    def test_03_add_transaction(self):
        transaction = self.make_transaction()

        self.repo.add(transaction)

        self.assertEqual(
            self.repo.get(transaction.id),
            transaction,
        )

    def test_04_data_persistence(self):
        transaction = self.make_transaction()

        self.repo.add(transaction)

        new_repo = TransactionRepository(
            self.data_dir
        )

        self.assertEqual(
            new_repo.get(transaction.id),
            transaction,
        )

    def test_05_generator(self):
        result = self.repo.iter_transactions()

        self.assertIsInstance(
            result, GeneratorType
        )

        result.close()

    def test_06_latest_first(self):
        self.repo.add(
            self.make_transaction("2026-12-10")
        )

        self.repo.add(
            self.make_transaction("2026-12-18")
        )

        self.repo.add(
            self.make_transaction("2026-12-15")
        )

        dates = [
            transaction.date
            for transaction
            in self.repo.iter_transactions()
        ]

        self.assertEqual(
            dates,
            [
                "2026-12-18",
                "2026-12-15",
                "2026-12-10",
            ],
        )

    def test_07_duplicate_id(self):
        transaction = self.make_transaction()

        self.repo.add(transaction)

        with self.assertRaises(StorageError):
            self.repo.add(transaction)

    def test_08_update_transaction(self):
        transaction = self.make_transaction()

        self.repo.add(transaction)

        transaction.amount = 30000

        self.assertTrue(
            self.repo.update(transaction)
        )

        self.assertEqual(
            self.repo.get(transaction.id).amount,
            30000,
        )

    def test_09_update_missing_id(self):
        transaction = self.make_transaction()

        self.assertFalse(
            self.repo.update(transaction)
        )

    def test_10_delete_transaction(self):
        transaction = self.make_transaction()

        self.repo.add(transaction)

        self.assertTrue(
            self.repo.delete(transaction.id)
        )

        self.assertIsNone(
            self.repo.get(transaction.id)
        )

    def test_11_delete_missing_id(self):
        self.assertFalse(
            self.repo.delete("NOT-FOUND")
        )

    def test_12_corrupted_json(self):
        path = (
            self.data_dir / "transactions.jsonl"
        )

        path.write_text(
            "invalid json\n",
            encoding="utf-8",
        )

        with self.assertRaises(StorageError):
            list(self.repo.iter_transactions())

    def test_13_atomic_write_failure(self):
        transaction = self.make_transaction()

        self.repo.add(transaction)

        path = (
            self.data_dir / "transactions.jsonl"
        )

        original = path.read_bytes()

        transaction.amount = 99999

        from os import replace as real_replace

        def replace_for_test(src, dst, *args, **kwargs):
            if dst == path:
                raise OSError("테스트 저장 실패")
            return real_replace(src, dst, *args, **kwargs)

        with patch("budget_app.repository.os.replace", side_effect=replace_for_test):
            with self.assertRaisesRegex(OSError, "테스트 저장 실패"):
                self.repo.update(transaction)

        self.assertEqual(
            path.read_bytes(),
            original,
        )

        self.assertEqual(
            self.repo.get(transaction.id).amount,
            15000,
        )

    def test_14_temp_file_cleanup(self):
        transaction = self.make_transaction()

        with patch(
            "budget_app.repository.os.replace",
            side_effect=OSError("테스트 저장 실패"),
        ):
            with self.assertRaises(OSError):
                self.repo.add(transaction)

        self.assertEqual(
            list(self.data_dir.glob("*.tmp")),
            [],
        )

    def test_15_update_date_order(self):
        first = self.make_transaction(
            "2026-12-01"
        )

        second = self.make_transaction(
            "2026-12-10"
        )

        self.repo.add(first)
        self.repo.add(second)

        first.date = "2026-12-20"

        self.assertTrue(
            self.repo.update(first)
        )

        dates = [
            transaction.date
            for transaction
            in self.repo.iter_transactions()
        ]

        self.assertEqual(
            dates,
            ["2026-12-20", "2026-12-10"],
        )

    def test_16_streaming_lazy_read(self):
        transaction = self.make_transaction()
        self.repo.add(transaction)

        path = (
            self.data_dir / "transactions.jsonl"
        )

        with path.open(
            "a", encoding="utf-8"
        ) as file:
            file.write("invalid json\n")

        stream = self.repo.iter_transactions()

        try:
            self.assertEqual(
                next(stream), transaction
            )

            with self.assertRaises(StorageError):
                next(stream)
        finally:
            stream.close()


if __name__ == "__main__":
    unittest.main()
