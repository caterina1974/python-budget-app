
"""예외 처리, 실행 로그 및 시간 측정 데코레이터."""

import logging
import sys

from functools import wraps
from pathlib import Path
from time import perf_counter
from typing import Callable, ParamSpec

from .repository import StorageError
from .validators import ValidationError


P = ParamSpec("P")

logger = logging.getLogger("budget_app")


def configure_logging() -> None:
    """로그 파일 저장 환경을 설정한다."""

    log_dir = Path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=log_dir / "app.log",
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


def command_handler(
    func: Callable[P, int],
) -> Callable[P, int]:
    """명령어의 공통 실행 기능을 처리한다."""

    @wraps(func)
    def wrapper(
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> int:

        started = perf_counter()
        exit_code = 1

        try:
            configure_logging()

            logger.info(
                "실행 시작: %s", func.__name__
            )

            exit_code = func(*args, **kwargs)

        except ValidationError as error:
            print(f"[오류] {error}", file=sys.stderr)
            print(
                "[힌트] 입력값과 명령어 도움말을 확인하세요.",
                file=sys.stderr,
            )
            logger.warning("입력 검증 실패")
            exit_code = 2

        except (StorageError, OSError, UnicodeError) as error:
            print(f"[오류] {error}", file=sys.stderr)
            print(
                "[힌트] 파일 경로, 접근 권한 및 백업을 확인하세요.",
                file=sys.stderr,
            )
            logger.error("저장소 처리 실패")
            exit_code = 1

        except (KeyboardInterrupt, EOFError):
            print("\n[안내] 실행이 취소되었습니다.")
            logger.warning("사용자 실행 취소")
            exit_code = 130

        except Exception as error:
            print(
                f"[오류] 프로그램 처리 실패: {type(error).__name__}",
                file=sys.stderr,
            )
            print(
                "[힌트] 저장 데이터와 프로그램 설정을 확인하세요.",
                file=sys.stderr,
            )
            logger.error(
                "예상하지 못한 오류: %s",
                type(error).__name__,
            )
            exit_code = 1

        finally:
            elapsed = perf_counter() - started

            logger.info(
                "실행 종료: %s | 종료 코드=%d | %.6f초",
                func.__name__,
                exit_code,
                elapsed,
            )

        return exit_code

    return wrapper
