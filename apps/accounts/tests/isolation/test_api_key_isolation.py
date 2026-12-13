import pytest
from django.utils import timezone

from apps.accounts.exceptions import (
    APIKeyInvalidError,
    APIKeyNotFoundError,
)
from apps.accounts.models import APIKey
from apps.accounts.services.auth.api_key import APIKeyService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestAPIKeyTenantIsolation:
    def test_key_from_tenant_a_cannot_authenticate_against_tenant_b(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        created = APIKeyService.create_key(user=user, tenant=tenant_a, name="K")

        # Authentication against tenant_b must fail (key doesn't exist there)
        with pytest.raises(APIKeyInvalidError):
            APIKeyService.authenticate(raw_key=created["api_key"], tenant=tenant_b)

        # Works against tenant_a
        assert APIKeyService.authenticate(raw_key=created["api_key"], tenant=tenant_a).user_id == user.id

    def test_key_not_visible_in_wrong_tenant(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        APIKeyService.create_key(user=user, tenant=tenant_a, name="K")

        assert APIKey.objects.for_tenant(tenant_b).count() == 0
        assert APIKey.objects.for_tenant(tenant_a).count() == 1

    def test_list_keys_scoped_to_tenant(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        APIKeyService.create_key(user=user, tenant=tenant_a, name="A")
        APIKeyService.create_key(user=user, tenant=tenant_b, name="B")

        assert APIKeyService.list_keys(user=user, tenant=tenant_a).count() == 1
        assert APIKeyService.list_keys(user=user, tenant=tenant_a).first().name == "A"
        assert APIKeyService.list_keys(user=user, tenant=tenant_b).first().name == "B"

    def test_revoke_from_wrong_tenant_raises(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        created = APIKeyService.create_key(user=user, tenant=tenant_a, name="K")

        with pytest.raises(APIKeyNotFoundError):
            APIKeyService.revoke_key(user=user, tenant=tenant_b, key_id=created["key_id"])

        # Key still active in tenant A
        assert APIKey.objects.get(pk=created["key_id"]).status == "active"

    def test_active_count_scoped_per_tenant(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        APIKeyService.create_key(user=user, tenant=tenant_a, name="A1")
        APIKeyService.create_key(user=user, tenant=tenant_a, name="A2")
        APIKeyService.create_key(user=user, tenant=tenant_b, name="B1")

        assert APIKey.objects.for_tenant(tenant_a).by_user(user).count() == 2
        assert APIKey.objects.for_tenant(tenant_b).by_user(user).count() == 1

    def test_expired_key_in_tenant_a_does_not_affect_tenant_b(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        expired = APIKeyService.create_key(
            user=user, tenant=tenant_a, name="Expired",
            expires_at=timezone.now() - timezone.timedelta(hours=1),
        )
        active = APIKeyService.create_key(user=user, tenant=tenant_b, name="Active")

        # Expired key fails in A
        with pytest.raises(Exception):
            APIKeyService.authenticate(raw_key=expired["api_key"], tenant=tenant_a)

        # But it's irrelevant in B, and B's active key works
        assert APIKeyService.authenticate(raw_key=active["api_key"], tenant=tenant_b).user_id == user.id