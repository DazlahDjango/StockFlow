import pytest
from apps.accounts.services.auth.password import PasswordService
from apps.accounts.services.auth.mfa import MFAService


class TestPasswordHashing:
    def test_hash_and_verify(self):
        # Assuming PasswordService has a static _hash method for tokens
        raw_token = "my-secret-token"
        hashed = PasswordService._hash_token(raw_token)
        
        assert hashed != raw_token
        assert len(hashed) == 64  # SHA256 hex length
        assert PasswordService._hash_token(raw_token) == hashed  # Idempotent


class TestMfaHashing:
    def test_backup_code_hashing(self):
        raw_code = "ABCD-EFGH"
        hashed = MFAService._hash_backup_code(raw_code)
        
        assert hashed != raw_code
        assert len(hashed) == 64  # SHA256 hex length
        assert MFAService._hash_backup_code(raw_code) == hashed