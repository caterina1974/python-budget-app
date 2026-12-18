
"""거래 서비스 및 검색 기능 자동 테스트."""

import tempfile
import unittest

from pathlib import Path
from types import GeneratorType

from budget_app.services import BudgetService
from budget_app.validators import ValidationError


class TestServices(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.service = BudgetService(
            Path(self.temp_dir.name)
        )

        self.service.add_transaction(
            "2026-12-18",
            "expense",
            "food",
            15000,
            "점심 식사",
            "meal,lunch",
        )

        self.service.add_transaction(
            "2026-12-18",
            "expense",
            "transport",
            5000,
            "버스 교통비",
            "bus,transport",
        )

        self.service.add_transaction(
            "2026-12-17",
            "income",
            "salary",
            3000000,
            "월급",
            "salary",
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_01_add_transaction(self):
        transaction = self.service.add_transaction(
            "2026-12-19",
            "expense",
            "shopping",
            20000,
            "쇼핑",
            "shopping",
        )

        self.assertEqual(transaction.amount, 20000)
        self.assertTrue(transaction.id.startswith("TX-"))

    def test_02_list_limit(self):
        results = list(
            self.service.list_transactions(2)
        )

        self.assertEqual(len(results), 2)

    def test_03_list_latest_first(self):
        results = list(
            self.service.list_transactions()
        )

        dates = [
            transaction.date
            for transaction in results
        ]

        self.assertEqual(
            dates,
            sorted(dates, reverse=True),
        )

    def test_04_search_category(self):
        results = list(
            self.service.search_transactions(
                category="food"
            )
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].amount, 15000)

    def test_05_search_expense(self):
        results = list(
            self.service.search_transactions(
                type="expense"
            )
        )

        self.assertEqual(len(results), 2)

    def test_06_search_income(self):
        results = list(
            self.service.search_transactions(
                type="income"
            )
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].amount, 3000000)

    def test_07_search_date_range(self):
        results = list(
            self.service.search_transactions(
                start="2026-12-18",
                end="2026-12-18",
            )
        )

        self.assertEqual(len(results), 2)

    def test_08_search_memo(self):
        results = list(
            self.service.search_transactions(
                q="점심"
            )
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].memo, "점심 식사")

    def test_09_search_tag(self):
        results = list(
            self.service.search_transactions(
                tag="bus"
            )
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0].category, "transport"
        )

    def test_10_search_combined(self):
        results = list(
            self.service.search_transactions(
                start="2026-12-01",
                end="2026-12-31",
                category="food",
                type="expense",
                q="점심",
                tag="meal",
            )
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].amount, 15000)

    def test_11_search_no_results(self):
        results = list(
            self.service.search_transactions(
                q="해외여행"
            )
        )

        self.assertEqual(results, [])

    def test_12_invalid_date_range(self):
        with self.assertRaises(ValidationError):
            list(
                self.service.search_transactions(
                    start="2026-12-31",
                    end="2026-12-01",
                )
            )

    def test_13_invalid_category(self):
        with self.assertRaises(ValidationError):
            list(
                self.service.search_transactions(
                    category="unknown"
                )
            )

    def test_14_invalid_type(self):
        with self.assertRaises(ValidationError):
            list(
                self.service.search_transactions(
                    type="unknown"
                )
            )

    def test_15_search_generator(self):
        stream = self.service.search_transactions()

        try:
            self.assertIsInstance(
                stream, GeneratorType
            )
        finally:
            stream.close()

    def test_16_search_latest_first(self):
        results = list(
            self.service.search_transactions()
        )

        dates = [
            transaction.date
            for transaction in results
        ]

        self.assertEqual(
            dates,
            sorted(dates, reverse=True),
        )

    def test_17_case_insensitive_tag(self):
        results = list(
            self.service.search_transactions(
                tag="MEAL"
            )
        )

        self.assertEqual(len(results), 1)

    def test_18_exact_tag_match(self):
        results = list(
            self.service.search_transactions(
                tag="mea"
            )
        )

        self.assertEqual(results, [])


if __name__ == "__main__":
    unittest.main()
