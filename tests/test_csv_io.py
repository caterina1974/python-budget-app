"""CSV 가져오기 및 내보내기 자동 테스트."""

import csv
import subprocess
import sys
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from budget_app.csv_io import (
    CSV_FIELDS,
    CsvManager,
    resolve_export_range,
)
from budget_app.services import BudgetService
from budget_app.validators import ValidationError


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class TestCsvIO(unittest.TestCase):
    """CSV 입출력 기능을 검증한다."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)
        self.data_dir = self.root / "data"

        self.service = BudgetService(self.data_dir)
        self.manager = CsvManager(self.service)

        self.sample_file = self.root / "sample.csv"
        self.export_file = self.root / "export.csv"

        self.rows = [
            [
                "2026-12-19",
                "expense",
                "food",
                "12000",
                "저녁 식사",
                "meal,dinner",
            ],
            [
                "2026-12-19",
                "expense",
                "transport",
                "3000",
                "지하철 교통비",
                "subway,transport",
            ],
            [
                "2026-12-20",
                "income",
                "salary",
                "100000",
                "추가 수입",
                "bonus",
            ],
            [
                "2026-12-20",
                "expense",
                "shopping",
                "25000",
                "생활용품 구매",
                "shopping,daily",
            ],
            [
                "2026-12-21",
                "expense",
                "education",
                "15000",
                "파이썬 교재 구매",
                "python,study",
            ],
        ]

        self.write_csv(self.rows)

    def write_csv(
        self,
        rows: list[list[str]],
        header: tuple[str, ...] = CSV_FIELDS,
        encoding: str = "utf-8",
    ) -> None:
        """테스트용 CSV 파일을 작성한다."""

        with self.sample_file.open(
            "w",
            encoding=encoding,
            newline="",
        ) as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)

    def read_csv(
        self,
        path: Path,
    ) -> list[dict[str, str]]:
        """CSV 데이터를 읽는다."""

        with path.open(
            "r",
            encoding="utf-8-sig",
            newline="",
        ) as file:
            return list(csv.DictReader(file))

    def import_sample(self) -> None:
        """정상 샘플 거래를 가져온다."""

        self.manager.import_csv(self.sample_file)

    def run_cli(
        self,
        *args: str,
    ) -> subprocess.CompletedProcess[str]:
        """테스트 전용 CLI 명령어를 실행한다."""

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
        """CLI 오류와 종료 코드를 확인한다."""

        self.assertEqual(result.returncode, 2)

        output = result.stdout + result.stderr

        self.assertIn("[오류]", output)
        self.assertNotIn("Traceback", output)

    def test_01_import_success(self) -> None:
        """정상 CSV 거래 5건을 가져온다."""

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.total_count, 5)
        self.assertEqual(result.success_count, 5)
        self.assertEqual(result.failure_count, 0)

    def test_02_import_persistence(self) -> None:
        """프로그램 재실행 후에도 거래가 유지된다."""

        self.import_sample()

        new_service = BudgetService(self.data_dir)

        transactions = list(
            new_service.list_transactions(10)
        )

        self.assertEqual(len(transactions), 5)

    def test_03_import_korean_and_tags(self) -> None:
        """한글 메모와 복수 태그를 보존한다."""

        self.import_sample()

        transactions = list(
            self.service.search_transactions(
                category="food"
            )
        )

        self.assertEqual(len(transactions), 1)
        self.assertEqual(
            transactions[0].memo,
            "저녁 식사",
        )
        self.assertEqual(
            transactions[0].tags,
            ["meal", "dinner"],
        )

    def test_04_import_summary(self) -> None:
        """가져온 거래의 월별 집계가 정확하다."""

        self.import_sample()

        summary = self.service.monthly_summary(
            "2026-12"
        )

        self.assertEqual(summary.transaction_count, 5)
        self.assertEqual(summary.total_income, 100000)
        self.assertEqual(summary.total_expense, 55000)
        self.assertEqual(summary.balance, 45000)

    def test_05_import_utf8_bom(self) -> None:
        """UTF-8 BOM이 포함된 CSV를 지원한다."""

        self.write_csv(
            self.rows,
            encoding="utf-8-sig",
        )

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.success_count, 5)
        self.assertEqual(result.failure_count, 0)

    def test_06_import_invalid_date(self) -> None:
        """존재하지 않는 날짜를 차단한다."""

        row = self.rows[0].copy()
        row[0] = "2026-02-30"

        self.write_csv([row])

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.success_count, 0)
        self.assertEqual(result.failure_count, 1)

    def test_07_import_negative_amount(self) -> None:
        """음수 금액을 차단한다."""

        row = self.rows[0].copy()
        row[3] = "-5000"

        self.write_csv([row])

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.failure_count, 1)

    def test_08_import_zero_amount(self) -> None:
        """0원 금액을 차단한다."""

        row = self.rows[0].copy()
        row[3] = "0"

        self.write_csv([row])

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.failure_count, 1)

    def test_09_import_text_amount(self) -> None:
        """문자로 입력된 금액을 차단한다."""

        row = self.rows[0].copy()
        row[3] = "abc"

        self.write_csv([row])

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.failure_count, 1)

    def test_10_import_invalid_type(self) -> None:
        """잘못된 거래 타입을 차단한다."""

        row = self.rows[0].copy()
        row[1] = "wrong"

        self.write_csv([row])

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.failure_count, 1)

    def test_11_import_unknown_category(self) -> None:
        """미등록 카테고리를 차단한다."""

        row = self.rows[0].copy()
        row[2] = "unknown"

        self.write_csv([row])

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.failure_count, 1)

    def test_12_import_missing_field(self) -> None:
        """필드가 누락된 거래를 차단한다."""

        row = self.rows[0][:-1]

        self.write_csv([row])

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.failure_count, 1)

    def test_13_import_mixed_rows(self) -> None:
        """정상 거래만 저장하고 실패 줄을 기록한다."""

        invalid = self.rows[0].copy()
        invalid[3] = "-1000"

        self.write_csv([
            self.rows[0],
            invalid,
            self.rows[2],
        ])

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.total_count, 3)
        self.assertEqual(result.success_count, 2)
        self.assertEqual(result.failure_count, 1)

        self.assertEqual(
            result.errors[0].line_number,
            3,
        )

        self.assertTrue(result.errors[0].reason)

        self.assertEqual(
            len(list(self.service.list_transactions())),
            2,
        )

    def test_14_import_missing_file(self) -> None:
        """존재하지 않는 CSV 파일을 차단한다."""

        with self.assertRaises(ValidationError):
            self.manager.import_csv(
                self.root / "not_found.csv"
            )

    def test_15_import_invalid_header(self) -> None:
        """잘못된 CSV 헤더를 차단한다."""

        self.write_csv(
            [],
            header=("date", "type", "amount"),
        )

        with self.assertRaises(ValidationError):
            self.manager.import_csv(
                self.sample_file
            )

    def test_16_import_empty_csv(self) -> None:
        """헤더만 있는 CSV를 정상 처리한다."""

        self.write_csv([])

        result = self.manager.import_csv(
            self.sample_file
        )

        self.assertEqual(result.total_count, 0)
        self.assertEqual(result.success_count, 0)
        self.assertEqual(result.failure_count, 0)

    def test_17_export_month(self) -> None:
        """월별 거래 5건을 내보낸다."""

        self.import_sample()

        result = self.manager.export_csv(
            self.export_file,
            month="2026-12",
        )

        self.assertEqual(result.exported_count, 5)
        self.assertTrue(self.export_file.is_file())
        self.assertEqual(
            len(self.read_csv(self.export_file)),
            5,
        )

    def test_18_export_date_range(self) -> None:
        """지정 날짜 범위의 거래만 내보낸다."""

        self.import_sample()

        result = self.manager.export_csv(
            self.export_file,
            start="2026-12-19",
            end="2026-12-20",
        )

        self.assertEqual(result.exported_count, 4)

        rows = self.read_csv(self.export_file)

        self.assertTrue(
            all(
                "2026-12-19" <= row["date"]
                <= "2026-12-20"
                for row in rows
            )
        )

    def test_19_export_empty_month(self) -> None:
        """거래가 없으면 헤더만 저장한다."""

        self.import_sample()

        result = self.manager.export_csv(
            self.export_file,
            month="2026-11",
        )

        self.assertEqual(result.exported_count, 0)

        content = self.export_file.read_text(
            encoding="utf-8"
        ).splitlines()

        self.assertEqual(
            content,
            [",".join(CSV_FIELDS)],
        )

    def test_20_export_data_integrity(self) -> None:
        """원본 CSV와 내보낸 CSV 데이터가 일치한다."""

        self.import_sample()

        self.manager.export_csv(
            self.export_file,
            month="2026-12",
        )

        original = self.read_csv(self.sample_file)
        exported = self.read_csv(self.export_file)

        self.assertCountEqual(original, exported)

    def test_21_export_latest_first(self) -> None:
        """내보낸 거래는 최신 날짜순으로 정렬된다."""

        self.import_sample()

        self.manager.export_csv(
            self.export_file,
            month="2026-12",
        )

        rows = self.read_csv(self.export_file)
        dates = [row["date"] for row in rows]

        self.assertEqual(
            dates,
            sorted(dates, reverse=True),
        )

    def test_22_export_invalid_period(self) -> None:
        """잘못된 내보내기 기간을 차단한다."""

        cases = [
            {},
            {"start": "2026-12-01"},
            {"end": "2026-12-31"},
            {"month": "2026-13"},
            {
                "start": "2026-12-31",
                "end": "2026-12-01",
            },
            {
                "month": "2026-12",
                "start": "2026-12-01",
                "end": "2026-12-31",
            },
        ]

        for case in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValidationError):
                    self.manager.export_csv(
                        self.export_file,
                        **case,
                    )

        self.assertFalse(self.export_file.exists())

    def test_23_export_invalid_extension(self) -> None:
        """CSV가 아닌 확장자를 차단한다."""

        with self.assertRaises(ValidationError):
            self.manager.export_csv(
                self.root / "export.txt",
                month="2026-12",
            )

    def test_24_month_range_and_leap_year(self) -> None:
        """월별 마지막 날짜와 윤년을 검증한다."""

        cases = [
            ("2026-12", "2026-12-31"),
            ("2026-11", "2026-11-30"),
            ("2026-02", "2026-02-28"),
            ("2028-02", "2028-02-29"),
        ]

        for month, last_day in cases:
            with self.subTest(month=month):
                self.assertEqual(
                    resolve_export_range(month=month),
                    (f"{month}-01", last_day),
                )

    def test_25_export_atomic_failure(self) -> None:
        """저장 실패 시 기존 CSV 파일을 보호한다."""

        self.import_sample()

        self.export_file.write_text(
            "기존 CSV 데이터",
            encoding="utf-8",
        )

        original = self.export_file.read_bytes()

        with patch(
            "budget_app.csv_io.os.replace",
            side_effect=OSError("저장 실패 테스트"),
        ):
            with self.assertRaises(OSError):
                self.manager.export_csv(
                    self.export_file,
                    month="2026-12",
                )

        self.assertEqual(
            self.export_file.read_bytes(),
            original,
        )

        self.assertEqual(
            list(self.root.glob(".export.csv.*.tmp")),
            [],
        )

    def test_26_cli_import_success(self) -> None:
        """CLI CSV 가져오기 명령어를 검증한다."""

        result = self.run_cli(
            "import",
            "-file",
            str(self.sample_file),
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn(
            "가져오기 성공: 5건",
            result.stdout,
        )
        self.assertIn(
            "가져오기 실패: 0건",
            result.stdout,
        )

    def test_27_cli_import_partial_failure(self) -> None:
        """일부 실패 시 정상 거래와 종료 코드를 확인한다."""

        invalid = self.rows[0].copy()
        invalid[3] = "-1000"

        self.write_csv([
            self.rows[0],
            invalid,
        ])

        result = self.run_cli(
            "import",
            "-file",
            str(self.sample_file),
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn(
            "가져오기 성공: 1건",
            result.stdout,
        )
        self.assertIn(
            "가져오기 실패: 1건",
            result.stdout,
        )
        self.assertNotIn(
            "Traceback",
            result.stdout + result.stderr,
        )

        self.assertEqual(
            len(list(self.service.list_transactions())),
            1,
        )

    def test_28_cli_export_success(self) -> None:
        """CLI CSV 내보내기 명령어를 검증한다."""

        self.import_sample()

        result = self.run_cli(
            "export",
            "-file",
            str(self.export_file),
            "-month",
            "2026-12",
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn(
            "내보내기 건수: 5건",
            result.stdout,
        )
        self.assertTrue(self.export_file.exists())

    def test_29_cli_error_handling(self) -> None:
        """CLI 오류 메시지와 종료 코드를 검증한다."""

        cases = [
            (
                "import",
                "-file",
                str(self.root / "missing.csv"),
            ),
            (
                "export",
                "-file",
                str(self.export_file),
            ),
            (
                "export",
                "-file",
                str(self.export_file),
                "-month",
                "2026-13",
            ),
        ]

        for args in cases:
            with self.subTest(args=args):
                self.assert_cli_error(
                    self.run_cli(*args)
                )

    def test_30_cli_double_dash(self) -> None:
        """이중 하이픈 CSV 옵션을 검증한다."""

        imported = self.run_cli(
            "import",
            "--file",
            str(self.sample_file),
        )

        self.assertEqual(imported.returncode, 0)

        exported = self.run_cli(
            "export",
            "--file",
            str(self.export_file),
            "--month",
            "2026-12",
        )

        self.assertEqual(exported.returncode, 0)
        self.assertIn(
            "내보내기 건수: 5건",
            exported.stdout,
        )


if __name__ == "__main__":
    unittest.main()