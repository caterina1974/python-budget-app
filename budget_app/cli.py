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
from .csv_io import CsvManager
from .backup import BackupManager
from .recurring import RecurringManager
from .validators import ValidationError


class BudgetArgumentParser(argparse.ArgumentParser):

    def error(self, message: str) -> None:
        raise ValidationError(message)


def add_help_option(
    parser: argparse.ArgumentParser,
    description: str = "사용 방법 출력",
) -> None:

    parser.add_argument(
        "-help", "--help", "-h",
        action="help",
        help=description,
    )


def create_subcommand(
    subparsers,
    name: str,
    description: str,
) -> argparse.ArgumentParser:

    parser = subparsers.add_parser(
        name,
        help=description,
        add_help=False,
        allow_abbrev=False,
    )

    add_help_option(parser)

    parser.add_argument(
        "-data-dir", "--data-dir",
        default=argparse.SUPPRESS,
        help="데이터 저장 폴더",
    )

    return parser


def create_parser() -> argparse.ArgumentParser:

    parser = BudgetArgumentParser(
        prog="python -m budget_app",
        description="나만의 용돈 기입장 프로그램",
        add_help=False,
        allow_abbrev=False,
    )

    add_help_option(parser)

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
    add_parser = create_subcommand(
        subparsers,
        "add",
        "거래 추가",
    )

    # 거래 목록
    list_parser = create_subcommand(
        subparsers,
        "list",
        "거래 목록 조회",
    )

    list_parser.add_argument(
        "-limit", "--limit",
        type=int,
        default=10,
        help="조회할 거래 개수 (기본값: 10)",
    )

    # 거래 검색
    search_parser = create_subcommand(
        subparsers,
        "search",
        "조건별 거래 검색",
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
    update_parser = create_subcommand(
        subparsers,
        "update",
        "거래 수정",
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
    delete_parser = create_subcommand(
        subparsers,
        "delete",
        "거래 삭제",
    )

    delete_parser.add_argument(
        "-id", "--id",
        required=True,
        help="삭제할 거래 ID",
    )

    # 카테고리 관리
    category_parser = create_subcommand(
        subparsers,
        "category",
        "카테고리 관리",
    )

    category_subparsers = (
        category_parser.add_subparsers(
            dest="category_command",
            required=True,
        )
    )

    category_list_parser = create_subcommand(
        category_subparsers,
        "list",
        "카테고리 목록 조회",
    )

    category_add_parser = create_subcommand(
        category_subparsers,
        "add",
        "카테고리 추가",
    )

    category_add_parser.add_argument(
        "-name", "--name",
        required=True,
        help="추가할 카테고리 이름",
    )

    category_remove_parser = create_subcommand(
        category_subparsers,
        "remove",
        "카테고리 삭제",
    )

    category_remove_parser.add_argument(
        "-name", "--name",
        required=True,
        help="삭제할 카테고리 이름",
    )

    # 월별 요약
    summary_parser = create_subcommand(
        subparsers,
        "summary",
        "월별 수입 및 지출 요약",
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
    budget_parser = create_subcommand(
        subparsers,
        "budget",
        "월별 예산 관리",
    )

    budget_subparsers = budget_parser.add_subparsers(
        dest="budget_command",
        required=True,
    )

    budget_set_parser = create_subcommand(
        budget_subparsers,
        "set",
        "월별 예산 설정",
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

    budget_get_parser = create_subcommand(
        budget_subparsers,
        "get",
        "월별 예산 조회",
    )

    budget_get_parser.add_argument(
        "-month", "--month",
        required=True,
        help="조회할 월 (YYYY-MM)",
    )

    # CSV 가져오기
    import_parser = create_subcommand(
        subparsers,
        "import",
        "CSV 거래 데이터 가져오기",
    )

    import_parser.add_argument(
        "-file", "--file",
        "-from", "--from",
        dest="file",
        required=True,
        help="가져올 CSV 파일 경로",
    )

    # CSV 내보내기
    export_parser = create_subcommand(
        subparsers,
        "export",
        "거래 데이터를 CSV로 내보내기",
    )

    export_parser.add_argument(
        "-file", "--file",
        "-out", "--out",
        dest="file",
        required=True,
        help="저장할 CSV 파일 경로",
    )

    export_parser.add_argument(
        "-month", "--month",
        help="내보낼 월 (YYYY-MM)",
    )

    export_parser.add_argument(
        "-from", "--from",
        dest="start",
        help="시작일 (YYYY-MM-DD)",
    )

    export_parser.add_argument(
        "-to", "--to",
        dest="end",
        help="종료일 (YYYY-MM-DD)",
    )


    backup_parser = create_subcommand(
        subparsers, "backup", "가계부 데이터 백업"
    )
    backup_parser.add_argument(
        "-list", "--list",
        action="store_true",
        help="백업 파일 목록 조회",
    )
    backup_parser.add_argument(
        "-backup-dir", "--backup-dir",
        default="backups",
        help="백업 폴더 경로",
    )

    restore_parser = create_subcommand(
        subparsers, "restore", "가계부 데이터 복구"
    )
    restore_parser.add_argument(
        "-file", "--file",
        required=True,
        help="복구할 ZIP 백업 파일 경로",
    )
    restore_parser.add_argument(
        "-backup-dir", "--backup-dir",
        default="backups",
        help="안전 백업 폴더 경로",
    )
    restore_parser.add_argument(
        "-yes", "--yes",
        action="store_true",
        help="복구 확인 생략",
    )

    recurring_parser = create_subcommand(
        subparsers, "recurring", "반복 거래 관리"
    )

    recurring_sub = recurring_parser.add_subparsers(
        dest="recurring_command",
        required=True,
    )

    recurring_add = create_subcommand(
        recurring_sub, "add", "반복 거래 등록"
    )
    recurring_add.add_argument("-type", "--type", required=True)
    recurring_add.add_argument("-day", "--day", required=True)
    recurring_add.add_argument("-amount", "--amount", required=True)
    recurring_add.add_argument("-category", "--category", required=True)
    recurring_add.add_argument("-memo", "--memo", default="")
    recurring_add.add_argument("-tags", "--tags", default="")

    create_subcommand(
        recurring_sub, "list", "반복 거래 목록 조회"
    )

    recurring_remove = create_subcommand(
        recurring_sub, "remove", "반복 거래 삭제"
    )
    recurring_remove.add_argument("-id", "--id", required=True)

    recurring_apply = create_subcommand(
        recurring_sub, "apply", "월별 반복 거래 자동 생성"
    )
    recurring_apply.add_argument("-month", "--month", required=True)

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


def handle_import(
    service: BudgetService,
    file_path: str,
) -> int:

    csv_manager = CsvManager(service)

    result = csv_manager.import_csv(
        file_path=file_path,
    )

    print("=" * 45)
    print("       CSV 가져오기 결과")
    print("=" * 45)
    print(f"파일 경로: {file_path}")
    print(f"전체 처리: {result.total_count}건")
    print(f"가져오기 성공: {result.success_count}건")
    print(f"가져오기 실패: {result.failure_count}건")

    if result.errors:

        print("-" * 45)
        print("[실패 상세 정보]")

        for error in result.errors:
            print(
                f"{error.line_number}번째 줄: "
                f"{error.reason}"
            )

        print("-" * 45)
        print("[주의] 정상 거래만 저장되었습니다.")
        print("=" * 45)

        return 2

    print("-" * 45)
    print("[완료] CSV 가져오기가 완료되었습니다.")
    print("=" * 45)

    return 0


def handle_export(
    service: BudgetService,
    file_path: str,
    month: str | None = None,
    start: str | None = None,
    end: str | None = None,
) -> int:

    csv_manager = CsvManager(service)

    result = csv_manager.export_csv(
        file_path=file_path,
        month=month,
        start=start,
        end=end,
    )

    print("=" * 45)
    print("       CSV 내보내기 결과")
    print("=" * 45)
    print(f"저장 경로: {result.file_path}")
    print(f"내보내기 건수: {result.exported_count}건")

    if result.exported_count == 0:
        print("[안내] 해당 기간에 거래가 없습니다.")
        print("[안내] CSV 헤더만 저장되었습니다.")

    print("-" * 45)
    print("[완료] CSV 내보내기가 완료되었습니다.")
    print("=" * 45)

    return 0


def handle_backup(
    manager: BackupManager,
    show_list: bool = False,
) -> int:
    if show_list:
        items = manager.list_backups()

        print("=== 백업 파일 목록 ===")

        if not items:
            print("저장된 백업 파일이 없습니다.")
            return 0

        for index, item in enumerate(items, start=1):
            print(f"{index}. {item['file_name']}")
            print(f"   시간: {item['created_at']}")
            print(f"   크기: {item['file_size']:,} bytes")

        print(f"전체 백업: {len(items)}개")
        return 0

    result = manager.create_backup()

    print("=== 백업 완료 ===")
    print(f"저장 경로: {result.file_path}")
    print(f"생성 시간: {result.created_at}")
    print(f"백업 파일 수: {result.file_count}개")
    print(f"원본 크기: {result.original_size:,} bytes")
    print(f"백업 크기: {result.backup_size:,} bytes")

    return 0


def handle_restore(
    manager: BackupManager,
    file_path: str,
    confirmed: bool = False,
) -> int:
    manager.verify_backup(file_path)

    print("=== 가계부 데이터 복구 ===")
    print(f"복구 대상: {file_path}")
    print("[주의] 현재 데이터가 백업 데이터로 교체됩니다.")
    print("복구 전에 현재 데이터를 안전 백업합니다.")

    if not confirmed:
        answer = input("복구하시겠습니까? (y/N): ")

        if answer.strip().lower() not in ("y", "yes"):
            print("복구를 취소했습니다.")
            return 0

    safety_backup = manager.restore_backup(file_path)

    print("=== 복구 완료 ===")
    print(f"복구한 백업: {file_path}")
    print(f"안전 백업: {safety_backup.file_path}")
    print("데이터 파일 4개를 복구했습니다.")

    return 0


def handle_recurring(
    service: BudgetService,
    args: argparse.Namespace,
) -> int:
    manager = RecurringManager(service)

    if args.recurring_command == "add":
        rule = manager.add_recurring(
            type=args.type,
            day=args.day,
            amount=args.amount,
            category=args.category,
            memo=args.memo,
            tags=args.tags,
        )

        print("=== 반복 거래 등록 완료 ===")
        print(f"등록 ID: {rule.id}")
        print(f"반복 날짜: 매월 {rule.day}일")
        print(f"금액: {format_money(rule.amount)}")
        return 0

    if args.recurring_command == "list":
        rules = manager.list_recurring()

        print("=== 반복 거래 목록 ===")

        if not rules:
            print("등록된 반복 거래가 없습니다.")
            return 0

        for rule in rules:
            print(f"ID: {rule.id}")
            print(f"매월 {rule.day}일 | {rule.type} | {rule.category}")
            print(f"금액: {format_money(rule.amount)}")
            print(f"메모: {rule.memo}")
            print("태그: " + ", ".join(rule.tags))
            print("-" * 50)

        print(f"전체 반복 거래: {len(rules)}건")
        return 0

    if args.recurring_command == "remove":
        manager.remove_recurring(args.id)
        print(f"[삭제 완료] 반복 거래 ID: {args.id}")
        return 0

    if args.recurring_command == "apply":
        created, skipped = manager.apply_recurring(args.month)

        print("=== 월별 반복 거래 자동 생성 결과 ===")
        print(f"대상 월: {args.month}")
        print(f"신규 등록: {created}건")
        print(f"중복 건너뛰기: {skipped}건")
        return 0

    raise ValidationError("지원하지 않는 반복 거래 명령어입니다.")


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

    # 백업 및 복구 명령어 처리
    if args.command in ("backup", "restore"):
        manager = BackupManager(
            data_dir=Path(args.data_dir),
            backup_dir=Path(args.backup_dir),
        )

        if args.command == "backup":
            return handle_backup(
                manager,
                show_list=args.list,
            )

        return handle_restore(
            manager,
            file_path=args.file,
            confirmed=args.yes,
        )

    service = BudgetService(Path(args.data_dir))

    if args.command == "recurring":
        return handle_recurring(service, args)

    # 거래 추가
    if args.command == "add":
        return handle_add(service)

    # 거래 목록
    if args.command == "list":

        stream = service.list_transactions(
            args.limit
        )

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

        summary = service.monthly_summary(
            args.month
        )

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

            budget = service.get_budget(
                args.month
            )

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

    # CSV 가져오기
    if args.command == "import":

        return handle_import(
            service=service,
            file_path=args.file,
        )

    # CSV 내보내기
    if args.command == "export":

        return handle_export(
            service=service,
            file_path=args.file,
            month=args.month,
            start=args.start,
            end=args.end,
        )

    raise ValidationError("지원하지 않는 명령어입니다.")