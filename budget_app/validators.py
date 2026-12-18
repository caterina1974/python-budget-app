
"""사용자 입력 및 데이터 유효성 검증 모듈."""

import re
from datetime import date
from collections.abc import Iterable


class ValidationError(ValueError):
    """입력값이 올바르지 않을 때 발생하는 예외."""

    pass


def validate_date(value: str) -> str:
    """날짜를 YYYY-MM-DD 형식으로 검증한다."""
    value = value.strip()

    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValidationError(
            "날짜 형식이 올바르지 않습니다. 예: 2026-12-18"
        )

    try:
        date.fromisoformat(value)
    except ValueError:
        raise ValidationError(
            "실제로 존재하지 않는 날짜입니다."
        ) from None

    return value


def validate_month(value: str) -> str:
    """월을 YYYY-MM 형식으로 검증한다."""
    value = value.strip()

    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}", value):
        raise ValidationError(
            "월 형식이 올바르지 않습니다. 예: 2026-12"
        )

    validate_date(f"{value}-01")
    return value


def validate_positive_int(
    value: str | int,
    field_name: str = "값",
) -> int:
    """양수 정수인지 검증한다."""
    if isinstance(value, bool):
        raise ValidationError(
            f"{field_name}은 양수 정수여야 합니다."
        )

    text = str(value).strip()

    if not re.fullmatch(r"[0-9]+", text):
        raise ValidationError(
            f"{field_name}은 양수 정수여야 합니다."
        )

    try:
        number = int(text)
    except ValueError:
        raise ValidationError(
            f"{field_name}이 너무 크거나 올바르지 않습니다."
        ) from None

    if number <= 0:
        raise ValidationError(
            f"{field_name}은 0보다 커야 합니다."
        )

    return number


def validate_amount(value: str | int) -> int:
    """거래 금액 및 예산 금액을 검증한다."""
    return validate_positive_int(value, "금액")


def validate_type(value: str) -> str:
    """수입 또는 지출 타입을 검증한다."""
    value = value.strip().lower()

    if value not in ("income", "expense"):
        raise ValidationError(
            "거래 타입은 income 또는 expense여야 합니다."
        )

    return value


def validate_category_name(value: str) -> str:
    """카테고리 이름을 검증한다."""
    value = value.strip().lower()

    if not value:
        raise ValidationError(
            "카테고리 이름은 비워둘 수 없습니다."
        )

    if len(value) > 30:
        raise ValidationError(
            "카테고리 이름은 30자 이하여야 합니다."
        )

    if any(ord(char) < 32 for char in value):
        raise ValidationError(
            "카테고리에 제어 문자를 사용할 수 없습니다."
        )

    return value


def validate_category(
    value: str,
    categories: Iterable[str],
) -> str:
    """등록된 카테고리인지 확인한다."""
    value = validate_category_name(value)

    if value not in categories:
        raise ValidationError(
            f"등록되지 않은 카테고리입니다: {value}. "
            "category list 또는 category add를 이용하세요."
        )

    return value


def normalize_tags(value: str | list[str]) -> list[str]:
    """태그의 공백과 중복을 제거한다."""
    if isinstance(value, str):
        items = value.split(",")
    elif isinstance(value, list):
        items = value
    else:
        raise ValidationError(
            "태그는 문자열 또는 문자열 리스트여야 합니다."
        )

    result: list[str] = []

    for item in items:
        if not isinstance(item, str):
            raise ValidationError(
                "태그는 문자열이어야 합니다."
            )

        tag = item.strip().lower()

        if tag and tag not in result:
            result.append(tag)

    return result


def validate_date_range(
    start: str | None,
    end: str | None,
) -> tuple[str | None, str | None]:
    """검색 시작일과 종료일을 검증한다."""
    if start is not None:
        start = validate_date(start)

    if end is not None:
        end = validate_date(end)

    if start is not None and end is not None:
        if start > end:
            raise ValidationError(
                "시작일은 종료일보다 늦을 수 없습니다."
            )

    return start, end


def validate_day(value: str | int) -> int:
    """반복 거래의 매월 실행일을 검증한다."""
    day = validate_positive_int(value, "반복 거래 날짜")

    if day > 31:
        raise ValidationError(
            "반복 거래 날짜는 1일부터 31일까지 가능합니다."
        )

    return day


def validate_id(value: str) -> str:
    """거래 또는 반복 거래 ID를 검증한다."""
    value = value.strip()

    if not value:
        raise ValidationError(
            "ID를 입력해야 합니다."
        )

    return value
