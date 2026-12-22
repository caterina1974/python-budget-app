"""가계부 서비스 계층."""

from pathlib import Path
from itertools import islice
from collections.abc import Iterator
from dataclasses import replace

from .models import (
    Transaction,
    generate_id,
    MonthlySummary,
    Budget,
)

from .repository import (
    JsonlStore,
    TransactionRepository,
    initialize_data,
)

from .validators import (
    ValidationError,
    validate_id,
    validate_category_name,
    validate_month,
    validate_date,
    validate_type,
    validate_amount,
    validate_category,
    validate_positive_int,
    validate_date_range,
    normalize_tags,
)
class BudgetService:
    """가계부의 주요 업무 기능을 처리한다."""

    def __init__(
        self,
        data_dir: Path = Path("data"),
    ) -> None:
        self.data_dir = Path(data_dir)

        initialize_data(self.data_dir)

        self.repository = TransactionRepository(
            self.data_dir
        )

        self.category_store = JsonlStore(
            self.data_dir / "categories.jsonl"
        )

        self.budget_store = JsonlStore(
            self.data_dir / "budgets.jsonl"
        )

    def list_categories(self) -> list[str]:
        """등록된 카테고리 목록을 반환한다."""
        return [
            record["name"]
            for record in self.category_store.iter_records()
        ]

    def add_transaction(
        self,
        date: str,
        type: str,
        category: str,
        amount: str | int,
        memo: str = "",
        tags: str | list[str] = "",
    ) -> Transaction:
        """입력값을 검증하고 거래를 저장한다."""

        transaction = Transaction(
            id=generate_id(),
            type=validate_type(type),
            date=validate_date(date),
            amount=validate_amount(amount),
            category=validate_category(
                category,
                self.list_categories(),
            ),
            memo=memo.strip(),
            tags=normalize_tags(tags),
        )

        self.repository.add(transaction)

        return transaction

    def list_transactions(
        self,
        limit: int = 10,
    ) -> Iterator[Transaction]:
        """최신순으로 지정된 개수만큼 반환한다."""

        limit = validate_positive_int(
            limit,
            "조회 개수",
        )

        stream = self.repository.iter_transactions()

        try:
            yield from islice(stream, limit)
        finally:
            stream.close()

    def search_transactions(
        self,
        start: str | None = None,
        end: str | None = None,
        category: str | None = None,
        type: str | None = None,
        q: str | None = None,
        tag: str | None = None,
    ) -> Iterator[Transaction]:
        """조건에 맞는 거래를 스트리밍 방식으로 검색한다."""

        start, end = validate_date_range(
            start, end
        )

        if category is not None:
            category = validate_category(
                category,
                self.list_categories(),
            )

        if type is not None:
            type = validate_type(type)

        if q is not None:
            q = q.strip().casefold()

        if tag is not None:
            tag = tag.strip().casefold()

        stream = self.repository.iter_transactions()

        try:
            for transaction in stream:

                if start and transaction.date < start:
                    continue

                if end and transaction.date > end:
                    continue

                if category and transaction.category != category:
                    continue

                if type and transaction.type != type:
                    continue

                if q and q not in transaction.memo.casefold():
                    continue

                if tag and not any(
                    tag == item.casefold()
                    for item in transaction.tags
                ):
                    continue

                yield transaction

        finally:
            stream.close()


    def update_transaction(
        self,
        transaction_id: str,
        date: str | None = None,
        type: str | None = None,
        category: str | None = None,
        amount: str | int | None = None,
        memo: str | None = None,
        tags: str | list[str] | None = None,
    ) -> Transaction:
        """지정한 거래의 일부 또는 전체 항목을 수정한다."""

        transaction_id = validate_id(
            transaction_id
        )

        current = self.repository.get(
            transaction_id
        )

        if current is None:
            raise ValidationError(
                f"존재하지 않는 거래 ID: {transaction_id}"
            )

        if all(
            value is None
            for value in (
                date, type, category,
                amount, memo, tags,
            )
        ):
            raise ValidationError(
                "수정할 항목을 하나 이상 입력하세요."
            )

        updated = replace(
            current,
            date=(
                validate_date(date)
                if date is not None
                else current.date
            ),
            type=(
                validate_type(type)
                if type is not None
                else current.type
            ),
            category=(
                validate_category(
                    category,
                    self.list_categories(),
                )
                if category is not None
                else current.category
            ),
            amount=(
                validate_amount(amount)
                if amount is not None
                else current.amount
            ),
            memo=(
                memo.strip()
                if memo is not None
                else current.memo
            ),
            tags=(
                normalize_tags(tags)
                if tags is not None
                else current.tags
            ),
        )

        if not self.repository.update(updated):
            raise ValidationError(
                "수정할 거래를 찾을 수 없습니다."
            )

        return updated

    def delete_transaction(
        self,
        transaction_id: str,
    ) -> None:
        """거래 ID를 기준으로 데이터를 삭제한다."""

        transaction_id = validate_id(
            transaction_id
        )

        if not self.repository.delete(
            transaction_id
        ):
            raise ValidationError(
                f"존재하지 않는 거래 ID: {transaction_id}"
            )


    def add_category(self, name: str) -> str:
        """새로운 카테고리를 등록한다."""

        name = validate_category_name(name)

        categories = self.list_categories()

        if name in categories:
            raise ValidationError(
                f"이미 등록된 카테고리입니다: {name}"
            )

        categories.append(name)

        self.category_store.write_all(
            {"name": category}
            for category in categories
        )

        return name

    def remove_category(self, name: str) -> None:
        """사용하지 않는 카테고리를 삭제한다."""

        name = validate_category_name(name)

        categories = self.list_categories()

        if name not in categories:
            raise ValidationError(
                f"존재하지 않는 카테고리입니다: {name}"
            )

        stream = self.repository.iter_transactions()

        try:
            for transaction in stream:
                if transaction.category == name:
                    raise ValidationError(
                        f"사용 중인 카테고리는 삭제할 수 없습니다: {name}"
                    )
        finally:
            stream.close()

        recurring_store = JsonlStore(
            self.data_dir / "recurring.jsonl"
        )

        recurring_stream = recurring_store.iter_records()

        try:
            for record in recurring_stream:
                if record["category"] == name:
                    raise ValidationError(
                        f"반복 거래에서 사용 중인 카테고리는 삭제할 수 없습니다: {name}"
                    )
        finally:
            recurring_stream.close()

        if len(categories) == 1:
            raise ValidationError(
                "마지막 카테고리는 삭제할 수 없습니다."
            )

        categories.remove(name)

        self.category_store.write_all(
            {"name": category}
            for category in categories
        )


    
    def monthly_summary(
        self, month: str
    ) -> MonthlySummary:
        """지정한 월의 수입과 지출을 집계한다."""

        month = validate_month(month)

        budget = self.get_budget(month)

        summary = MonthlySummary(
            month=month,
            budget_amount=(
                budget.amount
                if budget is not None
                else None
            ),
        )

        stream = self.repository.iter_transactions()

        try:
            for transaction in stream:

                if transaction.date[:7] != month:
                    continue

                summary.transaction_count += 1

                if transaction.type == "income":
                    summary.total_income += transaction.amount

                elif transaction.type == "expense":
                    summary.total_expense += transaction.amount

                    category = transaction.category

                    summary.category_expenses[category] = (
                        summary.category_expenses.get(
                            category, 0
                        )
                        + transaction.amount
                    )

        finally:
            stream.close()

        return summary


    def set_budget(
        self,
        month: str,
        amount: str | int,
    ) -> Budget:
        """지정한 월의 예산을 설정하거나 변경한다."""

        month = validate_month(month)
        amount = validate_amount(amount)

        budget = Budget(
            month=month,
            amount=amount,
        )

        def records() -> Iterator[dict]:
            for record in self.budget_store.iter_records():
                if record["month"] != month:
                    yield record

            yield budget.to_dict()

        self.budget_store.write_all(records())

        return budget

    def get_budget(
        self, month: str
    ) -> Budget | None:
        """지정한 월의 예산을 조회한다."""

        month = validate_month(month)

        stream = self.budget_store.iter_records()

        try:
            for record in stream:
                if record["month"] == month:
                    return Budget.from_dict(record)

        finally:
            stream.close()

        return None

