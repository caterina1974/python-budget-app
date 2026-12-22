
import unittest
from contextlib import redirect_stdout
from io import StringIO

from budget_app.formatters import (
    display_width,
    pad,
    wrap_display,
    print_transactions,
)
from budget_app.models import Transaction


class TestFormatters(unittest.TestCase):

    def make_transaction(self, **changes):
        values = {
            "id": "TX-TEST",
            "date": "2026-12-22",
            "type": "expense",
            "amount": 18000,
            "category": "food",
            "memo": "점심 식사",
            "tags": ["meal"],
        }
        values.update(changes)
        return Transaction(**values)

    def capture(self, transactions):
        output = StringIO()
        with redirect_stdout(output):
            count = print_transactions(transactions)
        return count, output.getvalue()

    def test_english_width(self):
        self.assertEqual(display_width("food"), 4)

    def test_korean_width(self):
        self.assertEqual(display_width("식비"), 4)
        self.assertEqual(display_width("식비food"), 8)

    def test_padding(self):
        self.assertEqual(display_width(pad("식비", 10)), 10)

    def test_wrap_preserves_text(self):
        value = "한글카테고리" * 5
        lines = wrap_display(value, 20)
        self.assertEqual("".join(lines), value)
        self.assertTrue(
            all(display_width(line) <= 20 for line in lines)
        )

    def test_recurring_id(self):
        identifier = "TX-REC-" + "a" * 32 + "-2026-12"
        count, output = self.capture([
            self.make_transaction(id=identifier)
        ])
        self.assertEqual(count, 1)
        self.assertIn(identifier, output)

    def test_long_row_alignment(self):
        count, output = self.capture([
            self.make_transaction(
                category="한글카테고리" * 5,
                amount=123456789012345678,
                memo="긴 메모 테스트입니다. " * 5,
            )
        ])
        self.assertEqual(count, 1)
        lines = output.splitlines()
        width = display_width(lines[1])
        for line in lines[:-1]:
            self.assertEqual(display_width(line), width)

    def test_empty_transactions(self):
        count, output = self.capture([])
        self.assertEqual(count, 0)
        self.assertIn("조회할 거래 데이터가 없습니다", output)

    def test_generator_output(self):
        transactions = (
            self.make_transaction(id=f"TX-{i}")
            for i in range(3)
        )
        count, output = self.capture(transactions)
        self.assertEqual(count, 3)
        self.assertIn("총 3건", output)


if __name__ == "__main__":
    unittest.main()
