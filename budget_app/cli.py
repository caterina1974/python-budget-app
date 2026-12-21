
"""가계부 명령줄 인터페이스."""

import argparse
import sys
from pathlib import Path

from .decorators import command_handler
from .formatters import (
    print_transactions,
    print_monthly_summary,
    format_money,
)
from .services import BudgetService
from .validators import ValidationError


class BudgetArgumentParser(argparse.ArgumentParser):

    def error(self, message: str) -> None:
        raise ValidationError(message)


def create_parser() -> argparse.ArgumentParser:

    parser = BudgetArgumentParser(
        prog="python -m budget_app",
        description="나만의 용돈 기입장 프로그램",
        add_help=False,
        allow_abbrev=False,
    )

    parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="사용 방법 출력",
    )

    parser.add_argument(
        "-data-dir", "--data-dir",
        default="data",
        help="데이터 저장 폴더",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # 거래 추가
    add_parser = subparsers.add_parser(
        "add",
        help="거래 추가",
        add_help=False,
        allow_abbrev=False,
    )

    add_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="거래 추가 사용 방법",
    )

    # 거래 목록
    list_parser = subparsers.add_parser(
        "list",
        help="거래 목록 조회",
        add_help=False,
        allow_abbrev=False,
    )

    list_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="목록 조회 사용 방법",
    )

    list_parser.add_argument(
        "-limit", "--limit",
        type=int,
        default=10,
        help="조회할 거래 개수 (기본값: 10)",
    )

    # 거래 검색
    search_parser = subparsers.add_parser(
        "search",
        help="조건별 거래 검색",
        add_help=False,
        allow_abbrev=False,
    )

    search_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="검색 사용 방법",
    )

    search_parser.add_argument(
        "-from", "--from",
        dest="start",
        help="검색 시작일 (YYYY-MM-DD)",
    )

    search_parser.add_argument(
        "-to", "--to",
        dest="end",
        help="검색 종료일 (YYYY-MM-DD)",
    )

    search_parser.add_argument(
        "-category", "--category",
        help="카테고리 검색",
    )

    search_parser.add_argument(
        "-type", "--type",
        help="거래 타입 (income/expense)",
    )

    search_parser.add_argument(
        "-q", "--q",
        help="메모 키워드 검색",
    )

    search_parser.add_argument(
        "-tag", "--tag",
        help="태그 검색",
    )

    # 거래 수정
    update_parser = subparsers.add_parser(
        "update",
        help="거래 수정",
        add_help=False,
        allow_abbrev=False,
    )

    update_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="거래 수정 사용 방법",
    )

    update_parser.add_argument(
        "-id", "--id",
        required=True,
        help="수정할 거래 ID",
    )

    update_parser.add_argument(
        "-date", "--date",
        help="수정할 날짜",
    )

    update_parser.add_argument(
        "-type", "--type",
        help="수정할 거래 타입",
    )

    update_parser.add_argument(
        "-category", "--category",
        help="수정할 카테고리",
    )

    update_parser.add_argument(
        "-amount", "--amount",
        help="수정할 금액",
    )

    update_parser.add_argument(
        "-memo", "--memo",
        help="수정할 메모",
    )

    update_parser.add_argument(
        "-tags", "--tags",
        help="수정할 태그 (쉼표 구분)",
    )

    # 거래 삭제
    delete_parser = subparsers.add_parser(
        "delete",
        help="거래 삭제",
        add_help=False,
        allow_abbrev=False,
    )

    delete_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="거래 삭제 사용 방법",
    )

    delete_parser.add_argument(
        "-id", "--id",
        required=True,
        help="삭제할 거래 ID",
    )

    # 카테고리 관리
    category_parser = subparsers.add_parser(
        "category",
        help="카테고리 관리",
        add_help=False,
        allow_abbrev=False,
    )

    category_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="카테고리 관리 사용 방법",
    )

    category_subparsers = category_parser.add_subparsers(
        dest="category_command",
        required=True,
    )

    category_list_parser = category_subparsers.add_parser(
        "list",
        help="카테고리 목록 조회",
        add_help=False,
        allow_abbrev=False,
    )

    category_list_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="카테고리 목록 사용 방법",
    )

    category_add_parser = category_subparsers.add_parser(
        "add",
        help="카테고리 추가",
        add_help=False,
        allow_abbrev=False,
    )

    category_add_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="카테고리 추가 사용 방법",
    )

    category_add_parser.add_argument(
        "-name", "--name",
        required=True,
        help="추가할 카테고리 이름",
    )

    category_remove_parser = category_subparsers.add_parser(
        "remove",
        help="카테고리 삭제",
        add_help=False,
        allow_abbrev=False,
    )

    category_remove_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="카테고리 삭제 사용 방법",
    )

    category_remove_parser.add_argument(
        "-name", "--name",
        required=True,
        help="삭제할 카테고리 이름",
    )

    # 월별 요약
    summary_parser = subparsers.add_parser(
        "summary",
        help="월별 수입 및 지출 요약",
        add_help=False,
        allow_abbrev=False,
    )

    summary_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="월별 요약 사용 방법",
    )

    summary_parser.add_argument(
        "-month", "--month",
        required=True,
        help="조회할 월 (YYYY-MM)",
    )

    summary_parser.add_argument(
        "-top", "--top",
        type=int,
        default=3,
        help="지출 상위 카테고리 개수 (기본값: 3)",
    )

    # 월별 예산 관리
    budget_parser = subparsers.add_parser(
        "budget",
        help="월별 예산 관리",
        add_help=False,
        allow_abbrev=False,
    )

    budget_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="예산 관리 사용 방법",
    )

    budget_subparsers = budget_parser.add_subparsers(
        dest="budget_command",
        required=True,
    )

    budget_set_parser = budget_subparsers.add_parser(
        "set",
        help="월별 예산 설정",
        add_help=False,
        allow_abbrev=False,
    )

    budget_set_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="예산 설정 사용 방법",
    )

    budget_set_parser.add_argument(
        "-month", "--month",
        required=True,
        help="설정할 월 (YYYY-MM)",
    )

    budget_set_parser.add_argument(
        "-amount", "--amount",
        required=True,
        help="설정할 예산 금액",
    )

    budget_get_parser = budget_subparsers.add_parser(
        "get",
        help="월별 예산 조회",
        add_help=False,
        allow_abbrev=False,
    )

    budget_get_parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help="예산 조회 사용 방법",
    )

    budget_get_parser.add_argument(
        "-month", "--month",
        required=True,
        help="조회할 월 (YYYY-MM)",
    )

    return parser


