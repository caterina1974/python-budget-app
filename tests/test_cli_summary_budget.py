
"""월별 요약 및 예산 관리 CLI 자동 테스트."""

import subprocess
import sys
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from budget_app.services import BudgetService


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class TestCliSummaryBudget(unittest.TestCase):

    def setUp(self) -> None:
        """독립적인 테스트 데이터 환경을 준비한다."""

        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.data_dir = Path(self.temp_dir.name) / "data"

        self.service = BudgetService(self.data_dir)

        self.service.add_transaction(
            date="2026-12-17",
            type="income",
            category="salary",
            amount=3000000,
        )

        self.service.add_transaction(
            date="2026-12-18",
            type="expense",
            category="food",
            amount=18000,
        )

        self.service.add_transaction(
            date="2026-12-18",
            type="expense",
            category="transport",
            amount=5000,
        )

    def run_cli(
        self,
        *args: str,
    ) -> subprocess.CompletedProcess[str]:
        """실제 CLI 명령어를 별도 프로세스로 실행한다."""

        return subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                "-m",
                "budget_app",
                "-data-dir",
                str(self.data_dir),
                *args,
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
        )

    def assert_cli_error(
        self,
        result: subprocess.CompletedProcess[str],
    ) -> None:
        """입력 오류 메시지와 종료 코드를 검증한다."""

        self.assertEqual(result.returncode, 2)
        self.assertIn("[오류]", result.stderr)
        self.assertIn("[힌트]", result.stderr)

        self.assertNotIn(
            "Traceback",
            result.stdout + result.stderr,
        )

    def test_01_summary_help(self) -> None:
        """월별 요약 도움말을 확인한다."""

        result = self.run_cli("summary", "-help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("-month", result.stdout)
        self.assertIn("-top", result.stdout)

    def test_02_budget_help(self) -> None:
        """예산 관리 도움말을 확인한다."""

        result = self.run_cli("budget", "-help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("set", result.stdout)
        self.assertIn("get", result.stdout)

    def test_03_summary_success(self) -> None:
        """월별 수입, 지출 및 잔액을 출력한다."""

        result = self.run_cli(
            "summary",
            "-month",
            "2026-12",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("3,000,000원", result.stdout)
        self.assertIn("23,000원", result.stdout)
        self.assertIn("2,977,000원", result.stdout)
        self.assertIn("food", result.stdout)
        self.assertIn("transport", result.stdout)

    def test_04_summary_top_one(self) -> None:
        """지출 상위 1개 카테고리만 출력한다."""

        result = self.run_cli(
            "summary",
            "-month",
            "2026-12",
            "-top",
            "1",
        )

        self.assertEqual(result.returncode, 0)

        heading = "[지출 상위 1개 카테고리]"

        self.assertIn(heading, result.stdout)

        top_section = result.stdout.split(
            heading, 1
        )[1].split(
            "[월별 예산 현황]", 1
        )[0]

        self.assertIn("food", top_section)
        self.assertNotIn("transport", top_section)

    def test_05_summary_empty_month(self) -> None:
        """거래가 없는 월의 안내 메시지를 확인한다."""

        result = self.run_cli(
            "summary",
            "-month",
            "2026-11",
        )

        self.assertEqual(result.returncode, 0)

        self.assertIn(
            "해당 월의 거래 데이터가 없습니다.",
            result.stdout,
        )

    def test_06_summary_invalid_month(self) -> None:
        """잘못된 월 입력을 차단한다."""

        result = self.run_cli(
            "summary",
            "-month",
            "2026-13",
        )

        self.assert_cli_error(result)

    def test_07_summary_invalid_top(self) -> None:
        """잘못된 상위 조회 개수를 차단한다."""

        for top in ("0", "-1", "abc"):
            with self.subTest(top=top):

                result = self.run_cli(
                    "summary",
                    "-month",
                    "2026-12",
                    "-top",
                    top,
                )

                self.assert_cli_error(result)

    def test_08_budget_set_get(self) -> None:
        """CLI 예산 설정 및 조회를 검증한다."""

        result = self.run_cli(
            "budget",
            "set",
            "-month",
            "2026-12",
            "-amount",
            "30000",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("예산 설정 완료", result.stdout)

        result = self.run_cli(
            "budget",
            "get",
            "-month",
            "2026-12",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("30,000원", result.stdout)

    def test_09_budget_missing(self) -> None:
        """미설정 예산 조회는 정상 종료한다."""

        result = self.run_cli(
            "budget",
            "get",
            "-month",
            "2026-11",
        )

        self.assertEqual(result.returncode, 0)

        self.assertIn(
            "설정된 예산이 없습니다.",
            result.stdout,
        )

    def test_10_budget_invalid_amount(self) -> None:
        """잘못된 예산 금액을 차단한다."""

        self.service.set_budget("2026-12", 20000)

        for amount in ("0", "-10000", "abc"):
            with self.subTest(amount=amount):

                result = self.run_cli(
                    "budget",
                    "set",
                    "-month",
                    "2026-12",
                    "-amount",
                    amount,
                )

                self.assert_cli_error(result)

        saved = self.service.get_budget("2026-12")

        self.assertIsNotNone(saved)
        self.assertEqual(saved.amount, 20000)

    def test_11_over_budget_warning(self) -> None:
        """예산 초과 경고와 사용률을 확인한다."""

        self.service.set_budget("2026-12", 20000)

        result = self.run_cli(
            "summary",
            "-month",
            "2026-12",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("115.0%", result.stdout)
        self.assertIn("[경고]", result.stdout)
        self.assertIn("3,000원 초과", result.stdout)

    def test_12_under_budget(self) -> None:
        """예산 범위 내 정상 지출을 확인한다."""

        self.service.set_budget("2026-12", 30000)

        result = self.run_cli(
            "summary",
            "-month",
            "2026-12",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("76.7%", result.stdout)
        self.assertIn("7,000원", result.stdout)
        self.assertIn("[정상]", result.stdout)
        self.assertNotIn("[경고]", result.stdout)

    def test_13_exact_budget(self) -> None:
        """예산 100% 사용 시 초과 경고가 없어야 한다."""

        self.service.set_budget("2026-12", 23000)

        result = self.run_cli(
            "summary",
            "-month",
            "2026-12",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("100.0%", result.stdout)

        self.assertIn(
            "예산을 100% 사용했습니다.",
            result.stdout,
        )

        self.assertNotIn("[경고]", result.stdout)

    def test_14_double_dash_options(self) -> None:
        """이중 하이픈 옵션도 정상 동작한다."""

        result = self.run_cli(
            "budget",
            "set",
            "--month",
            "2026-12",
            "--amount",
            "30000",
        )

        self.assertEqual(result.returncode, 0)

        result = self.run_cli(
            "summary",
            "--month",
            "2026-12",
            "--top",
            "1",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("30,000원", result.stdout)


if __name__ == "__main__":
    unittest.main()
