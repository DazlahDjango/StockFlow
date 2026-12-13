import pytest
from django.utils import timezone

from apps.accounts.constants import API_KEY_MAX_ACTIVE_PER_USER, APIKeyStatus
from apps.accounts.exceptions import (
    APIKeyExpiredError,
    APIKeyInvalidError,
    APIKeyLimitExceededError,
    APIKeyNotFoundError,
    APIKeyRevokedError,
    TenantContextMissingError,
)
from apps.accounts.models import APIKey
from apps.accounts.services.auth.api_key import APIKeyService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestCreateKey:
    def test_create_returns_raw_key_and_persists_hash(self, tenant):
        user = UserFactory()
        result = APIKeyService.create_key(user=user, tenant=tenant, name="Test Key", scopes=["read"])
        assert result["api_key"]
        assert result["prefix"]
        stored = APIKey.objects.get(pk=result["key_id"])
        assert stored.key_hash != result["api_key"]
        assert stored.status == APIKeyStatus.ACTIVE

    def test_create_limit_enforced(self, tenant):
        user = UserFactory()
        for _ in range(API_KEY_MAX_ACTIVE_PER_USER):
            APIKeyService.create_key(user=user, tenant=tenant, name="k")
        with pytest.raises(APIKeyLimitExceededError):
            APIKeyService.create_key(user=user, tenant=tenant, name="k")


class TestAuthenticate:
    def test_authenticate_valid_key(self, tenant):
        user = UserFactory()
        created = APIKeyService.create_key(user=user, tenant=tenant, name="k")
        key = APIKeyService.authenticate(raw_key=created["api_key"], tenant=tenant)
        assert key.user_id == user.id

    def test_authenticate_garbage_raises(self, tenant):
        with pytest.raises(APIKeyInvalidError):
            APIKeyService.authenticate(raw_key="nope", tenant=tenant)

    def test_authenticate_revoked_raises(self, tenant):
        user = UserFactory()
        created = APIKeyService.create_key(user=user, tenant=tenant, name="k")
        APIKeyService.revoke_key(user=user, tenant=tenant, key_id=created["key_id"])
        with pytest.raises(APIKeyRevokedError):
            APIKeyService.authenticate(raw_key=created["api_key"], tenant=tenant)

    def test_authenticate_expired_raises(self, tenant):
        user = UserFactory()
        created = APIKeyService.create_key(
            user=user, tenant=tenant, name="k",
            expires_at=timezone.now() - timezone.timedelta(hours=1),
        )
        with pytest.raises(APIKeyExpiredError):
            APIKeyService.authenticate(raw_key=created["api_key"], tenant=tenant)


class TestRevoke:
    def test_revoke_marks_revoked(self, tenant):
        user = UserFactory()
        created = APIKeyService.create_key(user=user, tenant=tenant, name="k")
        APIKeyService.revoke_key(user=user, tenant=tenant, key_id=created["key_id"])
        stored = APIKey.objects.get(pk=created["key_id"])
        assert stored.status == APIKeyStatus.REVOKED

    def test_revoke_unknown_raises(self, tenant):
        user = UserFactory()
        with pytest.raises(APIKeyNotFoundError):
            APIKeyService.revoke_key(user=user, tenant=tenant, key_id="00000000-0000-0000-0000-000000000000")