
"""가계부 프로그램의 데이터 모델."""

from dataclasses import asdict, dataclass, field
from typing import Any
from uuid import uuid4


def generate_id(prefix: str = "TX") -> str:
    """고유한 데이터 ID를 생성한다."""
    return f"{prefix}-{uuid4().hex}"


@dataclass
class Transaction:
    """수입 및 지출 거래 데이터."""

    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """거래 객체를 딕셔너리로 변환한다."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Transaction":
        """딕셔너리에서 거래 객체를 복원한다."""
        return cls(**data)


@dataclass
class Category:
    """카테고리 데이터."""

    name: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Category":
        return cls(**data)


@dataclass
class Budget:
    """월별 예산 데이터."""

    month: str
    amount: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Budget":
        return cls(**data)


@dataclass
class RecurringTransaction:
    """매월 반복되는 거래 데이터."""

    id: str
    type: str
    day: int
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(
        cls, data: dict[str, Any]
    ) -> "RecurringTransaction":
        return cls(**data)



@dataclass
class MonthlySummary:
    """월별 수입, 지출 및 예산 집계 결과."""

    month: str
    total_income: int = 0
    total_expense: int = 0
    transaction_count: int = 0

    category_expenses: dict[str, int] = field(
        default_factory=dict
    )

    budget_amount: int | None = None

    @property
    def balance(self) -> int:
        """총수입에서 총지출을 뺀 잔액."""
        return self.total_income - self.total_expense

    @property
    def budget_usage(self) -> float | None:
        """설정된 예산 대비 지출 비율."""
        if self.budget_amount is None:
            return None

        return (
            self.total_expense
            / self.budget_amount
            * 100
        )

    @property
    def remaining_budget(self) -> int | None:
        """예산에서 지출을 뺀 남은 금액."""
        if self.budget_amount is None:
            return None

        return self.budget_amount - self.total_expense

    @property
    def is_over_budget(self) -> bool:
        """예산 초과 여부를 반환한다."""
        if self.budget_amount is None:
            return False

        return self.total_expense > self.budget_amount

    def top_categories(
        self, limit: int = 3
    ) -> list[tuple[str, int]]:
        """지출 금액이 큰 카테고리부터 반환한다."""

        return sorted(
            self.category_expenses.items(),
            key=lambda item: (-item[1], item[0]),
        )[:limit]
