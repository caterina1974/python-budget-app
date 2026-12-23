"""거래 수정·삭제 시 잠금과 변경 직전 ZIP 백업을 검증한다."""

import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from budget_app.backup import BackupManager
from budget_app.locking import file_lock
from budget_app.models import Transaction, generate_id
from budget_app.repository import StorageError, TransactionRepository, initialize_data


class TestAutoBackup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = Path(temp.name) / "ledger"
        initialize_data(self.data)
        self.repo = TransactionRepository(self.data)
        self.path = self.data / "transactions.jsonl"
        self.lock = self.path.with_suffix(".lock")
        self.folder = self.data / "backups" / "auto"
        self.tx = Transaction(
            id=generate_id(), type="expense", date="2026-12-23",
            amount=10000, category="food", memo="점심", tags=["meal"],
        )
        self.repo.add(self.tx)
        self.original = self.path.read_bytes()
        self.changed = replace(self.tx, amount=12000)

    def check_snapshot(self):
        archives = list(self.folder.glob("*.zip"))
        self.assertEqual(len(archives), 1)
        contents = BackupManager(self.data, self.folder).verify_backup(archives[0])
        self.assertEqual(contents["transactions.jsonl"], self.original)
        self.assertFalse(self.lock.exists())

    def test_snapshot_before_update(self):
        self.assertTrue(self.repo.update(self.changed))
        self.assertEqual(self.repo.get(self.tx.id).amount, 12000)
        self.check_snapshot()

    def test_snapshot_before_delete(self):
        self.assertTrue(self.repo.delete(self.tx.id))
        self.assertIsNone(self.repo.get(self.tx.id))
        self.check_snapshot()

    def test_add_and_missing_id_skip_backup(self):
        missing = replace(self.tx, id=generate_id())
        self.assertFalse(self.repo.update(missing))
        self.assertFalse(self.repo.delete(missing.id))
        self.assertEqual(list(self.folder.glob("*.zip")), [])
        self.assertEqual(self.path.read_bytes(), self.original)
        self.assertFalse(self.lock.exists())

    def check_failure(self, method):
        for change, arg in (
            (self.repo.update, self.changed),
            (self.repo.delete, self.tx.id),
        ):
            with self.subTest(action=change.__name__):
                with patch.object(BackupManager, method, side_effect=OSError("test")) as fail:
                    with self.assertRaisesRegex(StorageError, "자동 백업"):
                        change(arg)
                    self.assertTrue(fail.called)
                self.assertEqual(self.path.read_bytes(), self.original)
                self.assertFalse(self.lock.exists())

    def test_creation_failure_preserves_original(self):
        self.check_failure("create_backup")

    def test_verification_failure_preserves_original(self):
        self.check_failure("verify_backup")

    def test_lock_conflict_skips_backup(self):
        with file_lock(self.lock):
            with patch.object(BackupManager, "create_backup") as create:
                with self.assertRaises(StorageError):
                    self.repo.update(self.changed)
                with self.assertRaises(StorageError):
                    self.repo.delete(self.tx.id)
                create.assert_not_called()
            self.assertTrue(self.lock.exists())
        self.assertEqual(self.path.read_bytes(), self.original)
        self.assertFalse(self.lock.exists())
