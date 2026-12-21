
"""월별 요약 및 예산 관리 서비스 자동 테스트."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from budget_app.services import BudgetService
from budget_app.validators import ValidationError


class TestSummaryBudget(unittest.TestCase):

    def setUp(self) -> None:
        """테스트마다 독립적인 임시 저장소를 생성한다."""

        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.data_dir = Path(self.temp_dir.name) / "data"

        self.service = BudgetService(self.data_dir)

        self.service.add_transaction(
            date="2026-12-17",
            type="income",
            category="salary",
            amount=3000000,
            memo="월급",
        )

        self.service.add_transaction(
            date="2026-12-18",
            type="expense",
            category="food",
            amount=18000,
            memo="점심 식사",
        )

        self.service.add_transaction(
            date="2026-12-18",
            type="expense",
            category="transport",
            amount=5000,
            memo="버스 교통비",
        )

    def test_01_monthly_income(self) -> None:
        """월별 총수입을 정확하게 계산한다."""

        summary = self.service.monthly_summary("2026-12")

        self.assertEqual(summary.total_income, 3000000)

    def test_02_monthly_expense(self) -> None:
        """월별 총지출을 정확하게 계산한다."""

        summary = self.service.monthly_summary("2026-12")

        self.assertEqual(summary.total_expense, 23000)

    def test_03_monthly_balance(self) -> None:
        """수입에서 지출을 차감하여 잔액을 계산한다."""

        summary = self.service.monthly_summary("2026-12")

        self.assertEqual(summary.balance, 2977000)

    def test_04_transaction_count(self) -> None:
        """해당 월의 거래 건수를 확인한다."""

        summary = self.service.monthly_summary("2026-12")

        self.assertEqual(summary.transaction_count, 3)

    def test_05_category_expenses(self) -> None:
        """카테고리별 지출만 집계한다."""

        summary = self.service.monthly_summary("2026-12")

        self.assertEqual(
            summary.category_expenses,
            {
                "food": 18000,
                "transport": 5000,
            },
        )

        self.assertNotIn(
            "salary",
            summary.category_expenses,
        )

    def test_06_top_categories(self) -> None:
        """지출 금액이 큰 순서대로 상위 N개를 조회한다."""

        summary = self.service.monthly_summary("2026-12")

        self.assertEqual(
            summary.top_categories(3),
            [
                ("food", 18000),
                ("transport", 5000),
            ],
        )

        self.assertEqual(
            summary.top_categories(1),
            [("food", 18000)],
        )

    def test_07_month_filter(self) -> None:
        """다른 월의 거래는 집계에서 제외한다."""

        self.service.add_transaction(
            date="2026-11-20",
            type="expense",
            category="food",
            amount=10000,
        )

        summary = self.service.monthly_summary("2026-12")

        self.assertEqual(summary.total_expense, 23000)
        self.assertEqual(summary.transaction_count, 3)

    def test_08_empty_month(self) -> None:
        """거래가 없는 월은 0으로 집계한다."""

        summary = self.service.monthly_summary("2026-10")

        self.assertEqual(summary.total_income, 0)
        self.assertEqual(summary.total_expense, 0)
        self.assertEqual(summary.balance, 0)
        self.assertEqual(summary.transaction_count, 0)
        self.assertEqual(summary.category_expenses, {})

    def test_09_invalid_month(self) -> None:
        """잘못된 월 입력을 차단한다."""

        for month in ("2026-13", "2026-00", "abc"):
            with self.subTest(month=month):
                with self.assertRaises(ValidationError):
                    self.service.monthly_summary(month)

    def test_10_set_get_budget(self) -> None:
        """월별 예산을 설정하고 조회한다."""

        budget = self.service.set_budget(
            "2026-12",
            30000,
        )

        self.assertEqual(budget.amount, 30000)

        saved = self.service.get_budget("2026-12")

        self.assertIsNotNone(saved)
        self.assertEqual(saved.amount, 30000)

    def test_11_update_budget(self) -> None:
        """기존 예산을 변경하며 중복 저장을 방지한다."""

        self.service.set_budget("2026-12", 30000)
        self.service.set_budget("2026-12", 20000)

        saved = self.service.get_budget("2026-12")

        self.assertIsNotNone(saved)
        self.assertEqual(saved.amount, 20000)

        records = list(
            self.service.budget_store.iter_records()
        )

        self.assertEqual(len(records), 1)

    def test_12_budget_persistence(self) -> None:
        """서비스 재생성 후에도 예산이 유지된다."""

        self.service.set_budget("2026-12", 30000)

        new_service = BudgetService(self.data_dir)

        saved = new_service.get_budget("2026-12")

        self.assertIsNotNone(saved)
        self.assertEqual(saved.amount, 30000)

    def test_13_missing_budget(self) -> None:
        """예산이 없는 경우 None을 반환한다."""

        self.assertIsNone(
            self.service.get_budget("2026-12")
        )

        summary = self.service.monthly_summary("2026-12")

        self.assertIsNone(summary.budget_amount)
        self.assertIsNone(summary.budget_usage)
        self.assertIsNone(summary.remaining_budget)
        self.assertFalse(summary.is_over_budget)

    def test_14_invalid_budget_amount(self) -> None:
        """잘못된 금액을 차단하고 기존 예산을 보호한다."""

        self.service.set_budget("2026-12", 20000)

        for amount in (0, -10000, "abc", "1.5"):
            with self.subTest(amount=amount):
                with self.assertRaises(ValidationError):
                    self.service.set_budget(
                        "2026-12",
                        amount,
                    )

        saved = self.service.get_budget("2026-12")

        self.assertIsNotNone(saved)
        self.assertEqual(saved.amount, 20000)

    def test_15_budget_usage(self) -> None:
        """예산 사용률과 초과 금액을 계산한다."""

        self.service.set_budget("2026-12", 20000)

        summary = self.service.monthly_summary("2026-12")

        self.assertAlmostEqual(
            summary.budget_usage,
            115.0,
        )

        self.assertEqual(summary.remaining_budget, -3000)
        self.assertTrue(summary.is_over_budget)

    def test_16_budget_boundary(self) -> None:
        """정상 지출과 예산 100% 사용을 검증한다."""

        self.service.set_budget("2026-12", 30000)

        summary = self.service.monthly_summary("2026-12")

        self.assertAlmostEqual(
            summary.budget_usage,
            76.6666666667,
        )

        self.assertEqual(summary.remaining_budget, 7000)
        self.assertFalse(summary.is_over_budget)

        self.service.set_budget("2026-12", 23000)

        summary = self.service.monthly_summary("2026-12")

        self.assertAlmostEqual(
            summary.budget_usage,
            100.0,
        )

        self.assertEqual(summary.remaining_budget, 0)
        self.assertFalse(summary.is_over_budget)


if __name__ == "__main__":
    unittest.main()
