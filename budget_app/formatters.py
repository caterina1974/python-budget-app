
"""콘솔 출력 포맷 관리 모듈."""

import unicodedata

from collections.abc import Iterable

from .models import Transaction, MonthlySummary
from .validators import validate_positive_int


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


def wrap_display(value: str, width: int) -> list[str]:
    lines = []
    current = ""

    for char in value:
        if char == "\n":
            lines.append(current)
            current = ""
            continue

        if not char.isprintable():
            char = " "

        if display_width(current + char) > width:
            lines.append(current)
            current = ""

        current += char

    lines.append(current)
    return lines


def format_money(amount: int) -> str:
    """금액에 천 단위 쉼표를 추가한다."""
    return f"{amount:,}원"


def print_transactions(
    transactions: Iterable[Transaction],
) -> int:
    """Print transactions without loading all records."""

    widths = (47, 10, 8, 20, 16, 30)
    headers = (
        "거래 ID", "날짜", "타입",
        "카테고리", "금액", "메모 / 태그",
    )

    separator = "-" * (
        sum(widths) + 3 * (len(widths) - 1)
    )

    count = 0

    for transaction in transactions:
        if count == 0:
            print(" | ".join(
                pad(value, width)
                for value, width in zip(headers, widths)
            ))
            print(separator)

        values = (
            transaction.id,
            transaction.date,
            transaction.type,
            transaction.category,
            format_money(transaction.amount),
            transaction.memo + " / " + ", ".join(transaction.tags),
        )

        columns = [
            wrap_display(value, width)
            for value, width in zip(values, widths)
        ]

        for index in range(max(map(len, columns))):
            print(" | ".join(
                pad(lines[index] if index < len(lines) else "", width)
                for lines, width in zip(columns, widths)
            ))

        count += 1

    if count == 0:
        print("[안내] 조회할 거래 데이터가 없습니다.")
    else:
        print(separator)
        print(f"총 {count}건")

    return count


def print_monthly_summary(
    summary: MonthlySummary,
    top: int = 3,
) -> None:
    """월별 수입, 지출 및 예산 현황을 출력한다."""

    top = validate_positive_int(top, "상위 조회 개수")

    print("=" * 45)
    print(f"       {summary.month} 월별 요약")
    print("=" * 45)

    print(f"거래 건수: {summary.transaction_count}건")
    print(f"총수입: {format_money(summary.total_income)}")
    print(f"총지출: {format_money(summary.total_expense)}")
    print(f"잔액: {format_money(summary.balance)}")

    if summary.transaction_count == 0:
        print("[안내] 해당 월의 거래 데이터가 없습니다.")

    print("-" * 45)
    print("[카테고리별 지출]")

    if summary.category_expenses:
        categories = summary.top_categories(
            len(summary.category_expenses)
        )

        for category, amount in categories:
            percentage = (
                amount / summary.total_expense * 100
            )

            print(
                f"{pad(category, 20)} | "
                f"{format_money(amount):>12} "
                f"({percentage:.1f}%)"
            )

    else:
        print("[안내] 지출 데이터가 없습니다.")

    print("-" * 45)
    print(f"[지출 상위 {top}개 카테고리]")

    top_categories = summary.top_categories(top)

    if top_categories:
        for index, (category, amount) in enumerate(
            top_categories, start=1
        ):
            print(
                f"{index}. {pad(category, 20)} | "
                f"{format_money(amount):>12}"
            )
    else:
        print("[안내] 집계할 지출이 없습니다.")

    print("-" * 45)
    print("[월별 예산 현황]")

    if summary.budget_amount is None:
        print("[안내] 설정된 예산이 없습니다.")

    else:
        print(
            f"설정 예산: "
            f"{format_money(summary.budget_amount)}"
        )

        usage = summary.budget_usage
        remaining = summary.remaining_budget

        if usage is not None:
            print(f"예산 사용률: {usage:.1f}%")

        if remaining is not None:
            if summary.is_over_budget:
                print(
                    f"[경고] 예산을 "
                    f"{format_money(abs(remaining))} "
                    f"초과했습니다."
                )

            elif remaining == 0:
                print("[안내] 예산을 100% 사용했습니다.")

            else:
                print(
                    f"남은 예산: "
                    f"{format_money(remaining)}"
                )

                print("[정상] 예산 범위 내 지출입니다.")

    print("=" * 45)