def handle_add(service: BudgetService) -> int:

    print("=== 거래 추가 ===")

    date = input("날짜(YYYY-MM-DD): ")
    type = input("타입(income/expense): ")

    print(
        "등록된 카테고리:",
        ", ".join(service.list_categories()),
    )

    category = input("카테고리: ")
    amount = input("금액(양수): ")
    memo = input("메모(선택): ")
    tags = input("태그(쉼표 구분, 선택): ")

    transaction = service.add_transaction(
        date=date,
        type=type,
        category=category,
        amount=amount,
        memo=memo,
        tags=tags,
    )

    print(f"[저장 완료] id={transaction.id}")

    return 0


@command_handler
def main(argv: list[str] | None = None) -> int:

    parser = create_parser()

    if argv is None:
        argv = sys.argv[1:]

    if not argv:
        parser.print_help()
        return 0

    try:
        args = parser.parse_args(argv)

    except SystemExit as error:
        return int(error.code or 0)

    service = BudgetService(Path(args.data_dir))

    # 거래 추가
    if args.command == "add":
        return handle_add(service)

    # 거래 목록
    if args.command == "list":

        stream = service.list_transactions(args.limit)

        try:
            print_transactions(stream)

        finally:
            stream.close()

        return 0

    # 거래 검색
    if args.command == "search":

        stream = service.search_transactions(
            start=args.start,
            end=args.end,
            category=args.category,
            type=args.type,
            q=args.q,
            tag=args.tag,
        )

        try:
            print_transactions(stream)

        finally:
            stream.close()

        return 0

    # 거래 수정
    if args.command == "update":

        transaction = service.update_transaction(
            transaction_id=args.id,
            date=args.date,
            type=args.type,
            category=args.category,
            amount=args.amount,
            memo=args.memo,
            tags=args.tags,
        )

        print(f"[수정 완료] id={transaction.id}")

        print_transactions([transaction])

        return 0

    # 거래 삭제
    if args.command == "delete":

        service.delete_transaction(args.id)

        print(f"[삭제 완료] id={args.id}")

        return 0

    # 카테고리 관리
    if args.command == "category":

        if args.category_command == "list":

            categories = service.list_categories()

            print("=== 카테고리 목록 ===")

            for index, category in enumerate(
                categories, start=1
            ):
                print(f"{index:02d}. {category}")

            print("-" * 30)
            print(f"총 {len(categories)}개")

            return 0

        if args.category_command == "add":

            name = service.add_category(args.name)

            print(f"[카테고리 추가 완료] {name}")

            return 0

        if args.category_command == "remove":

            service.remove_category(args.name)

            print(
                f"[카테고리 삭제 완료] "
                f"{args.name.strip().lower()}"
            )

            return 0

    # 월별 요약
    if args.command == "summary":

        summary = service.monthly_summary(args.month)

        print_monthly_summary(
            summary,
            top=args.top,
        )

        return 0

    # 월별 예산 관리
    if args.command == "budget":

        if args.budget_command == "set":

            budget = service.set_budget(
                month=args.month,
                amount=args.amount,
            )

            print("[예산 설정 완료]")
            print(f"설정 월: {budget.month}")
            print(
                f"설정 예산: "
                f"{format_money(budget.amount)}"
            )

            return 0

        if args.budget_command == "get":

            budget = service.get_budget(args.month)

            print("=== 월별 예산 조회 ===")
            print(f"조회 월: {args.month}")

            if budget is None:
                print("[안내] 설정된 예산이 없습니다.")

            else:
                print(
                    f"설정 예산: "
                    f"{format_money(budget.amount)}"
                )

            return 0

    raise ValidationError("지원하지 않는 명령어입니다.")
