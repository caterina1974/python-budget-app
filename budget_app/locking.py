"""거래 파일의 동시 변경을 방지하는 잠금 모듈."""

import os
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Iterator


class LockConflictError(RuntimeError):
    """다른 작업이 저장소를 사용 중인 경우."""


@contextmanager
def file_lock(path: Path) -> Iterator[None]:
    """잠금 파일을 독점 생성하고 작업 종료 후 제거한다."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        fd = os.open(
            path,
            os.O_CREAT | os.O_EXCL | os.O_WRONLY,
            0o600,
        )
    except FileExistsError:
        raise LockConflictError(
            "다른 변경 작업이 진행 중입니다. "
            "잠시 후 다시 시도하세요."
        ) from None

    try:
        try:
            os.write(fd, str(os.getpid()).encode("ascii"))
        finally:
            os.close(fd)

        yield

    finally:
        path.unlink(missing_ok=True)
