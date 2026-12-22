"""CSV 거래 가져오기 및 내보내기 모듈."""

import calendar
import csv
import os
import tempfile
from pathlib import Path

from .models import CsvImportResult, CsvExportResult
from .services import BudgetService
from .validators import (
    ValidationError,
    validate_date_range,
    validate_month,
)


CSV_FIELDS = (
    "date",
    "type",
    "category",
    "amount",
    "memo",
    "tags",
)


def resolve_export_range(
    month: str | None = None,
    start: str | None = None,
    end: str | None = None,
) -> tuple[str, str]:
    """월 또는 날짜 범위를 내보내기 기간으로 변환한다."""

    if month is not None:

        if start is not None or end is not None:
            raise ValidationError(
                "월과 날짜 범위를 동시에 "
                "지정할 수 없습니다."
            )

        month = validate_month(month)

        year, month_number = map(
            int,
            month.split("-"),
        )

        last_day = calendar.monthrange(
            year,
            month_number,
        )[1]

        return (
            f"{month}-01",
            f"{month}-{last_day:02d}",
        )

    if start is None or end is None:
        raise ValidationError(
            "월 또는 시작일과 종료일을 "
            "모두 입력하세요."
        )

    start, end = validate_date_range(
        start,
        end,
    )

    if start is None or end is None:
        raise ValidationError(
            "시작일과 종료일을 모두 입력하세요."
        )

    return start, end


class CsvManager:
    """CSV 파일 입출력을 관리한다."""

    def __init__(
        self,
        service: BudgetService,
    ) -> None:

        self.service = service

    def import_csv(
        self,
        file_path: str | Path,
    ) -> CsvImportResult:
        """CSV 파일의 거래 데이터를 가져온다."""

        path = Path(file_path)

        if not path.is_file():
            raise ValidationError(
                f"CSV 파일을 찾을 수 없습니다: {path}"
            )

        if path.suffix.lower() != ".csv":
            raise ValidationError(
                "CSV 확장자 파일만 가져올 수 있습니다."
            )

        result = CsvImportResult()

        try:
            with path.open(
                mode="r",
                encoding="utf-8-sig",
                newline="",
            ) as file:

                reader = csv.DictReader(
                    file,
                    strict=True,
                )

                if reader.fieldnames != list(CSV_FIELDS):
                    raise ValidationError(
                        "CSV 헤더가 올바르지 않습니다. "
                        "date,type,category,amount,memo,tags "
                        "순서로 작성하세요."
                    )

                for row in reader:

                    line_number = reader.line_num

                    try:
                        if (
                            None in row
                            or any(
                                row.get(field) is None
                                for field in CSV_FIELDS
                            )
                        ):
                            raise ValidationError(
                                "CSV 필드 개수가 "
                                "올바르지 않습니다."
                            )

                        self.service.add_transaction(
                            date=row["date"],
                            type=row["type"],
                            category=row["category"],
                            amount=row["amount"],
                            memo=row["memo"],
                            tags=row["tags"],
                        )

                    except ValidationError as error:

                        result.add_failure(
                            line_number=line_number,
                            reason=str(error),
                        )

                    else:
                        result.add_success()

        except csv.Error as error:
            raise ValidationError(
                f"CSV 형식 오류: {error}"
            ) from None

        except UnicodeError:
            raise ValidationError(
                "CSV 파일을 UTF-8 형식으로 "
                "저장한 후 다시 시도하세요."
            ) from None

        return result

    def export_csv(
        self,
        file_path: str | Path,
        start: str | None = None,
        end: str | None = None,
        *,
        month: str | None = None,
    ) -> CsvExportResult:
        """월 또는 지정 기간의 거래를 CSV로 저장한다."""

        start, end = resolve_export_range(
            month=month,
            start=start,
            end=end,
        )

        path = Path(file_path)

        if path.suffix.lower() != ".csv":
            raise ValidationError(
                "내보내기 파일의 확장자는 "
                ".csv여야 합니다."
            )

        protected_files = (
            "transactions.jsonl",
            "categories.jsonl",
            "budgets.jsonl",
            "recurring.jsonl",
        )

        for filename in protected_files:
            protected_path = (
                self.service.data_dir / filename
            )

            if path.resolve() == protected_path.resolve():
                raise ValidationError(
                    "기존 데이터 저장 파일에는 "
                    "내보낼 수 없습니다."
                )

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        result = CsvExportResult(
            file_path=str(path)
        )

        temp_path: Path | None = None

        stream = self.service.search_transactions(
            start=start,
            end=end,
        )

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=path.parent,
                prefix=f".{path.name}.",
                suffix=".tmp",
                delete=False,
            ) as file:

                temp_path = Path(file.name)

                writer = csv.DictWriter(
                    file,
                    fieldnames=CSV_FIELDS,
                )

                writer.writeheader()

                for transaction in stream:

                    writer.writerow({
                        "date": transaction.date,
                        "type": transaction.type,
                        "category": transaction.category,
                        "amount": transaction.amount,
                        "memo": transaction.memo,
                        "tags": ",".join(
                            transaction.tags
                        ),
                    })

                    result.exported_count += 1

                file.flush()
                os.fsync(file.fileno())

            os.replace(temp_path, path)

        finally:
            stream.close()

            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        return result