import pytest
from apps.accounts import constants


def test_user_status_choices():
    assert constants.UserStatus.PENDING == "pending"
    assert constants.UserStatus.ACTIVE == "active"
    assert constants.UserStatus.LOCKED == "locked"


def test_user_type_choices():
    assert constants.UserType.TENANT == "tenant"
    assert constants.UserType.PLATFORM == "platform"


def test_mfa_type_choices():
    assert constants.MFAType.TOTP == "totp"
    assert constants.MFAType.BACKUP_CODES == "backup_codes"


def test_session_status_choices():
    assert constants.SessionStatus.ACTIVE == "active"
    assert constants.SessionStatus.REVOKED == "revoked"


def test_api_key_status_choices():
    assert constants.APIKeyStatus.ACTIVE == "active"
    assert constants.APIKeyStatus.EXPIRED == "expired"


def test_constants_limits():
    assert constants.PASSWORD_MIN_LENGTH == 12
    assert constants.PASSWORD_HISTORY_COUNT == 5
    assert constants.LOGIN_ATTEMPT_MAX_FAILURES == 5
    assert constants.MFA_BACKUP_CODE_COUNT == 10