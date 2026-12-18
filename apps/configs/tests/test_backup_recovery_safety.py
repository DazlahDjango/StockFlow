from __future__ import annotations

import gzip
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase

from apps.configs.exceptions import BackupExecutionError, BackupVerificationError, PitrError, RecoveryExecutionError, RecoveryPreflightError, RecoveryPromotionError, TenantRestoreError, WalArchiveError
from apps.configs.services.backup.dump import collect_wal_directory, decompress_payload, drop_scratch_database, dump_tenant_subset, restore_dump_to_scratch
from apps.configs.services.backup.orchestrator import create_backup
from apps.configs.services.backup.verify import verify_backup_restore, verify_manifest
from apps.configs.services.recovery.full import FullRestoreContext, execute_restore
from apps.configs.services.recovery.pitr import PitrContext, execute_pitr, filter_wal_segments
from apps.configs.services.recovery.promote import promote_restore
from apps.configs.services.recovery.tenant_restore import TenantRestoreContext, execute_tenant_restore, validate_tenant_in_backup


class BackupRecoverySafetyTests(SimpleTestCase):
    def test_tenant_dump_fails_closed_without_running_pg_dump(self) -> None:
        with patch("apps.configs.services.backup.dump.subprocess.run") as run:
            with self.assertRaises(BackupExecutionError):
                dump_tenant_subset(tenant_id="tenant-123")

        run.assert_not_called()

    @patch("apps.configs.services.backup.orchestrator.assert_can_perform_action")
    def test_backup_creation_rejects_unimplemented_types_and_scopes(self, assert_permission) -> None:
        for backup_type, scope in (("incremental", "database"), ("full", "tenant"), ("full", "media")):
            with self.subTest(backup_type=backup_type, scope=scope):
                with self.assertRaises(BackupExecutionError):
                    create_backup(backup_type=backup_type, scope=scope, actor=object())

    @patch("apps.configs.services.backup.orchestrator.assert_can_perform_action")
    def test_database_backup_fails_closed_until_encrypted_repository_is_configured(self, assert_permission) -> None:
        with self.assertRaisesRegex(BackupExecutionError, "encrypted pgBackRest repository"):
            create_backup(actor=object())

    def test_scratch_restore_and_cleanup_are_disabled_without_isolated_target(self) -> None:
        with patch("apps.configs.services.backup.dump.subprocess.run") as run:
            with self.assertRaisesRegex(BackupExecutionError, "isolated staging"):
                restore_dump_to_scratch(dump_path="unused.dump", scratch_database="unused")
            with self.assertRaisesRegex(BackupExecutionError, "isolated staging"):
                drop_scratch_database(scratch_database="unused")

        run.assert_not_called()

    def test_restore_verification_fails_closed_without_isolated_target(self) -> None:
        with self.assertRaisesRegex(BackupVerificationError, "isolated staging"):
            verify_backup_restore(backup=SimpleNamespace(id=1), actor=object())

    @patch("apps.configs.services.backup.verify.build_adapter_for_backend")
    def test_manifest_without_checksum_does_not_pass_verification(self, build_adapter) -> None:
        build_adapter.return_value.exists.return_value = True
        manifest = SimpleNamespace(id=1, storage_backend=object(), object_key="backup.dump", checksum="")

        result = verify_manifest(manifest=manifest)

        self.assertFalse(result["passed"])
        self.assertFalse(result["checksum_verified"])
        self.assertEqual(result["error"], "checksum unavailable")

    @patch("apps.configs.services.recovery.tenant_restore.BackupManifestManager")
    def test_tenant_preflight_rejects_non_tenant_backup_before_storage_lookup(self, manager_class) -> None:
        backup = SimpleNamespace(id=1, scope="database", target_tenant_id="tenant-123")

        with self.assertRaises(RecoveryPreflightError):
            validate_tenant_in_backup(backup=backup, tenant_id="tenant-123")

        manager_class.assert_not_called()

    def test_wal_collection_fails_explicitly_until_an_archiver_is_configured(self) -> None:
        with self.assertRaisesRegex(WalArchiveError, "WAL collection is not implemented"):
            collect_wal_directory(output_dir="unused")

    def test_gzip_payload_decompresses_before_restore_verification(self) -> None:
        payload = b"PGDMP test data"

        self.assertEqual(decompress_payload(data=gzip.compress(payload), compression="gzip"), payload)

    def test_pitr_filter_does_not_claim_all_segments_cover_target_time(self) -> None:
        with self.assertRaises(PitrError):
            filter_wal_segments(segments=["wal/segment.wal"], target_time=SimpleNamespace())

    @patch("apps.configs.services.recovery.full.emit_failure")
    @patch("apps.configs.services.recovery.full.RestoreJobManager")
    def test_full_restore_is_marked_failed_instead_of_claiming_success(self, manager_class, emit_failure) -> None:
        restore_job = SimpleNamespace(id=1, mode="full_system")
        context = FullRestoreContext(restore_job_id=1, plan_id=None, source_backup_id=1, target="staging", correlation_id="corr")

        with self.assertRaises(RecoveryExecutionError):
            execute_restore(restore_job=restore_job, backup=object(), actor=object(), context=context)

        manager_class.return_value.mark_failed.assert_called_once()
        emit_failure.assert_called_once()

    @patch("apps.configs.services.recovery.pitr.emit_failure")
    @patch("apps.configs.services.recovery.pitr.RestoreJobManager")
    def test_pitr_is_marked_failed_until_wal_replay_exists(self, manager_class, emit_failure) -> None:
        restore_job = SimpleNamespace(id=1)
        context = PitrContext(restore_job_id=1, base_backup_id=1, target_time=SimpleNamespace(), correlation_id="corr")

        with self.assertRaises(RecoveryExecutionError):
            execute_pitr(restore_job=restore_job, target_time=context.target_time, actor=object(), context=context)

        manager_class.return_value.mark_failed.assert_called_once()
        emit_failure.assert_called_once()

    @patch("apps.configs.services.recovery.tenant_restore.emit_failure")
    @patch("apps.configs.services.recovery.tenant_restore.RestoreJobManager")
    def test_tenant_restore_is_marked_failed_instead_of_claiming_imported_rows(self, manager_class, emit_failure) -> None:
        restore_job = SimpleNamespace(id=1)
        context = TenantRestoreContext(restore_job_id=1, source_backup_id=1, tenant_id="tenant-123", correlation_id="corr")

        with self.assertRaises(TenantRestoreError):
            execute_tenant_restore(restore_job=restore_job, source_backup=object(), tenant_id="tenant-123", actor=object(), context=context)

        manager_class.return_value.mark_failed.assert_called_once()
        emit_failure.assert_called_once()

    @patch("apps.configs.services.recovery.promote.assert_can_perform_action")
    def test_promotion_is_disabled_until_it_performs_a_real_cutover(self, assert_permission) -> None:
        with self.assertRaises(RecoveryPromotionError):
            promote_restore(restore_job=SimpleNamespace(id=1), actor=object())

        assert_permission.assert_called_once()
