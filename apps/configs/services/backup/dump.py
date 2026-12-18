from __future__ import annotations

import base64
import gzip
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from typing import Any

from django.db import connection

from apps.configs.constants import BackupScope, BackupType, CompressionAlgorithm, ConfigDefaults
from apps.configs.exceptions import BackupExecutionError
from apps.configs.utils import compute_file_checksum, human_bytes, now, sanitize_error_message


@dataclass
class DumpResult:
    backup_type: str
    scope: str
    payload_bytes: int
    checksum: str
    checksum_algorithm: str
    compression: str
    temporary_path: str
    metadata: dict[str, Any] = field(default_factory=dict)


def _db_connection_params() -> dict[str, Any]:
    settings_dict = connection.settings_dict
    return {"name": settings_dict.get("NAME", ""), "user": settings_dict.get("USER", ""), "password": settings_dict.get("PASSWORD", ""), "host": settings_dict.get("HOST", "") or "localhost", "port": str(settings_dict.get("PORT", "") or "5432")}


def _pg_dump_binary() -> str:
    for candidate in ("pg_dump", "/usr/bin/pg_dump", "/usr/local/bin/pg_dump"):
        if shutil.which(candidate) or os.path.isfile(candidate):
            return candidate
    return "pg_dump"


def _pg_restore_binary() -> str:
    for candidate in ("pg_restore", "/usr/bin/pg_restore", "/usr/local/bin/pg_restore"):
        if shutil.which(candidate) or os.path.isfile(candidate):
            return candidate
    return "pg_restore"


def _psql_binary() -> str:
    for candidate in ("psql", "/usr/bin/psql", "/usr/local/bin/psql"):
        if shutil.which(candidate) or os.path.isfile(candidate):
            return candidate
    return "psql"


def _pg_env() -> dict[str, str]:
    params = _db_connection_params()
    env = dict(os.environ)
    env["PGPASSWORD"] = str(params["password"] or "")
    return env


def _compress_file(*, source_path: str, compression: str) -> str:
    if compression == CompressionAlgorithm.NONE.value:
        return source_path
    if compression == CompressionAlgorithm.GZIP.value:
        target_path = f"{source_path}.gz"
        with open(source_path, "rb") as source_handle, gzip.open(target_path, "wb", compresslevel=6) as target_handle:
            shutil.copyfileobj(source_handle, target_handle)
        os.remove(source_path)
        return target_path
    if compression in (CompressionAlgorithm.ZSTD.value, CompressionAlgorithm.LZ4.value):
        binary = shutil.which(compression)
        if not binary:
            return source_path
        target_path = f"{source_path}.{compression}"
        with open(source_path, "rb") as source_handle, open(target_path, "wb") as target_handle:
            process = subprocess.run([binary, "-c"], stdin=source_handle, stdout=target_handle, stderr=subprocess.PIPE)
            if process.returncode != 0:
                raise BackupExecutionError(f"{compression} compression failed: {process.stderr.decode('utf-8', errors='ignore')}.")
        os.remove(source_path)
        return target_path
    return source_path


def dump_full_database(*, compression: str = ConfigDefaults.BACKUP_DEFAULT_COMPRESSION) -> DumpResult:
    params = _db_connection_params()
    with tempfile.NamedTemporaryFile(prefix="configs_backup_", suffix=".dump", delete=False) as handle:
        dump_path = handle.name
    try:
        command = [_pg_dump_binary(), "-Fc", "-Z", "0", "-h", params["host"], "-p", params["port"], "-U", params["user"], "-f", dump_path, params["name"]]
        process = subprocess.run(command, env=_pg_env(), capture_output=True, text=True, timeout=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)
        if process.returncode != 0:
            raise BackupExecutionError(f"pg_dump failed: {sanitize_error_message(process.stderr)}.")
        compressed_path = _compress_file(source_path=dump_path, compression=compression)
        size = os.path.getsize(compressed_path)
        checksum = compute_file_checksum(compressed_path, algorithm=ConfigDefaults.CHECKSUM_ALGORITHM)
        return DumpResult(backup_type=BackupType.FULL.value, scope=BackupScope.DATABASE.value, payload_bytes=size, checksum=checksum, checksum_algorithm=ConfigDefaults.CHECKSUM_ALGORITHM, compression=compression, temporary_path=compressed_path, metadata={"database": params["name"], "format": "custom", "human_size": human_bytes(size)})
    except Exception:
        if os.path.exists(dump_path):
            os.remove(dump_path)
        raise


