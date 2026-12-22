import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from budget_app.backup import BACKUP_FILES, BackupManager
from budget_app.services import BudgetService
from budget_app.validators import ValidationError


class TestBackup(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)
        self.data_dir = self.root / "data"
        self.backup_dir = self.root / "backups"

        service = BudgetService(self.data_dir)
        service.add_transaction(
            date="2026-12-18",
            type="expense",
            category="food",
            amount=18000,
        )

        self.manager = BackupManager(
            self.data_dir,
            self.backup_dir,
        )

    def test_create_backup(self):
        result = self.manager.create_backup()
        self.assertTrue(Path(result.file_path).is_file())
        self.assertEqual(result.file_count, 4)
        self.assertGreater(result.backup_size, 0)

    def test_backup_contents(self):
        result = self.manager.create_backup()

        with zipfile.ZipFile(result.file_path) as archive:
            self.assertEqual(
                set(archive.namelist()),
                set(BACKUP_FILES) | {"manifest.json"},
            )
            self.assertIsNone(archive.testzip())

            for name in BACKUP_FILES:
                self.assertEqual(
                    archive.read(name),
                    (self.data_dir / name).read_bytes(),
                )

    def test_unique_backup_names(self):
        first = self.manager.create_backup()
        second = self.manager.create_backup()

        self.assertNotEqual(
            first.file_path,
            second.file_path,
        )
        self.assertTrue(Path(first.file_path).exists())
        self.assertTrue(Path(second.file_path).exists())

    def test_empty_backup_list(self):
        self.assertEqual(self.manager.list_backups(), [])

    def test_backup_list(self):
        self.manager.create_backup()
        second = self.manager.create_backup()

        items = self.manager.list_backups()

        self.assertEqual(len(items), 2)
        self.assertEqual(
            items[0]["file_name"],
            Path(second.file_path).name,
        )

    def test_restore_backup(self):
        result = self.manager.create_backup()

        original = {
            name: (self.data_dir / name).read_bytes()
            for name in BACKUP_FILES
        }

        (self.data_dir / "transactions.jsonl").write_bytes(b"")
        self.manager.restore_backup(result.file_path)

        for name, content in original.items():
            self.assertEqual(
                (self.data_dir / name).read_bytes(),
                content,
            )

    def test_restore_creates_safety_backup(self):
        result = self.manager.create_backup()
        safety = self.manager.restore_backup(result.file_path)

        self.assertTrue(Path(safety.file_path).is_file())
        self.assertNotEqual(result.file_path, safety.file_path)

    def test_missing_backup_file(self):
        with self.assertRaises(ValidationError):
            self.manager.restore_backup(
                self.root / "missing.zip"
            )

    def test_invalid_zip(self):
        path = self.root / "invalid.zip"
        path.write_bytes(b"Invalid ZIP")

        with self.assertRaises(ValidationError):
            self.manager.restore_backup(path)

    def test_tampered_backup_preserves_data(self):
        result = self.manager.create_backup()
        path = self.root / "tampered.zip"

        original = {
            name: (self.data_dir / name).read_bytes()
            for name in BACKUP_FILES
        }

        with zipfile.ZipFile(result.file_path) as source:
            with zipfile.ZipFile(path, "w") as target:
                for name in source.namelist():
                    content = source.read(name)

                    if name == "transactions.jsonl":
                        content += b"changed"

                    target.writestr(name, content)

        with self.assertRaises(ValidationError):
            self.manager.restore_backup(path)

        for name, content in original.items():
            self.assertEqual(
                (self.data_dir / name).read_bytes(),
                content,
            )

    def test_restore_failure_rolls_back(self):
        from unittest.mock import patch

        result = self.manager.create_backup()

        (self.data_dir / "transactions.jsonl").write_bytes(b"")

        original = {
            name: (self.data_dir / name).read_bytes()
            for name in BACKUP_FILES
        }

        real_write = self.manager.atomic_write
        calls = 0

        def failing_write(path, content):
            nonlocal calls
            calls += 1

            if calls == 2:
                raise OSError("Simulated write failure")

            real_write(path, content)

        with patch.object(
            self.manager,
            "atomic_write",
            side_effect=failing_write,
        ):
            with self.assertRaises(ValidationError):
                self.manager.restore_backup(result.file_path)

        for name, content in original.items():
            self.assertEqual(
                (self.data_dir / name).read_bytes(),
                content,
            )

        self.assertEqual(len(self.manager.list_backups()), 2)
