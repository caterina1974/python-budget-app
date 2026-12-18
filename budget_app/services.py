
"""가계부 서비스 계층."""

from pathlib import Path
from itertools import islice
from collections.abc import Iterator

from .models import Transaction, generate_id
from .repository import (
    JsonlStore,
    TransactionRepository,
    initialize_data,
)
from .validators import (
    validate_date,
    validate_type,
    validate_amount,
    validate_category,
    validate_positive_int,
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
        """최신순으로 지정된 개수만큼 거래를 반환한다."""

        limit = validate_positive_int(
            limit,
            "조회 개수",
        )

        stream = self.repository.iter_transactions()

        try:
            yield from islice(stream, limit)
        finally:
            stream.close()
