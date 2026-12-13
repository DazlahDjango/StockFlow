import pytest
from django.utils import timezone

from apps.accounts.exceptions import APIKeyExpiredError, APIKeyRevokedError
from apps.accounts.services.auth.api_key import APIKeyService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestAPIKeyLifecycle:
    def test_create_authenticate_revoke(self, tenant):
        user = UserFactory()
        created = APIKeyService.create_key(
            user=user, tenant=tenant, name="Integration Key",
        )

        # Authenticate works
        key = APIKeyService.authenticate(raw_key=created["api_key"], tenant=tenant)
        assert key.user_id == user.id

        # Revoke
        APIKeyService.revoke_key(user=user, tenant=tenant, key_id=created["key_id"])

        # Authenticate fails after revoke
        with pytest.raises(APIKeyRevokedError):
            APIKeyService.authenticate(raw_key=created["api_key"], tenant=tenant)

    def test_expiry_blocks_authentication(self, tenant):
        user = UserFactory()
        created = APIKeyService.create_key(
            user=user, tenant=tenant, name="Expiring",
            expires_at=timezone.now() - timezone.timedelta(hours=1),
        )
        with pytest.raises(APIKeyExpiredError):
            APIKeyService.authenticate(raw_key=created["api_key"], tenant=tenant)