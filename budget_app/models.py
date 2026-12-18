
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
