
"""입력 검증 기능 자동 테스트."""

import unittest

from budget_app.validators import (
    ValidationError,
    validate_date,
    validate_month,
    validate_amount,
    validate_type,
    validate_category,
    validate_date_range,
    validate_day,
    validate_id,
    normalize_tags,
)


class TestValidators(unittest.TestCase):

    def test_01_valid_date(self):
        self.assertEqual(
            validate_date("2026-12-18"), "2026-12-18"
        )

    def test_02_invalid_date(self):
        with self.assertRaises(ValidationError):
            validate_date("2026-13-40")

    def test_03_nonexistent_date(self):
        with self.assertRaises(ValidationError):
            validate_date("2026-02-30")

    def test_04_valid_month(self):
        self.assertEqual(
            validate_month("2026-12"), "2026-12"
        )

    def test_05_invalid_month(self):
        with self.assertRaises(ValidationError):
            validate_month("2026-15")

    def test_06_valid_amount(self):
        self.assertEqual(validate_amount("15000"), 15000)

    def test_07_negative_amount(self):
        with self.assertRaises(ValidationError):
            validate_amount("-15000")

    def test_08_zero_amount(self):
        with self.assertRaises(ValidationError):
            validate_amount("0")

    def test_09_text_amount(self):
        with self.assertRaises(ValidationError):
            validate_amount("abc")

    def test_10_valid_type(self):
        self.assertEqual(validate_type("expense"), "expense")

    def test_11_invalid_type(self):
        with self.assertRaises(ValidationError):
            validate_type("payment")

    def test_12_valid_category(self):
        self.assertEqual(
            validate_category("food", ["food", "transport"]),
            "food",
        )

    def test_13_unknown_category(self):
        with self.assertRaises(ValidationError):
            validate_category("unknown", ["food"])

    def test_14_invalid_date_range(self):
        with self.assertRaises(ValidationError):
            validate_date_range("2026-12-31", "2026-12-01")

    def test_15_invalid_recurring_day(self):
        with self.assertRaises(ValidationError):
            validate_day(32)

    def test_16_empty_id(self):
        with self.assertRaises(ValidationError):
            validate_id("")

    def test_17_normalize_tags(self):
        self.assertEqual(
            normalize_tags("meal, lunch, meal"),
            ["meal", "lunch"],
        )


if __name__ == "__main__":
    unittest.main()
