
"""JSONL 기반 파일 저장소 및 스트리밍 처리."""

import json
import os
import tempfile

from pathlib import Path
from typing import Any
from collections.abc import Iterable, Iterator

from .models import Transaction
from .backup import BackupManager
from .locking import file_lock, LockConflictError
from contextlib import contextmanager


DEFAULT_CATEGORIES = (
    "food",
    "transport",
    "rent",
    "salary",
    "shopping",
    "medical",
    "education",
    "utilities",
    "leisure",
    "other",
)


class StorageError(RuntimeError):
    """저장소 처리 중 발생하는 오류."""

    pass


class JsonlStore:
    """JSONL 파일을 관리하는 공통 저장소."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)

    def initialize(self) -> None:
        """저장 폴더와 파일을 자동 생성한다."""
        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        self.path.touch(exist_ok=True)

    def iter_records(self) -> Iterator[dict[str, Any]]:
        """JSONL 데이터를 한 줄씩 읽는다."""
        self.initialize()

        with self.path.open(
            "r", encoding="utf-8"
        ) as file:
            for line_number, line in enumerate(file, 1):
                if not line.strip():
                    continue

                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    raise StorageError(
                        f"{self.path.name}의 "
                        f"{line_number}번째 줄이 손상되었습니다. "
                        "백업 파일을 확인하세요."
                    ) from None

                if not isinstance(record, dict):
                    raise StorageError(
                        f"{self.path.name}의 "
                        f"{line_number}번째 줄이 "
                        "올바른 객체 형식이 아닙니다."
                    )

                yield record

    def write_all(
        self,
        records: Iterable[dict[str, Any]],
    ) -> None:
        """임시 파일을 이용해 원자적으로 저장한다."""
        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temp_path: Path | None = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=self.path.parent,
                prefix=f".{self.path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temp_file:

                temp_path = Path(temp_file.name)

                for record in records:
                    temp_file.write(
                        json.dumps(
                            record,
                            ensure_ascii=False,
                        ) + "\n"
                    )

                temp_file.flush()
                os.fsync(temp_file.fileno())

            os.replace(temp_path, self.path)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)


class TransactionRepository:
    """거래 데이터 전용 저장소."""

    def __init__(self, data_dir: Path) -> None:
        self.store = JsonlStore(
            Path(data_dir) / "transactions.jsonl"
        )

    def iter_transactions(self) -> Iterator[Transaction]:
        """거래 데이터를 제너레이터로 반환한다."""
        for record in self.store.iter_records():
            try:
                transaction = Transaction.from_dict(record)
            except (TypeError, ValueError):
                raise StorageError(
                    "거래 데이터 구조가 올바르지 않습니다. "
                    "저장 파일 또는 백업을 확인하세요."
                ) from None

            yield transaction

    def get(self, transaction_id: str) -> Transaction | None:
        """ID로 거래 한 건을 찾는다."""
        for transaction in self.iter_transactions():
            if transaction.id == transaction_id:
                return transaction

        return None

    @contextmanager
    def _write_lock(self) -> Iterator[None]:
        """거래 조회부터 저장이 끝날 때까지 같은 잠금 파일을 사용한다."""
        lock_path = self.store.path.with_suffix(".lock")
        try:
            with file_lock(lock_path):
                yield
        except LockConflictError as error:
            raise StorageError(str(error)) from error

    def add(self, transaction: Transaction) -> None:
        """날짜 내림차순을 유지하면서 거래를 저장한다."""
        with self._write_lock():
            if self.get(transaction.id) is not None:
                raise StorageError(
                    f"이미 존재하는 거래 ID: {transaction.id}"
                )

            def records() -> Iterator[dict[str, Any]]:
                inserted = False

                for current in self.iter_transactions():
                    if not inserted and transaction.date >= current.date:
                        yield transaction.to_dict()
                        inserted = True

                    yield current.to_dict()

                if not inserted:
                    yield transaction.to_dict()

            self.store.write_all(records())

    def _backup_before_change(self) -> None:
        """거래 잠금을 유지한 채 변경 전 ZIP을 만들고 복구 가능한지 검사한다."""
        data_dir = self.store.path.parent
        if data_dir.resolve() == Path("data").resolve():
            backup_dir = Path("backups") / "auto"
        else:
            backup_dir = data_dir / "backups" / "auto"

        manager = BackupManager(data_dir=data_dir, backup_dir=backup_dir)
        try:
            result = manager.create_backup()
            manager.verify_backup(result.file_path)
        except Exception as error:
            raise StorageError(
                "자동 백업 생성 또는 검증 실패로 거래 변경을 중단했습니다. "
                f"원인: {error} (백업 폴더: {backup_dir})"
            ) from error

    def update(self, transaction: Transaction) -> bool:
        """거래를 수정하고 날짜순을 유지한다."""
        with self._write_lock():
            if self.get(transaction.id) is None:
                return False

            self._backup_before_change()

            def records() -> Iterator[dict[str, Any]]:
                inserted = False

                for current in self.iter_transactions():
                    if current.id == transaction.id:
                        continue

                    if not inserted and transaction.date >= current.date:
                        yield transaction.to_dict()
                        inserted = True

                    yield current.to_dict()

                if not inserted:
                    yield transaction.to_dict()

            self.store.write_all(records())
            return True

    def delete(self, transaction_id: str) -> bool:
        """ID에 해당하는 거래를 삭제한다."""
        with self._write_lock():
            if self.get(transaction_id) is None:
                return False

            self._backup_before_change()

            def records() -> Iterator[dict[str, Any]]:
                for transaction in self.iter_transactions():
                    if transaction.id != transaction_id:
                        yield transaction.to_dict()

            self.store.write_all(records())
            return True


def initialize_data(data_dir: Path) -> None:
    """프로그램 실행에 필요한 저장 파일을 초기화한다."""
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)

    for filename in (
        "transactions.jsonl",
        "categories.jsonl",
        "budgets.jsonl",
        "recurring.jsonl",
    ):
        JsonlStore(data_dir / filename).initialize()

    category_store = JsonlStore(
        data_dir / "categories.jsonl"
    )

    if not any(category_store.iter_records()):
        category_store.write_all(
            {"name": name}
            for name in DEFAULT_CATEGORIES
        )
