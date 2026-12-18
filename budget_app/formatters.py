
"""콘솔 출력 포맷 관리 모듈."""

import unicodedata

from collections.abc import Iterable

from .models import Transaction


def display_width(value: str) -> int:
    """한글을 포함한 문자열의 화면 표시 너비를 계산한다."""
    return sum(
        0 if unicodedata.combining(char)
        else 2 if unicodedata.east_asian_width(char) in ("W", "F")
        else 1
        for char in value
    )


def pad(value: str, width: int) -> str:
    """화면 표시 너비에 맞춰 공백을 추가한다."""
    return value + " " * max(
        0, width - display_width(value)
    )


def format_money(amount: int) -> str:
    """금액에 천 단위 쉼표를 추가한다."""
    return f"{amount:,}원"


def print_transactions(
    transactions: Iterable[Transaction],
) -> int:
    """거래 목록을 스트리밍 방식으로 출력한다."""

    widths = (35, 10, 8, 30, 16)

    headers = (
        "거래 ID",
        "날짜",
        "타입",
        "카테고리",
        "금액",
    )

    header = " | ".join(
        pad(value, width)
        for value, width in zip(headers, widths)
    )

    count = 0

    for transaction in transactions:
        if count == 0:
            print(header + " | 메모 / 태그")
            print("-" * 125)

        values = (
            transaction.id,
            transaction.date,
            transaction.type,
            transaction.category,
            format_money(transaction.amount),
        )

        row = " | ".join(
            pad(value, width)
            for value, width in zip(values, widths)
        )

        tags = ", ".join(transaction.tags)

        print(
            f"{row} | {transaction.memo} / {tags}"
        )

        count += 1

    if count == 0:
        print("[안내] 조회할 거래 데이터가 없습니다.")
    else:
        print("-" * 125)
        print(f"총 {count}건")

    return count