def dump_schema_only(*, compression: str = ConfigDefaults.BACKUP_DEFAULT_COMPRESSION) -> DumpResult:
    params = _db_connection_params()
    with tempfile.NamedTemporaryFile(prefix="configs_backup_schema_", suffix=".sql", delete=False) as handle:
        dump_path = handle.name
    try:
        command = [_pg_dump_binary(), "-Fp", "-s", "-h", params["host"], "-p", params["port"], "-U", params["user"], "-f", dump_path, params["name"]]
        process = subprocess.run(command, env=_pg_env(), capture_output=True, text=True, timeout=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)
        if process.returncode != 0:
            raise BackupExecutionError(f"pg_dump schema failed: {sanitize_error_message(process.stderr)}.")
        compressed_path = _compress_file(source_path=dump_path, compression=compression)
        size = os.path.getsize(compressed_path)
        checksum = compute_file_checksum(compressed_path, algorithm=ConfigDefaults.CHECKSUM_ALGORITHM)
        return DumpResult(backup_type=BackupType.FULL.value, scope=BackupScope.DATABASE.value, payload_bytes=size, checksum=checksum, checksum_algorithm=ConfigDefaults.CHECKSUM_ALGORITHM, compression=compression, temporary_path=compressed_path, metadata={"database": params["name"], "format": "plain", "schema_only": True})
    except Exception:
        if os.path.exists(dump_path):
            os.remove(dump_path)
        raise


def dump_data_only(*, compression: str = ConfigDefaults.BACKUP_DEFAULT_COMPRESSION) -> DumpResult:
    params = _db_connection_params()
    with tempfile.NamedTemporaryFile(prefix="configs_backup_data_", suffix=".dump", delete=False) as handle:
        dump_path = handle.name
    try:
        command = [_pg_dump_binary(), "-Fc", "-a", "-Z", "0", "-h", params["host"], "-p", params["port"], "-U", params["user"], "-f", dump_path, params["name"]]
        process = subprocess.run(command, env=_pg_env(), capture_output=True, text=True, timeout=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)
        if process.returncode != 0:
            raise BackupExecutionError(f"pg_dump data failed: {sanitize_error_message(process.stderr)}.")
        compressed_path = _compress_file(source_path=dump_path, compression=compression)
        size = os.path.getsize(compressed_path)
        checksum = compute_file_checksum(compressed_path, algorithm=ConfigDefaults.CHECKSUM_ALGORITHM)
        return DumpResult(backup_type=BackupType.FULL.value, scope=BackupScope.DATABASE.value, payload_bytes=size, checksum=checksum, checksum_algorithm=ConfigDefaults.CHECKSUM_ALGORITHM, compression=compression, temporary_path=compressed_path, metadata={"database": params["name"], "format": "custom", "data_only": True})
    except Exception:
        if os.path.exists(dump_path):
            os.remove(dump_path)
        raise


