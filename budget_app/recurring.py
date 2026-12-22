import calendar
from pathlib import Path

from .models import RecurringTransaction, Transaction, generate_id
from .repository import JsonlStore
from .services import BudgetService
from .validators import (
    ValidationError,
    validate_type,
    validate_day,
    validate_amount,
    validate_category,
    validate_month,
    validate_id,
    normalize_tags,
)


class RecurringManager:
    def __init__(self, service: BudgetService) -> None:
        self.service = service
        self.store = JsonlStore(
            Path(service.data_dir) / "recurring.jsonl"
        )

    def add_recurring(
        self,
        type: str,
        day: str | int,
        amount: str | int,
        category: str,
        memo: str = "",
        tags: str | list[str] = "",
    ) -> RecurringTransaction:
        rule = RecurringTransaction(
            id=generate_id("REC"),
            type=validate_type(type),
            day=validate_day(day),
            amount=validate_amount(amount),
            category=validate_category(
                category,
                self.service.list_categories(),
            ),
            memo=memo.strip(),
            tags=normalize_tags(tags),
        )

        def records():
            yield from self.store.iter_records()
            yield rule.to_dict()

        self.store.write_all(records())
        return rule

    def list_recurring(self) -> list[RecurringTransaction]:
        return [
            RecurringTransaction.from_dict(record)
            for record in self.store.iter_records()
        ]

    def remove_recurring(self, recurring_id: str) -> None:
        recurring_id = validate_id(recurring_id)
        rules = self.list_recurring()

        if not any(rule.id == recurring_id for rule in rules):
            raise ValidationError(
                f"반복 거래를 찾을 수 없습니다: {recurring_id}"
            )

        self.store.write_all(
            rule.to_dict()
            for rule in rules
            if rule.id != recurring_id
        )

    def apply_recurring(
        self,
        month: str,
    ) -> tuple[int, int]:
        month = validate_month(month)
        year, month_number = map(int, month.split("-"))
        last_day = calendar.monthrange(year, month_number)[1]

        created = 0
        skipped = 0

        for rule in self.list_recurring():
            transaction_id = f"TX-{rule.id}-{month}"

            if self.service.repository.get(transaction_id) is not None:
                skipped += 1
                continue

            day = min(rule.day, last_day)

            transaction = Transaction(
                id=transaction_id,
                date=f"{month}-{day:02d}",
                type=rule.type,
                amount=rule.amount,
                category=validate_category(
                    rule.category,
                    self.service.list_categories(),
                ),
                memo=rule.memo,
                tags=list(rule.tags),
            )

            self.service.repository.add(transaction)
            created += 1

        return created, skipped
