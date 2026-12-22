"""가계부 데이터 백업 및 복구 관리 모듈."""

import hashlib
import json
import os
import tempfile
import zipfile

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from .validators import (
    ValidationError,
    validate_date,
    validate_month,
    validate_amount,
    validate_type,
    validate_category_name,
    validate_category,
    validate_day,
    validate_id,
    normalize_tags,
)


# 백업 대상 데이터 파일
BACKUP_FILES = (
    "transactions.jsonl",
    "categories.jsonl",
    "budgets.jsonl",
    "recurring.jsonl",
)

# 백업 파일 형식 버전
BACKUP_VERSION = 1


@dataclass
class BackupResult:
    """백업 처리 결과."""

    file_path: str
    created_at: str
    file_count: int
    original_size: int
    backup_size: int


class BackupManager:
    """가계부 데이터의 백업과 복구를 관리한다."""

    def __init__(
        self,
        data_dir: str | Path = Path("data"),
        backup_dir: str | Path = Path("backups"),
    ) -> None:
        self.data_dir = Path(data_dir)
        self.backup_dir = Path(backup_dir)

    @staticmethod
    def calculate_checksum(data: bytes) -> str:
        """데이터의 SHA-256 해시값을 반환한다."""

        return hashlib.sha256(data).hexdigest()

    def validate_source_files(self) -> None:
        """백업 대상 파일이 존재하는지 검사한다."""

        if not self.data_dir.is_dir():
            raise ValidationError(
                f"데이터 폴더를 찾을 수 없습니다: "
                f"{self.data_dir}"
            )

        for filename in BACKUP_FILES:
            path = self.data_dir / filename

            if not path.is_file():
                raise ValidationError(
                    f"백업 대상 파일이 없습니다: {path}"
                )

    def generate_backup_path(self) -> Path:
        """날짜와 시간을 이용하여 백업 경로를 생성한다."""

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        path = (
            self.backup_dir
            / f"budget_backup_{timestamp}.zip"
        )

        counter = 1

        while path.exists():
            path = (
                self.backup_dir
                / (
                    f"budget_backup_{timestamp}"
                    f"_{counter}.zip"
                )
            )

            counter += 1

        return path

    def create_backup(self) -> BackupResult:
        """현재 가계부 데이터를 ZIP 파일로 백업한다."""

        self.validate_source_files()

        self.backup_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        backup_path = self.generate_backup_path()

        created_at = (
            datetime.now()
            .astimezone()
            .isoformat(timespec="seconds")
        )

        manifest = {
            "version": BACKUP_VERSION,
            "created_at": created_at,
            "files": {},
        }

        original_size = 0
        temp_path: Path | None = None

        try:
            # 최종 백업 파일과 동일한 폴더에
            # 임시 ZIP 파일을 생성한다.
            with tempfile.NamedTemporaryFile(
                dir=self.backup_dir,
                prefix=".budget_backup_",
                suffix=".tmp",
                delete=False,
            ) as temp_file:
                temp_path = Path(temp_file.name)

            # 데이터 파일을 ZIP에 저장한다.
            with zipfile.ZipFile(
                temp_path,
                mode="w",
                compression=zipfile.ZIP_DEFLATED,
            ) as archive:

                for filename in BACKUP_FILES:
                    source_path = (
                        self.data_dir / filename
                    )

                    content = source_path.read_bytes()

                    archive.writestr(
                        filename,
                        content,
                    )

                    manifest["files"][filename] = {
                        "size": len(content),
                        "sha256": (
                            self.calculate_checksum(
                                content
                            )
                        ),
                    }

                    original_size += len(content)

                # 백업 검증 정보를 함께 저장한다.
                manifest_content = json.dumps(
                    manifest,
                    ensure_ascii=False,
                    indent=4,
                )

                archive.writestr(
                    "manifest.json",
                    manifest_content.encode("utf-8"),
                )

            # 생성된 ZIP 파일의 손상 여부를 검사한다.
            with zipfile.ZipFile(
                temp_path,
                mode="r",
            ) as archive:

                invalid_file = archive.testzip()

                if invalid_file is not None:
                    raise ValidationError(
                        "백업 파일 무결성 검사 실패: "
                        f"{invalid_file}"
                    )

                expected_files = set(BACKUP_FILES)
                expected_files.add("manifest.json")

                if (
                    set(archive.namelist())
                    != expected_files
                    or len(archive.namelist())
                    != len(expected_files)
                ):
                    raise ValidationError(
                        "백업 파일 구성이 "
                        "올바르지 않습니다."
                    )

                # 압축된 데이터의 크기와
                # SHA-256 해시값을 확인한다.
                for filename in BACKUP_FILES:
                    content = archive.read(filename)

                    file_info = manifest["files"][
                        filename
                    ]

                    if (
                        len(content) != file_info["size"]
                        or self.calculate_checksum(
                            content
                        ) != file_info["sha256"]
                    ):
                        raise ValidationError(
                            "백업 데이터 검증 실패: "
                            f"{filename}"
                        )

            # 디스크에 임시 파일 내용을 반영한다.
            with temp_path.open("r+b") as file:
                file.flush()
                os.fsync(file.fileno())

            # 검증이 완료된 임시 파일을
            # 최종 백업 파일로 교체한다.
            os.replace(
                temp_path,
                backup_path,
            )

            return BackupResult(
                file_path=str(backup_path),
                created_at=created_at,
                file_count=len(BACKUP_FILES),
                original_size=original_size,
                backup_size=(
                    backup_path.stat().st_size
                ),
            )

        finally:
            # 오류가 발생하더라도
            # 임시 파일이 남지 않도록 정리한다.
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
    def list_backups(self) -> list[dict[str, str | int]]:
        """저장된 백업 파일 목록을 최신순으로 반환한다."""

        if not self.backup_dir.exists():
            return []

        backups = []

        for path in self.backup_dir.glob("budget_backup_*.zip"):

            if not path.is_file():
                continue

            file_stat = path.stat()

            created_at = datetime.fromtimestamp(
                file_stat.st_mtime
            ).strftime("%Y-%m-%d %H:%M:%S")

            backups.append({
                "file_name": path.name,
                "file_path": str(path),
                "created_at": created_at,
                "file_size": file_stat.st_size,
            })

        backups.sort(
            key=lambda item: (
                item["created_at"],
                item["file_name"],
            ),
            reverse=True,
        )

        return backups

    
    def validate_backup_file(
        self,
        file_path: str | Path,
    ) -> Path:
        """복구할 백업 파일의 기본 상태를 검사한다."""

        path = Path(file_path)

        if not path.is_file():
            raise ValidationError(
                f"백업 파일을 찾을 수 없습니다: {path}"
            )

        if path.suffix.lower() != ".zip":
            raise ValidationError(
                "ZIP 백업 파일만 복구할 수 있습니다."
            )

        if not zipfile.is_zipfile(path):
            raise ValidationError(
                "올바른 ZIP 백업 파일이 아닙니다."
            )

        return path
    
    def validate_archive_contents(
        self,
        archive: zipfile.ZipFile,
    ) -> None:
        """백업 내부 파일 구성과 손상 여부를 검사한다."""

        expected_files = set(BACKUP_FILES)
        expected_files.add("manifest.json")

        actual_files = archive.namelist()

        if (
            set(actual_files) != expected_files
            or len(actual_files) != len(expected_files)
        ):
            raise ValidationError(
                "백업 파일 구성이 올바르지 않습니다."
            )

        invalid_file = archive.testzip()

        if invalid_file is not None:
            raise ValidationError(
                f"손상된 백업 데이터: {invalid_file}"
            )

        
    def validate_backup_manifest(
        self,
        archive: zipfile.ZipFile,
    ) -> dict[str, bytes]:
        """백업 정보와 데이터의 무결성을 검사한다."""

        try:
            manifest = json.loads(
                archive.read("manifest.json").decode("utf-8")
            )

            if type(manifest["version"]) is not int or (
                manifest["version"] != BACKUP_VERSION
            ):
                raise ValidationError(
                    "지원하지 않는 백업 버전입니다."
                )

            if set(manifest["files"]) != set(BACKUP_FILES):
                raise ValidationError(
                    "백업 검증 정보가 올바르지 않습니다."
                )

            contents: dict[str, bytes] = {}

            for filename in BACKUP_FILES:
                content = archive.read(filename)
                info = manifest["files"][filename]

                if (
                    type(info["size"]) is not int
                    or len(content) != info["size"]
                    or self.calculate_checksum(content)
                    != info["sha256"]
                ):
                    raise ValidationError(
                        f"백업 데이터 무결성 검사 실패: {filename}"
                    )

                contents[filename] = content

            return contents

        except (
            KeyError,
            TypeError,
            json.JSONDecodeError,
            UnicodeDecodeError,
        ) as error:
            raise ValidationError(
                "백업 검증 정보가 손상되었습니다."
            ) from error

        
    def parse_backup_records(
        self,
        contents: dict[str, bytes],
    ) -> dict[str, list[dict]]:
        """백업 데이터를 JSONL 레코드로 변환한다."""

        records: dict[str, list[dict]] = {}

        for filename in BACKUP_FILES:
            records[filename] = []

            try:
                text = contents[filename].decode("utf-8")
            except UnicodeDecodeError as error:
                raise ValidationError(
                    f"백업 인코딩 오류: {filename}"
                ) from error

            for line_number, line in enumerate(
                text.splitlines(), start=1
            ):
                if not line.strip():
                    continue

                try:
                    record = json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValidationError(
                        f"JSONL 형식 오류: "
                        f"{filename}, {line_number}번째 줄"
                    ) from error

                if not isinstance(record, dict):
                    raise ValidationError(
                        f"잘못된 데이터 구조: "
                        f"{filename}, {line_number}번째 줄"
                    )

                records[filename].append(record)

        return records
    
    def validate_backup_categories(
        self,
        records: list[dict],
    ) -> set[str]:
        """백업 카테고리의 유효성과 중복 여부를 검사한다."""

        categories: set[str] = set()

        for record in records:
            name = record.get("name")

            if set(record) != {"name"} or not isinstance(name, str):
                raise ValidationError(
                    "잘못된 백업 카테고리 구조입니다."
                )

            if validate_category_name(name) != name:
                raise ValidationError(
                    f"잘못된 카테고리 이름: {name}"
                )

            if name in categories:
                raise ValidationError(
                    f"중복된 백업 카테고리: {name}"
                )

            categories.add(name)

        if not categories:
            raise ValidationError(
                "백업에 카테고리가 없습니다."
            )

        return categories

    def validate_backup_transactions(
        self,
        records: list[dict],
        categories: set[str],
    ) -> None:
        """백업 거래 데이터의 유효성을 검사한다."""

        transaction_ids: set[str] = set()

        for record in records:
            expected_fields = {
                "id", "date", "type", "category",
                "amount", "memo", "tags",
            }

            if set(record) != expected_fields:
                raise ValidationError(
                    "잘못된 백업 거래 구조입니다."
                )

            for field in (
                "id", "date", "type", "category", "memo"
            ):
                if not isinstance(record[field], str):
                    raise ValidationError(
                        f"잘못된 거래 필드: {field}"
                    )

            if type(record["amount"]) is not int:
                raise ValidationError(
                    "거래 금액은 정수여야 합니다."
                )

            if not isinstance(record["tags"], list):
                raise ValidationError(
                    "잘못된 거래 태그 형식입니다."
                )

            transaction_id = validate_id(record["id"])

            if transaction_id in transaction_ids:
                raise ValidationError(
                    f"중복 거래 ID: {transaction_id}"
                )

            transaction_ids.add(transaction_id)

            validate_date(record["date"])
            validate_type(record["type"])
            validate_category(
                record["category"], categories
            )
            validate_amount(record["amount"])
            normalize_tags(record["tags"])

    def validate_backup_budgets(
        self,
        records: list[dict],
    ) -> None:
        """백업 예산 데이터의 유효성을 검사한다."""

        months: set[str] = set()

        for record in records:
            if set(record) != {"month", "amount"}:
                raise ValidationError(
                    "잘못된 백업 예산 구조입니다."
                )

            if not isinstance(record["month"], str):
                raise ValidationError(
                    "잘못된 예산 월 형식입니다."
                )

            if type(record["amount"]) is not int:
                raise ValidationError(
                    "예산 금액은 정수여야 합니다."
                )

            month = validate_month(record["month"])
            validate_amount(record["amount"])

            if month in months:
                raise ValidationError(
                    f"중복된 예산 월: {month}"
                )

            months.add(month)
    
    def validate_backup_recurring(
        self,
        records: list[dict],
        categories: set[str],
    ) -> None:
        """백업 반복 거래 데이터의 유효성을 검사한다."""

        recurring_ids: set[str] = set()

        for record in records:
            expected_fields = {
                "id", "type", "day", "amount",
                "category", "memo", "tags",
            }

            if set(record) != expected_fields:
                raise ValidationError(
                    "잘못된 반복 거래 구조입니다."
                )

            for field in (
                "id", "type", "category", "memo"
            ):
                if not isinstance(record[field], str):
                    raise ValidationError(
                        f"잘못된 반복 거래 필드: {field}"
                    )

            if type(record["day"]) is not int:
                raise ValidationError(
                    "반복 거래 날짜는 정수여야 합니다."
                )

            if type(record["amount"]) is not int:
                raise ValidationError(
                    "반복 거래 금액은 정수여야 합니다."
                )

            if not isinstance(record["tags"], list):
                raise ValidationError(
                    "잘못된 반복 거래 태그 형식입니다."
                )

            recurring_id = validate_id(record["id"])

            if recurring_id in recurring_ids:
                raise ValidationError(
                    f"중복 반복 거래 ID: {recurring_id}"
                )

            recurring_ids.add(recurring_id)

            validate_type(record["type"])
            validate_day(record["day"])
            validate_amount(record["amount"])
            validate_category(
                record["category"], categories
            )
            normalize_tags(record["tags"])
    
    def verify_backup(
        self,
        file_path: str | Path,
    ) -> dict[str, bytes]:
        """복구 전에 백업 파일 전체를 검증한다."""

        path = self.validate_backup_file(file_path)

        try:
            with zipfile.ZipFile(path, "r") as archive:
                self.validate_archive_contents(archive)
                contents = self.validate_backup_manifest(
                    archive
                )
        except (zipfile.BadZipFile, RuntimeError) as error:
            raise ValidationError(
                "백업 압축 파일을 읽을 수 없습니다."
            ) from error

        records = self.parse_backup_records(contents)

        categories = self.validate_backup_categories(
            records["categories.jsonl"]
        )

        self.validate_backup_transactions(
            records["transactions.jsonl"],
            categories,
        )

        self.validate_backup_budgets(
            records["budgets.jsonl"]
        )

        self.validate_backup_recurring(
            records["recurring.jsonl"],
            categories,
        )

        return contents

    @staticmethod
    def atomic_write(
        path: Path,
        content: bytes,
    ) -> None:
        """임시 파일을 이용해 데이터를 안전하게 교체한다."""

        temp_path: Path | None = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=path.parent,
                prefix=f".{path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temp_file:
                temp_path = Path(temp_file.name)
                temp_file.write(content)
                temp_file.flush()
                os.fsync(temp_file.fileno())

            os.replace(temp_path, path)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

    def restore_backup(
        self,
        file_path: str | Path,
    ) -> BackupResult:
        """백업 데이터를 검증하고 안전하게 복구한다."""

        contents = self.verify_backup(file_path)

        # 복구 전 현재 데이터를 별도로 백업한다.
        safety_backup = self.create_backup()

        original_contents = {
            filename: (self.data_dir / filename).read_bytes()
            for filename in BACKUP_FILES
        }

        restored_files: list[str] = []

        try:
            for filename in BACKUP_FILES:
                self.atomic_write(
                    self.data_dir / filename,
                    contents[filename],
                )
                restored_files.append(filename)

        except Exception as error:
            rollback_errors: list[str] = []

            for filename in reversed(restored_files):
                try:
                    self.atomic_write(
                        self.data_dir / filename,
                        original_contents[filename],
                    )
                except Exception:
                    rollback_errors.append(filename)

            if rollback_errors:
                raise ValidationError(
                    "자동 원상복구 실패. 안전 백업 파일: "
                    f"{safety_backup.file_path}"
                ) from error

            raise ValidationError(
                "복구 실패: 기존 데이터를 원상복구했습니다."
            ) from error

        return safety_backup