def dump_tenant_subset(*, tenant_id: str, compression: str = ConfigDefaults.BACKUP_DEFAULT_COMPRESSION) -> DumpResult:
    params = _db_connection_params()
    if not tenant_id:
        raise BackupExecutionError("Tenant id is required for a tenant backup.")
    with tempfile.NamedTemporaryFile(prefix=f"configs_backup_tenant_{tenant_id}_", suffix=".dump", delete=False) as handle:
        dump_path = handle.name
    try:
        command = [_pg_dump_binary(), "-Fc", "-Z", "0", "--column-inserts", "--table=*", "-h", params["host"], "-p", params["port"], "-U", params["user"], "-f", dump_path, params["name"]]
        process = subprocess.run(command, env=_pg_env(), capture_output=True, text=True, timeout=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)
        if process.returncode != 0:
            raise BackupExecutionError(f"pg_dump tenant failed: {sanitize_error_message(process.stderr)}.")
        compressed_path = _compress_file(source_path=dump_path, compression=compression)
        size = os.path.getsize(compressed_path)
        checksum = compute_file_checksum(compressed_path, algorithm=ConfigDefaults.CHECKSUM_ALGORITHM)
        return DumpResult(backup_type=BackupType.FULL.value, scope=BackupScope.TENANT.value, payload_bytes=size, checksum=checksum, checksum_algorithm=ConfigDefaults.CHECKSUM_ALGORITHM, compression=compression, temporary_path=compressed_path, metadata={"database": params["name"], "tenant_id": tenant_id, "human_size": human_bytes(size)})
    except Exception:
        if os.path.exists(dump_path):
            os.remove(dump_path)
        raise


def restore_dump_to_scratch(*, dump_path: str, scratch_database: str) -> dict[str, Any]:
    params = _db_connection_params()
    if not scratch_database:
        raise BackupExecutionError("Scratch database name is required.")
    create_command = [_psql_binary(), "-h", params["host"], "-p", params["port"], "-U", params["user"], "-d", "postgres", "-c", f'CREATE DATABASE "{scratch_database}"']
    create_process = subprocess.run(create_command, env=_pg_env(), capture_output=True, text=True, timeout=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)
    if create_process.returncode != 0 and "already exists" not in create_process.stderr.lower():
        raise BackupExecutionError(f"Create scratch database failed: {sanitize_error_message(create_process.stderr)}.")
    restore_command = [_pg_restore_binary(), "-h", params["host"], "-p", params["port"], "-U", params["user"], "-d", scratch_database, "--no-owner", "--no-privileges", dump_path]
    restore_process = subprocess.run(restore_command, env=_pg_env(), capture_output=True, text=True, timeout=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)
    if restore_process.returncode != 0:
        raise BackupExecutionError(f"pg_restore failed: {sanitize_error_message(restore_process.stderr)}.")
    return {"scratch_database": scratch_database, "restored": True}


def drop_scratch_database(*, scratch_database: str) -> dict[str, Any]:
    params = _db_connection_params()
    if not scratch_database:
        raise BackupExecutionError("Scratch database name is required.")
    command = [_psql_binary(), "-h", params["host"], "-p", params["port"], "-U", params["user"], "-d", "postgres", "-c", f'DROP DATABASE IF EXISTS "{scratch_database}" WITH (FORCE)']
    process = subprocess.run(command, env=_pg_env(), capture_output=True, text=True, timeout=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)
    if process.returncode != 0:
        raise BackupExecutionError(f"Drop scratch database failed: {sanitize_error_message(process.stderr)}.")
    return {"scratch_database": scratch_database, "dropped": True}


def read_dump_bytes(*, dump_path: str) -> bytes:
    if not os.path.isfile(dump_path):
        raise BackupExecutionError(f"Dump file not found: {dump_path}.")
    with open(dump_path, "rb") as handle:
        return handle.read()


def cleanup_dump(*, dump_path: str) -> bool:
    if dump_path and os.path.exists(dump_path):
        try:
            os.remove(dump_path)
            return True
        except Exception:
            return False
    return False


def dump_wal_switch() -> dict[str, Any]:
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_walfile_name(pg_switch_wal())")
        row = cursor.fetchone()
    return {"switched": True, "segment": row[0] if row else "", "captured_at": now().isoformat()}


def collect_wal_directory(*, output_dir: str) -> list[str]:
    params = _db_connection_params()
    os.makedirs(output_dir, exist_ok=True)
    command = [_psql_binary(), "-h", params["host"], "-p", params["port"], "-U", params["user"], "-d", "postgres", "-At", "-c", "SHOW wal_segment_size"]
    process = subprocess.run(command, env=_pg_env(), capture_output=True, text=True)
    if process.returncode != 0:
        return []
    return []